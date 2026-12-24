# Azure Functions in Python: the v2 programming model, triggers and bindings

A small back end needs three things: an HTTP endpoint that answers a health check, a worker that saves each order from a Service Bus queue into Azure Cosmos DB, and a clean-up job every five minutes. Writing three services, each with its own polling loop and database client, is a lot of code to own. With **Azure Functions**, each is a decorated Python function in one file, and the platform handles the listening, scaling and much of the data plumbing.

## Function apps, triggers and bindings

- A **function app** is the unit you deploy and scale. It hosts one or more functions that share settings and a hosting plan.
- A **trigger** starts a function: an HTTP request, a queue message, a timer, a new Cosmos DB item, an Event Grid event. Every function has **exactly one** trigger.
- **Bindings** connect a function to data without client code. An **input binding** reads data before the function runs; an **output binding** writes data after it returns. A function can have several bindings, or none.

## The Python v2 programming model

In the v2 model, triggers and bindings are **decorators** in your code. There is no `function.json` file. The entry point is `function_app.py`:

```python
import json
import logging
import azure.functions as func

app = func.FunctionApp(http_auth_level=func.AuthLevel.FUNCTION)

@app.route(route="health", methods=["GET"])
def health(req: func.HttpRequest) -> func.HttpResponse:
    return func.HttpResponse("ok")

@app.service_bus_queue_trigger(arg_name="msg", queue_name="orders",
                               connection="ServiceBus")
@app.cosmos_db_output(arg_name="doc", database_name="shop",
                      container_name="orders", connection="CosmosDB")
def save_order(msg: func.ServiceBusMessage, doc: func.Out[func.Document]):
    order = json.loads(msg.get_body().decode("utf-8"))
    doc.set(func.Document.from_dict(order))

@app.timer_trigger(arg_name="timer", schedule="0 */5 * * * *")
def cleanup(timer: func.TimerRequest) -> None:
    logging.info("clean-up ran")
```

Other common decorators: `@app.cosmos_db_trigger`, `@app.event_grid_trigger`, `@app.blob_trigger`, and for bindings `@app.cosmos_db_input`, `@app.service_bus_queue_output` and `@app.blob_output`. The timer uses an NCRONTAB expression with six fields, starting with seconds.

**Output bindings** use `func.Out[T]`: call `.set(value)` once. An HTTP function can also return its `HttpResponse` as the return value.

### Blueprints

As the app grows, split it with **blueprints**:

```python
# orders.py
import azure.functions as func
bp = func.Blueprint()

@bp.route(route="orders/{id}", methods=["GET"])
def get_order(req: func.HttpRequest) -> func.HttpResponse: ...

# function_app.py
from orders import bp
app.register_functions(bp)
```

## Connections are app setting names

The `connection="ServiceBus"` argument is **not** a connection string. It names an **app setting** (or a group of settings with that prefix). This keeps secrets out of code and lets each environment point somewhere different.

With **identity-based connections**, there is no secret at all. Set the service address with a suffix, and give the function app's managed identity a data role:

| Setting | Value | Role for the identity |
|---|---|---|
| `ServiceBus__fullyQualifiedNamespace` | `sb-demo.servicebus.windows.net` | Azure Service Bus Data Receiver (trigger) |
| `CosmosDB__accountEndpoint` | `https://cosmos-demo.documents.azure.com:443/` | A Cosmos DB data-plane role that can write items |
| `Storage__serviceUri` | `https://stdemo.blob.core.windows.net` | Storage Blob Data roles as needed |

Locally, `DefaultAzureCredential` behaviour applies, so your own signed-in account is used.

## host.json and local.settings.json

- **host.json** configures the whole function app: the **extension bundle** (which supplies the binding extensions), logging levels, and per-extension settings such as Service Bus concurrency. It is deployed with the code.
- **local.settings.json** holds app settings for your machine only, such as `FUNCTIONS_WORKER_RUNTIME` and `AzureWebJobsStorage`. It is listed in `.gitignore` and must **never** be committed. In Azure, the same values are app settings.

```json
{
  "IsEncrypted": false,
  "Values": {
    "FUNCTIONS_WORKER_RUNTIME": "python",
    "AzureWebJobsStorage": "UseDevelopmentStorage=true",
    "ServiceBus__fullyQualifiedNamespace": "sb-demo.servicebus.windows.net"
  }
}
```

## Core Tools

```bash
func init orders-app --python      # new project, v2 model
cd orders-app
func new --name health --template "HTTP trigger"
func start                         # run locally
```

## Durable Functions in brief

For long-running workflows (chain steps, fan out and wait for all, wait for a human approval), **Durable Functions** adds orchestrator and activity functions. The orchestrator's state is checkpointed in storage, so it survives restarts. Use it when one function call isn't enough; check the current documentation for supported storage providers.

## Try it

1. Install Azure Functions Core Tools and run `func init demo --python`.
2. Paste the health and timer functions into `function_app.py`.
3. Start the Azurite storage emulator (`npm install -g azurite`, then `azurite --silent &`), because timer triggers need `AzureWebJobsStorage` even locally. In `local.settings.json`, set `AzureWebJobsStorage` to `UseDevelopmentStorage=true` if it is empty.
4. Run `func start`, call `http://localhost:7071/api/health` and watch the timer log every five minutes.
5. Clean up: stop Azurite and delete the local folder. Nothing was created in Azure.

## Exam tips

- v2 model: decorators in `function_app.py`, no `function.json`; one trigger per function.
- `connection` names an app setting, not a literal connection string.
- Identity-based connections use suffixes such as `__fullyQualifiedNamespace` and `__accountEndpoint`, plus a role assignment.
- Output bindings use `func.Out[...]` and `.set()`.

## Key terms

- **Trigger**: the event that starts a function.
- **Binding**: a declarative connection to data.
- **Blueprint**: a module of functions registered on the app.
