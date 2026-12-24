# API management with Apigee: proxies, products, security and analytics

A health records provider wants insurance companies to check claims and eligibility through APIs. Some data lives in new services on Cloud Run, some in a legacy system in the data centre. Each partner needs its own access, limits that protect the back ends, and a way to find the documentation. If every team exposes its own endpoint with its own security, nobody can see who calls what. **API management** puts one governed front door in front of all of it.

## Why API management

- **One front door** for partners, mobile apps and internal teams, whatever the back end.
- **Security**: authenticate callers, check keys and tokens, block abuse.
- **Quotas and rate limits** per partner, so one caller can't overload a back end.
- **Versioning** so you can change back ends without breaking callers.
- **Analytics**: traffic, latency and errors by API, partner and app.

## Apigee concepts

| Concept | What it is |
|---|---|
| **API proxy** | A facade in front of a back end. Callers call the proxy; the proxy calls the **target**. |
| **Policies** | Steps a proxy runs on requests and responses, such as VerifyAPIKey, OAuthV2, Quota, SpikeArrest and AssignMessage. |
| **Environments** | Where proxies are deployed, such as `test` and `prod`; environment groups give them hostnames. |
| **API product** | A bundle of API operations offered to consumers, with its own quota and access settings. |
| **Developer app** | A consumer's registered app. It gets **keys** (a consumer key and secret) for one or more products. |
| **Developer portal** | A site where partners read documentation, register apps and get keys. |

Proxies separate what callers see from how back ends are built. You can move a back end from a data centre to Cloud Run without changing the public API.

## Security

- **API keys** identify the calling app; good for tracking and quotas, but a key alone is weak authentication.
- **OAuth 2.0**: Apigee can issue and verify access tokens, for example with the client credentials grant for partner systems.
- **Spike arrest** smooths sudden bursts; **quotas** cap calls per app or product over a period, such as per minute or per day.
- **Advanced API Security** is an add-on that finds risky proxy configurations and detects abuse patterns, such as bots. Check the current documentation for its features.

## Hybrid

**Apigee hybrid** keeps the management plane in Google Cloud and runs the **runtime** on Kubernetes clusters you manage, for example GKE in your data centre or Kubernetes in another cloud. Use it when API traffic must stay close to on-premises back ends or inside a particular location.

## API Gateway or Apigee

| Need | Choose |
|---|---|
| Simple, managed gateway for serverless back ends (Cloud Run, Cloud Run functions, App Engine), defined with an OpenAPI spec, with API keys or JWT authentication | **API Gateway** |
| Full API lifecycle: products, developer portal, monetisation, rich policies, analytics, hybrid | **Apigee** |

## Good API practice

- **Version** in the path or header (`/v1/`, `/v2/`) and keep old versions for an announced period.
- Return **consistent errors**: the same structure and meaningful status codes everywhere.
- **Paginate** large lists with page tokens.
- Keep changes **backwards compatible**: add optional fields; don't rename or remove them in the same version.

## Worked example: onboarding insurance partners

1. Build an API proxy `/v1/eligibility` whose target is a Cloud Run service, and `/v1/claims` whose target is the legacy system over Cloud Interconnect.
2. Add policies: VerifyAPIKey or OAuthV2, then SpikeArrest, then Quota.
3. Create an API product "Partner basic" with both operations and a daily quota.
4. Each insurer registers a developer app on the portal and receives keys for the product.
5. Analytics shows traffic, latency and errors per partner, so the team sees who is close to the quota and which back end is slow.

## Try it

For a cheap taste of a managed gateway, put API Gateway in front of a sample Cloud Run service.

1. Enable APIs: `gcloud services enable apigateway.googleapis.com servicemanagement.googleapis.com servicecontrol.googleapis.com run.googleapis.com`
2. Deploy a sample: `gcloud run deploy hello --image=us-docker.pkg.dev/cloudrun/container/hello --region=us-central1 --allow-unauthenticated`
3. Write `openapi.yaml`, replacing the address with your service URL:

```yaml
swagger: "2.0"
info:
  title: hello-api
  version: "1.0.0"
schemes:
  - https
x-google-backend:
  address: https://hello-abc123-uc.a.run.app
paths:
  /hello:
    get:
      operationId: hello
      responses:
        "200":
          description: OK
```

4. Create the API, config and gateway:
   `gcloud api-gateway apis create hello-api`
   `gcloud api-gateway api-configs create hello-config --api=hello-api --openapi-spec=openapi.yaml`
   `gcloud api-gateway gateways create hello-gw --api=hello-api --api-config=hello-config --location=us-central1`
5. Get the hostname with `gcloud api-gateway gateways describe hello-gw --location=us-central1 --format="value(defaultHostname)"` and call `https://HOSTNAME/hello`.
6. Clean up: delete the gateway, the config (`--api=hello-api`), the API and the Cloud Run service.

## Exam tips

- Partners, a developer portal, API products, quotas and analytics point to **Apigee**.
- A lightweight gateway for serverless back ends points to **API Gateway**.
- API traffic that must stay on premises points to **Apigee hybrid**.
- Protect back ends from bursts with SpikeArrest, and limit each consumer with Quota.

## Key terms

- **API proxy:** Apigee's facade between callers and a back-end target.
- **Policy:** a configurable step in a proxy, such as a quota check.
- **API product:** a bundle of API operations offered to consumers.
- **Developer app:** a consumer's registration that holds keys.
