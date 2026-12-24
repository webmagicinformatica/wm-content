# AlloyDB, Spanner, Firestore and Bigtable: querying, backing up and restoring

A developer runs a bad `UPDATE` without a `WHERE` clause at 14:05. The question is not "do we have a backup" but "how fast can we get the data as it was at 14:04, and where will it land". The four databases here answer that in similar ways, and once you see the shared pattern, the exam questions get easier.

## AlloyDB for PostgreSQL

An AlloyDB **cluster** has one **primary instance** for reads and writes and optional **read pool instances** for read scaling. You connect with standard PostgreSQL tools such as `psql`, usually through the **AlloyDB Auth Proxy**, which handles IAM authorization and encryption.

```bash
./alloydb-auth-proxy \
  projects/my-proj/locations/us-central1/clusters/orders/instances/orders-primary &
psql -h 127.0.0.1 -U postgres -d orders
```

- **Continuous backup and recovery** lets you restore to any point in time inside its retention window.
- **On-demand** and **scheduled (automated) backups** keep full copies for longer.
- A restore, from a backup or to a point in time, creates a **new cluster**.

```bash
gcloud alloydb backups create orders-bk1 --cluster=orders --region=us-central1
gcloud alloydb clusters restore orders-restored --region=us-central1 \
  --backup=orders-bk1
```

## Spanner

A Spanner **instance** has **compute capacity**, set in nodes or processing units, and an **edition** (Standard, Enterprise or Enterprise Plus) that decides features such as multi-region configurations. Each database uses the **GoogleSQL** or the **PostgreSQL** dialect.

```bash
gcloud spanner databases execute-sql shop --instance=prod-sp \
  --sql="SELECT order_id, total FROM orders LIMIT 10"
```

- **Backups** are taken on demand or on a schedule and kept until their expiry.
- **Point-in-time recovery** works within the database's **version retention period**, which you can lengthen; check the documentation for the allowed range. You can read data as of an earlier time with a stale read, or restore it.
- `gcloud spanner databases restore` restores a backup into a **new database**.

## Firestore

Firestore in Native mode stores **documents** in **collections**. Every query is served by an index: single-field indexes are automatic, and you create composite indexes for queries that filter or sort on several fields.

- **Scheduled backups** run daily or weekly with a retention you choose, and restoring one creates a **new database**.
- **Point-in-time recovery (PITR)**, when enabled, lets you read or recover data from recent past versions.
- **Managed export and import** copy documents to and from Cloud Storage, for example to load into BigQuery.

```bash
gcloud firestore backups schedules create --database='(default)' \
  --recurrence=daily --retention=7d
gcloud firestore export gs://my-backups/firestore
```

For a weekly schedule, use `--recurrence=weekly` and add `--day-of-week`, for example `--day-of-week=SUN`.

## Bigtable

A Bigtable **instance** contains one or more **clusters**, and tables live in the instance. Performance depends on the **row key**: a well-spread key avoids hot spots, and reads by key or key range are fast.

```bash
cbt -project my-proj -instance iot ls
cbt -project my-proj -instance iot read sensors count=5
```

- **Bigtable Studio** in the console lets you browse and query tables.
- **Backups** copy a table, and a restore creates a **new table**.
- **Replication**: add clusters in other zones or regions, and use **app profiles** to choose single-cluster or multi-cluster routing.

## The shared pattern

| Database | Query tool | Backup options | Restore lands in |
|---|---|---|---|
| AlloyDB | `psql` via Auth Proxy | Continuous, on-demand, scheduled | A new cluster |
| Spanner | `gcloud spanner databases execute-sql`, Spanner Studio | On-demand, scheduled, PITR | A new database |
| Firestore | Console, client libraries | Scheduled, PITR, export | A new database |
| Bigtable | `cbt`, Bigtable Studio | On-demand, scheduled | A new table |

Because restores create something new, plan the **name** of the restored resource and how the application will **switch** to it (connection strings, configuration) before you need it.

From BigQuery you can also query some of these in place: federated queries reach AlloyDB and Spanner, and external tables can read Bigtable.

## Worked example

The bad update hit an AlloyDB cluster at 14:05. You restore the cluster to 14:04 with continuous backup into `orders-pitr`, check the rows with `psql`, then either point the app at the new cluster or copy the fixed rows back.

## Try it

1. Create a Firestore database in Native mode and add a few documents.
2. Create a daily backup schedule with `gcloud firestore backups schedules create`.
3. Run `gcloud firestore export gs://YOUR_BUCKET/fs` and look at the files.
4. List schedules with `gcloud firestore backups schedules list --database='(default)'`.
5. Clean up: delete the schedule, the documents and the exported files.

## Exam tips

- "Recover to a moment just before a mistake" points to point-in-time recovery: AlloyDB continuous backup, Spanner version retention, Firestore PITR.
- Restores create a new cluster, database or table; they don't overwrite the original.
- Bigtable is queried with `cbt` or Bigtable Studio, and its speed depends on the row key.
- Spanner queries from the command line use `gcloud spanner databases execute-sql`.

## Key terms

- **Read pool**: AlloyDB instances that serve read-only traffic.
- **Processing units**: Spanner's finer-grained measure of compute capacity.
- **Version retention period**: how long Spanner keeps old data versions for recovery.
- **Composite index**: a Firestore index over several fields.
- **App profile**: Bigtable settings that route requests to clusters.
