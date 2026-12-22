# Connecting agents to databases and APIs: Google Cloud MCP servers and custom integrations

A customer asks your support agent, "Where is my order?" The answer is spread across three places: a BigQuery table of tickets, an internal orders system, and a third-party ticketing tool your company pays for. Retrieval over help articles can't answer this. The agent needs **tools** that reach live systems, and each connection must be safe, predictable and easy for the model to use.

## Why agents need connectors

An agent acts through tools: functions with a name, a description and typed arguments. The **Model Context Protocol (MCP)** is an open standard for offering tools from a server, so any MCP-aware agent, including one built with the Agent Development Kit (ADK), can discover and call them. The design question is not *whether* to connect, but *how much freedom* each connection gives the model.

## Three kinds of connector

| Connector | Use it for | Who builds it |
|---|---|---|
| Prebuilt Google Cloud MCP server | Managed services such as BigQuery | Google, or an open-source project you run |
| Database tool server with named queries | Cloud SQL, Firestore, BigQuery and other databases | You write the queries; the server is ready-made |
| Custom API on Cloud Run | A system of record that needs business rules | You |
| Remote MCP server | Third-party software as a service (SaaS) tools | The vendor |

## Prebuilt Google Cloud MCP servers

Google Cloud offers MCP servers for several managed services. Some are hosted by Google as remote endpoints; others you run yourself, for example the open-source **MCP Toolbox for Databases**, which ships prebuilt toolsets for databases such as BigQuery, Cloud SQL and Firestore. The list grows often, so check the current documentation for which services are covered.

Prebuilt servers save you plumbing, but read what each one exposes. A generic toolset may include a tool that runs any SQL statement. That is useful for a developer exploring data, and risky for a customer-facing agent.

## Named, parameterised queries instead of free-form SQL

If the model can write any SQL, the model decides what runs: a delete, a join across tables it should not see, or a query that scans a whole table. A **named query** fixes the statement in advance. You write it, review it and give it a name such as `get-open-tickets`. The model only supplies **parameters**, such as a customer ID, and the database treats them as values, never as code. An injected string cannot change the query.

Good database tools are:

- read-only where possible;
- capped with a row limit;
- described clearly, so the model knows when to use each one;
- run under an identity with access to only the tables they need.

## A custom integration layer on Cloud Run

Some systems should never be queried directly: an orders database with business rules, a legacy system, or anything an agent can change. Put a small **API in front of the system of record** and run it on Cloud Run. The API checks the caller, applies rules (for example, refunds only for orders under a set age), and returns only the fields the agent needs. Require authentication and give the service its own service account:

```bash
gcloud run deploy orders-api \
  --source . \
  --region us-central1 \
  --no-allow-unauthenticated \
  --service-account orders-api@my-lab-project.iam.gserviceaccount.com
```

You can expose this API to the agent as a function tool, or wrap it as an MCP server so other agents can use it too.

## Remote MCP servers for third-party SaaS

Many SaaS vendors host their own **remote MCP server**, reached over HTTP rather than started as a local process. You connect the agent to the vendor's URL and authorise it, usually with the vendor's OAuth sign-in. Limit the agent to the tools it needs, because a vendor server may offer many more, including ones that delete or send.

## Designing results the agent can recover from

Connectors fail. How they fail decides whether the agent recovers or guesses.

- **Timeouts:** set one on every call, so a slow system returns an error instead of leaving the agent waiting.
- **Pagination:** return a limited set of rows plus a page token. The agent asks for the next page only if it needs more, which keeps context small.
- **Actionable errors:** say what went wrong and what to do next.

```json
{"status": "error", "error": "customer_not_found", "hint": "Ask the user to confirm the customer ID."}
```

A stack trace gives the model nothing to act on; a message like the one above gives it a next step.

## Worked example: a named query as a tool

This tools file uses the format of MCP Toolbox for Databases. It defines a BigQuery source, one named query with one typed parameter, and a toolset that groups tools. The format changes between releases, so check the current Toolbox documentation before you copy it.

```yaml
sources:
  helpdesk-bq:
    kind: bigquery
    project: my-lab-project

tools:
  get-open-tickets:
    kind: bigquery-sql
    source: helpdesk-bq
    description: List open tickets for one customer. Use when the user asks about their tickets.
    parameters:
      - name: customer_id
        type: string
        description: The customer ID, for example C-1042.
    statement: |
      SELECT ticket_id, subject, status
      FROM helpdesk.tickets
      WHERE customer_id = @customer_id AND status = 'open'
      LIMIT 20

toolsets:
  support-tools:
    - get-open-tickets
```

In ADK, you point an MCP toolset at the server's address, and the agent sees `get-open-tickets` as a normal tool. Check the ADK documentation for the current class names and connection options.

## Try it

This runs in Cloud Shell in your lab project. It shows that a parameter is treated as a value. The queries touch a tiny table; check the current BigQuery pricing page for any cost.

1. Create a dataset:
   ```bash
   bq mk --dataset connect_demo
   ```
2. Create a small table:
   ```bash
   bq query --use_legacy_sql=false 'CREATE TABLE connect_demo.tickets AS SELECT "T-1" AS ticket_id, "C-1042" AS customer_id, "Login fails" AS subject, "open" AS status UNION ALL SELECT "T-2", "C-1042", "Invoice copy", "closed" UNION ALL SELECT "T-3", "C-2077", "Password reset", "open"'
   ```
3. Run the named query with a parameter. You should see one row, `T-1`:
   ```bash
   bq query --use_legacy_sql=false --parameter=customer_id:STRING:C-1042 'SELECT ticket_id, subject FROM connect_demo.tickets WHERE customer_id = @customer_id AND status = "open"'
   ```
4. Try an injection-style value. You should see no rows, because the whole string is treated as one customer ID:
   ```bash
   bq query --use_legacy_sql=false '--parameter=customer_id:STRING:C-1042 OR 1=1' 'SELECT ticket_id, subject FROM connect_demo.tickets WHERE customer_id = @customer_id AND status = "open"'
   ```
5. Clean up: delete the dataset and its table.
   ```bash
   bq rm -r -f -d connect_demo
   ```

## Exam tips

- If a scenario lets the model write free-form SQL against production data, prefer **named, parameterised queries**.
- When a system of record needs business rules, checks or writes, choose a **custom API on Cloud Run** with its own identity and required authentication.
- For a third-party SaaS tool, look for the vendor's **remote MCP server** before building your own connector.
- For a managed Google Cloud service, check for a **prebuilt MCP server** first, then restrict its tools.
- If an agent hangs or retries blindly, the fix is often **timeouts, pagination and actionable errors**, not a bigger model.

## Key terms

- **MCP server:** a server that offers tools and resources to agents through the Model Context Protocol.
- **Remote MCP server:** an MCP server reached over HTTP, often hosted by a vendor.
- **Named query:** a reviewed, fixed statement exposed as a tool with a name and description.
- **Parameterised query:** a query where inputs are passed as values, never as part of the code.
- **Integration layer:** your own API that sits between agents and a system of record.
- **System of record:** the authoritative source for a type of data, such as orders.
- **Page token:** a marker that lets a caller ask for the next set of results.
- **Toolset:** a named group of tools an agent loads together.
