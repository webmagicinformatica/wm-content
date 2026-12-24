# Building serverless APIs with HTTP-triggered functions

A mobile app needs a small API: get an item by id, search items, and create new ones. You don't want to run a web server around the clock for a few thousand calls a day. An **HTTP-triggered function** in **Azure Functions** gives you a URL per route, scales with traffic, and can read **Azure Cosmos DB** through a binding with almost no code. What it doesn't give you by default is user sign-in, and that is the most common mistake.

## Routes, methods and requests

```python
import json
import azure.functions as func

app = func.FunctionApp(http_auth_level=func.AuthLevel.FUNCTION)

@app.route(route="items/{id}", methods=["GET"])
@app.cosmos_db_input(arg_name="docs", database_name="shop", container_name="items",
                     id="{id}", partition_key="{id}", connection="CosmosDB")
def get_item(req: func.HttpRequest, docs: func.DocumentList) -> func.HttpResponse:
    if not docs:
        return func.HttpResponse(status_code=404)
    return func.HttpResponse(json.dumps(docs[0].to_dict()),
                             status_code=200, mimetype="application/json")
```

- `route="items/{id}"` defines a route parameter. Read it with `req.route_params.get("id")`. Binding expressions such as `{id}` can use it directly, as the Cosmos DB input binding does here.
- `req.params` holds query string values (`?q=lamp`), and `req.get_json()` parses a JSON body. It raises `ValueError` when the body isn't valid JSON, so catch it and return 400.
- `func.HttpResponse(body, status_code=..., mimetype=...)` builds the response.
- URLs start with `/api` by default, for example `https://<app>.azurewebsites.net/api/items/42`. The prefix can be changed in `host.json`.

## Authorization levels are keys, not users

| Level | Caller must send |
|---|---|
| `ANONYMOUS` | Nothing |
| `FUNCTION` | A function key (or a host key), in the `x-functions-key` header or `?code=` |
| `ADMIN` | The master key |

Keys are **shared secrets**. They say "this caller has the key", not who the caller is. They are fine for service-to-service calls and for keeping a URL from being called by chance, but they are **not user authentication**. Never use the master key in a client.

## Signing users in

For user identity, turn on **App Service authentication** (often called Easy Auth) with **Microsoft Entra ID** as the provider. The platform validates the token before your code runs and rejects unauthenticated calls if you choose that option. Your function reads who the user is from the `X-MS-CLIENT-PRINCIPAL` header (Base64-encoded JSON) or `X-MS-CLIENT-PRINCIPAL-NAME`. With Easy Auth in front, the function's own level is often set to anonymous.

For rate limits, API keys per product, request transformation or one front door for many back ends, put **Azure API Management** in front of the function app.

## Calling other services

Use a binding when it does the job. When you need the full SDK, create the client **once, at module level**, outside the function:

```python
from azure.identity import DefaultAzureCredential
from azure.cosmos import CosmosClient

container = (CosmosClient("https://cosmos-demo.documents.azure.com:443/",
                          DefaultAzureCredential())
             .get_database_client("shop").get_container_client("items"))

@app.route(route="items", methods=["GET"])
def search(req: func.HttpRequest) -> func.HttpResponse:
    q = req.params.get("q", "")
    rows = container.query_items(
        "SELECT * FROM c WHERE CONTAINS(c.name, @q)",
        parameters=[{"name": "@q", "value": q}],
        enable_cross_partition_query=True)
    return func.HttpResponse(json.dumps(list(rows)), mimetype="application/json")
```

A client created per request opens new connections every time, which is slow and can exhaust connections under load. A module-level client is reused across calls on the same instance.

## Frameworks, streaming and CORS in brief

- An existing **FastAPI** or other ASGI app can run on Functions with `func.AsgiFunctionApp(app=fastapi_app, http_auth_level=...)`; WSGI apps such as Flask use `func.WsgiFunctionApp`.
- Python functions can also stream HTTP responses through an extension package. Check the current documentation for its status and setup.
- **CORS** for browser clients is set on the function app, for example `az functionapp cors add -g <resource-group> -n <app> --allowed-origins https://www.example.com`, not in your code.

## Errors and idempotent POSTs

- Return clear codes: 400 for bad input, 404 when an item doesn't exist, 409 for a conflict. An unhandled exception becomes a 500, so validate input before you use it.
- Clients and gateways retry. Make `POST` **idempotent**: let the client send its own id (or an idempotency key header), and use it as the document id. A repeat then hits the same id, and you return the existing item or 409 instead of creating a duplicate.

## Try it

1. In a local v2 project, add the `get_item` route without the binding, returning `req.route_params.get("id")`.
2. Run `func start` and call `http://localhost:7071/api/items/42`. Locally, keys are not enforced.
3. Add a POST route that returns 400 when `req.get_json()` raises `ValueError`, and test it with an invalid body.
4. Clean up: delete the local project folder.

## Exam tips

- Function, admin and anonymous levels control keys, not user identity; use App Service authentication with Microsoft Entra ID for users.
- Route parameters: `route="items/{id}"` and `req.route_params`; binding expressions can reuse `{id}`.
- Create SDK clients once at module level.
- CORS is a function app setting.

## Key terms

- **Function key**: a shared secret that allows calls to a function.
- **Easy Auth**: the built-in App Service authentication layer.
- **Idempotent POST**: a create request that is safe to repeat.
