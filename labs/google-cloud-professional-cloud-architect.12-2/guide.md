# Lab: Publish a private Cloud Run backend through API Gateway with an API key

**Goal:** practise API management for external consumers. You keep a Cloud Run service private, put API Gateway in front of it with an OpenAPI definition, require an API key, and give a consumer a key restricted to your API. You then compare what you built with what Apigee adds, the choice the exam asks you to advise on.

**Where and cost:** your `pca-lab` project, in Cloud Shell. About 35 minutes, several of them waiting for the gateway. API Gateway's first two million calls a month are free, and the Cloud Run backend stays in its free tier. Delete the gateway, API and service at the end.

**Before you start:** watch the lesson "API management with Apigee: proxies, products, security and analytics". Continue in the project from the first lab. API Gateway runs in a limited set of regions; this lab uses `us-central1`, which is one of them.

## Step 1: Deploy a private backend

1. Enable the APIs and set variables:

   ```bash
   gcloud services enable apigateway.googleapis.com servicemanagement.googleapis.com \
     servicecontrol.googleapis.com run.googleapis.com apikeys.googleapis.com
   export PROJECT_ID=$(gcloud config get-value project)
   export REGION=us-central1
   ```

2. Deploy the sample container without public access:

   ```bash
   gcloud run deploy orders-backend \
     --image=us-docker.pkg.dev/cloudrun/container/hello \
     --region=$REGION --no-allow-unauthenticated
   export BACKEND_URL=$(gcloud run services describe orders-backend --region=$REGION --format="value(status.url)")
   curl -s -o /dev/null -w "%{http_code}\n" $BACKEND_URL
   ```

   The last command prints `403`: nobody can call the service directly without an identity token.

3. Create a service account for the gateway and let it invoke the backend:

   ```bash
   gcloud iam service-accounts create api-gw --display-name="API Gateway backend caller"
   export GW_SA=api-gw@${PROJECT_ID}.iam.gserviceaccount.com
   gcloud run services add-iam-policy-binding orders-backend --region=$REGION \
     --member="serviceAccount:${GW_SA}" --role=roles/run.invoker
   ```

## Step 2: Describe the API with OpenAPI

API Gateway reads an OpenAPI 2.0 document. This one has one path, sends requests to the Cloud Run URL, and requires an API key passed as the `key` query parameter.

```bash
mkdir -p ~/api-lab && cd ~/api-lab
cat > openapi.yaml <<EOF
swagger: "2.0"
info:
  title: orders-api
  description: Orders API for partners
  version: 1.0.0
schemes:
- https
produces:
- application/json
x-google-backend:
  address: ${BACKEND_URL}
securityDefinitions:
  api_key:
    type: apiKey
    name: key
    in: query
paths:
  /hello:
    get:
      summary: Say hello
      operationId: hello
      security:
      - api_key: []
      responses:
        "200":
          description: OK
EOF
grep address openapi.yaml
```

The last command shows your Cloud Run URL.

## Step 3: Create the API config and the gateway

1. Create the API config. This also creates the API `orders-api`:

   ```bash
   gcloud api-gateway api-configs create orders-v1 --api=orders-api \
     --openapi-spec=openapi.yaml --backend-auth-service-account=$GW_SA
   ```

   This takes a few minutes and ends with `Created API config [orders-v1]`.

2. Create the gateway in your region:

   ```bash
   gcloud api-gateway gateways create orders-gw --api=orders-api \
     --api-config=orders-v1 --location=$REGION
   export GW_HOST=$(gcloud api-gateway gateways describe orders-gw --location=$REGION --format="value(defaultHostname)")
   echo $GW_HOST
   ```

   This takes several minutes. The last command prints a hostname that ends in `.gateway.dev`.

3. Enable the API's managed service, so API keys can be issued for it:

   ```bash
   export MANAGED_SERVICE=$(gcloud api-gateway apis describe orders-api --format="value(managedService)")
   gcloud services enable $MANAGED_SERVICE
   ```

## Step 4: Call the API with and without a key

1. Call it without a key:

   ```bash
   curl -s https://$GW_HOST/hello; echo
   ```

   You get a JSON error with code `401` saying that the method doesn't allow unregistered callers and that an API key is needed.

2. Create a key restricted to this API only, as you would for a partner:

   ```bash
   gcloud services api-keys create --display-name="partner-acme" --api-target=service=$MANAGED_SERVICE
   export KEY_NAME=$(gcloud services api-keys list --filter="displayName=partner-acme" --format="value(name)")
   export API_KEY=$(gcloud services api-keys get-key-string $KEY_NAME --format="value(keyString)")
   ```

   The key is a credential: don't paste it in chat, tickets or code.

3. Call the API with the key:

   ```bash
   curl -s -o /dev/null -w "%{http_code}\n" "https://$GW_HOST/hello?key=$API_KEY"
   curl -s "https://$GW_HOST/hello?key=$API_KEY" | grep -o "<title>.*</title>"
   ```

   The first command prints `200`. The second shows the sample page's title. API Gateway checked the key, then called the private Cloud Run service with an identity token for `api-gw`.

4. Call a path that isn't in the definition:

   ```bash
   curl -s "https://$GW_HOST/admin?key=$API_KEY"; echo
   ```

   You get a `404` error from the gateway: only the paths you publish are reachable.

## Step 5: Compare with Apigee

Open **API Gateway > APIs > orders-api** in the console and look at the metrics for your calls. Then write for your notes which needs would make you choose Apigee instead: API products and a developer portal for many partners, quotas and monetisation per product, request and response transformation, advanced security policies, analytics across many APIs, and hybrid deployment. API Gateway fits a small number of serverless backends that need keys or JWT checks and little else.

## Check your work

- A direct call to the Cloud Run URL returns `403`.
- A call through the gateway without a key returns `401`; with the key it returns `200`.
- `gcloud services api-keys list` shows `partner-acme`, restricted to your API's managed service.

## Clean up

```bash
gcloud services api-keys delete $KEY_NAME --quiet
gcloud api-gateway gateways delete orders-gw --location=$REGION --quiet
gcloud api-gateway api-configs delete orders-v1 --api=orders-api --quiet
gcloud api-gateway apis delete orders-api --quiet
gcloud run services delete orders-backend --region=$REGION --quiet
gcloud iam service-accounts delete $GW_SA --quiet
rm -rf ~/api-lab
unset API_KEY
```

Deleting the gateway takes a few minutes. Delete in this order: the gateway, then the config, then the API.

## Troubleshooting

- **`403` with "The caller does not have permission" through the gateway.** `api-gw` is missing **Cloud Run Invoker** on `orders-backend`, or the config was created with another service account.
- **`404` on `/hello` through the gateway.** The backend address in `openapi.yaml` is empty because `BACKEND_URL` wasn't set. Check with `grep address openapi.yaml`, then create a new config (for example `orders-v2`) and update the gateway with `gcloud api-gateway gateways update orders-gw --api=orders-api --api-config=orders-v2 --location=$REGION`.
- **`API key not valid` with a key you just created.** Keys and the enabled managed service can take a few minutes to work. Wait and try again.
- **The gateway creation fails with a region error.** Use one of the regions API Gateway supports, such as `us-central1`, `us-east1` or `europe-west1`.
