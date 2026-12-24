# Lab: Build and deploy a Python HTTP API on Flex Consumption

**Goal:** build a small HTTP API with the Azure Functions Python v2 programming model, deploy it to a Flex Consumption function app, and call it with and without a function key.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell (Bash, Python 3). About 30 minutes. Flex Consumption bills for executions and memory time (a monthly free grant applies; check the current pricing page), and the storage account the app needs costs cents. Delete both at the end.

**Before you start:**

- You need `rg-ai200-labs` and an open Cloud Shell.
- Check that Azure Functions Core Tools are available: `func --version` should print 4.x. Cloud Shell includes them; if yours doesn't, install them by following the "Install the Azure Functions Core Tools" page for Linux.
- Register the provider once: `az provider register -n Microsoft.Web --wait`
- Choose unique names: `FUNC=func-ai200-$RANDOM; ST=stai200$RANDOM; echo $FUNC $ST`
- Check that Flex Consumption is offered in East US: `az functionapp list-flexconsumption-locations -o table`

## 1. Create the project

```bash
mkdir -p ~/api && cd ~/api
func init . --python
```

`func init` creates `function_app.py`, `host.json`, `requirements.txt` and `local.settings.json` (local only; never commit it).

## 2. Write the API

Replace `function_app.py`:

```bash
cat > function_app.py <<'PY'
import json
import azure.functions as func

app = func.FunctionApp(http_auth_level=func.AuthLevel.FUNCTION)


@app.route(route="items/{id}", methods=["GET"])
def get_item(req: func.HttpRequest) -> func.HttpResponse:
    item_id = req.route_params.get("id")
    return func.HttpResponse(json.dumps({"id": item_id, "name": f"item {item_id}"}),
                             mimetype="application/json")


@app.route(route="items", methods=["POST"])
def create_item(req: func.HttpRequest) -> func.HttpResponse:
    try:
        body = req.get_json()
    except ValueError:
        return func.HttpResponse("Body must be JSON", status_code=400)
    if "name" not in body:
        return func.HttpResponse("Field 'name' is required", status_code=400)
    return func.HttpResponse(json.dumps({"created": body["name"]}),
                             status_code=201, mimetype="application/json")
PY
```

Both routes use the app-wide `FUNCTION` authorization level, so callers need a function key.

## 3. Create the storage account and the function app

```bash
az storage account create -g rg-ai200-labs -n $ST -l eastus --sku Standard_LRS --allow-blob-public-access false
az functionapp create -g rg-ai200-labs -n $FUNC --storage-account $ST \
  --flexconsumption-location eastus --runtime python --runtime-version 3.12
```

The host uses the storage account for its own state (`AzureWebJobsStorage`) and, on Flex Consumption, for the deployment package. If 3.12 isn't offered, the error lists the supported versions; pick one of them.

## 4. Publish

```bash
func azure functionapp publish $FUNC
```

The output ends with the two function URLs, for example `https://<app>.azurewebsites.net/api/items/{id}`.

## 5. Call the API

```bash
KEY=$(az functionapp keys list -g rg-ai200-labs -n $FUNC --query functionKeys.default -o tsv)
HOST=https://$(az functionapp show -g rg-ai200-labs -n $FUNC --query defaultHostName -o tsv)
curl -s "$HOST/api/items/42?code=$KEY"; echo
curl -s -X POST "$HOST/api/items" -H "x-functions-key: $KEY" -H "Content-Type: application/json" -d '{"name":"lamp"}' -w " %{http_code}\n"
curl -s -o /dev/null -w "%{http_code}\n" "$HOST/api/items/42"
```

The first call returns `{"id": "42", "name": "item 42"}`, the second `{"created": "lamp"} 201`, and the third, with no key, `401`. The key goes in the `code` query parameter or the `x-functions-key` header.

## 6. Make the GET route anonymous

Edit the decorator of `get_item` so it reads:

```python
@app.route(route="items/{id}", methods=["GET"], auth_level=func.AuthLevel.ANONYMOUS)
```

Publish again and repeat the call without a key:

```bash
func azure functionapp publish $FUNC
curl -s "$HOST/api/items/42"; echo
curl -s -o /dev/null -w "%{http_code}\n" -X POST "$HOST/api/items" -d '{"name":"x"}'
```

The GET now works without a key; the POST still returns `401`. Function keys are shared secrets, not user identities: for real users, add App Service authentication with Microsoft Entra ID.

## 7. Watch the logs

In the portal, open the function app and select **Log stream** (or, if it shows nothing, open the app's Application Insights resource > **Live metrics**), then call the API again and watch the invocations appear.

## Check your work

- GET returns your JSON, POST returns 201, and calls without a key are refused.
- After the change, the GET route works without a key while POST still needs one.

## Clean up

```bash
az functionapp delete -g rg-ai200-labs -n $FUNC
az storage account delete -g rg-ai200-labs -n $ST --yes
```

`az functionapp create` may also have created an Application Insights resource and a Flex Consumption plan in the group; list what's left with `az resource list -g rg-ai200-labs -o table` and delete them, or delete them with the resource group at the end of the labs.
