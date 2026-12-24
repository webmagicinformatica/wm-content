# Connection optimization for PostgreSQL: pooling, PgBouncer and latency

A retrieval API runs well with two instances. During a busy week it scales out to twenty, and requests start to fail with "too many connections" and "remaining connection slots are reserved". The queries are the same as before. What changed is the number of connections: every instance opens its own for every request. Pooling fixes this. Think of a taxi rank: cars wait ready at the rank, instead of a new car being built for every trip.

## Why connections are expensive

In PostgreSQL, each connection is served by its own server process, with its own memory. Opening one is slow work: a network round trip, a TLS handshake, authentication (for Entra, validating a token), and process start-up. For a short query, opening the connection can take longer than the query itself.

The server also has a fixed limit, `max_connections`, which depends on the server size on Azure Database for PostgreSQL flexible server. A few connections are reserved for administration. When the limit is reached, new connections are refused. Raising the limit is not free: every connection reserves memory that vector indexes would rather use.

## Pool in the application

An application-side pool keeps a few connections open and lends them out. In Python, use **psycopg_pool** with psycopg 3:

```python
import psycopg
from psycopg_pool import ConnectionPool
from azure.identity import DefaultAzureCredential

SCOPE = "https://ossrdbms-aad.database.windows.net/.default"
credential = DefaultAzureCredential()

class EntraConnection(psycopg.Connection):
    @classmethod
    def connect(cls, conninfo="", **kwargs):
        kwargs["password"] = credential.get_token(SCOPE).token   # fresh token per new connection
        return super().connect(conninfo, **kwargs)

pool = ConnectionPool(
    "host=my-server.postgres.database.azure.com port=5432 dbname=appdb "
    "user=my-app-identity sslmode=require",
    connection_class=EntraConnection, min_size=2, max_size=10, open=True)

def search(tenant_id, qvec):
    with pool.connection() as conn:
        return conn.execute(
            "SELECT id FROM chunks WHERE tenant_id = %s ORDER BY embedding <=> %s LIMIT 5",
            (tenant_id, qvec)).fetchall()
```

- `min_size` connections stay open and warm; the pool grows to `max_size` under load and then makes callers wait.
- Create **one pool per process** at start-up and reuse it. A pool created per request is no pool.
- `with pool.connection()` returns the connection as soon as the block ends. Don't hold a connection while you call a model or another slow service.
- The custom connection class puts a **fresh Entra token** into each new connection, because tokens expire. Connections already open keep working. The pool's `max_lifetime` setting replaces old connections over time.

Size the pool from the database's side: instances × `max_size` must stay well below `max_connections`. Twenty instances with a pool of ten is two hundred connections.

## Built-in PgBouncer

Flexible server includes **PgBouncer**, a connection pooler that runs on the server itself. Turn it on with the server parameter `pgbouncer.enabled`, then connect to **port 6432** instead of 5432. Clients may open many cheap connections to PgBouncer, which shares a small set of real database connections among them.

| Setting | What it does |
|---|---|
| `pgbouncer.pool_mode` | **Transaction** pooling by default: a database connection is lent for one transaction, then returned |
| `pgbouncer.default_pool_size` | Real connections per user and database pair |
| `pgbouncer.max_client_conn` | How many client connections PgBouncer accepts |

Built-in PgBouncer is not available on the Burstable tier; check the current documentation for its supported settings and authentication.

**Transaction mode trade-offs.** Your next transaction may run on a different server connection, so features tied to a session don't carry over: `SET` outside a transaction, session advisory locks, `LISTEN`, and temporary tables kept between transactions. Use `SET LOCAL` inside a transaction instead. **Prepared statements** are also tied to a server connection. psycopg 3 prepares a statement automatically after it has run a few times; with transaction pooling, either turn that off with `prepare_threshold=None` in the connection arguments or confirm that your PgBouncer version and settings support prepared statements.

Application pooling and PgBouncer work well together: the app pool removes connection set-up time, and PgBouncer caps what reaches the database when many instances scale out.

## Cut latency

- **Same region, and the same availability zone** where you can, for the app and the server. Every query pays the network round trip.
- **Private networking** (a virtual network or private endpoint) keeps traffic on the Azure network. On virtual machines, **accelerated networking** lowers network latency.
- **Batch work**. Avoid the N+1 pattern, where one query fetches a list and then one query runs per item. Fetch the items with one query, using `WHERE id = ANY(%s)` with a list parameter, or a join.

## Stay resilient

- **Retry transient errors** such as dropped connections during a failover or scaling, with exponential back-off and a little random jitter. Retry the whole transaction, and only when it is safe to repeat.
- **Refresh Entra tokens** for each new connection, as above.
- **Idle timeouts**: close or recycle connections that sit idle, so that sleeping instances don't hold server slots.

## Watch connections

```sql
SELECT state, wait_event_type, count(*)
FROM pg_stat_activity
WHERE datname = 'appdb'
GROUP BY state, wait_event_type;
```

Many **idle** connections mean pools that are too large. Many **idle in transaction** connections mean code that holds a transaction open. In Azure Monitor, chart **Active connections** and **Failed connections**, and turn on PgBouncer metrics if you use it.

## Try it

1. On a test server (General Purpose, so PgBouncer is available), set `pgbouncer.enabled` to `true`.
2. Run the pool example against port 5432, then against 6432, and compare `pg_stat_activity` counts while a loop of requests runs.
3. Set `max_size` too low and watch requests wait for a connection.
4. Clean up: turn PgBouncer off or delete the test server.

## Exam tips

- Built-in PgBouncer on flexible server listens on **port 6432** and uses **transaction** pooling.
- Application pooling in Python: `psycopg_pool.ConnectionPool` with `min_size` and `max_size`.
- Session features and prepared statements need care in transaction pooling mode.
- Each new connection with Entra authentication needs a current token.
- Co-locate the app and the server, and batch queries, to cut latency.

## Key terms

- **Connection pool**: a set of open connections that requests borrow and return.
- **Transaction pooling**: a server connection is assigned for one transaction at a time.
- **N+1 queries**: one query for a list, then one more per item.
