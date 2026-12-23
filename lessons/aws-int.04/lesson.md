# Amazon API Gateway: REST, HTTP and WebSocket APIs

A mobile app needs an API. Behind it are Lambda functions, a container service and a DynamoDB table. Something has to authenticate callers, protect the back ends from floods of requests and give everything one stable address. **Amazon API Gateway** is a managed front door that does this, scaling automatically with no servers to run.

## What sits behind the door

Each route or method has an **integration**:

- **AWS Lambda**: the most common choice, giving a fully serverless API.
- **HTTP back ends**: a container service or EC2 application, usually behind a load balancer (private back ends can be reached through VPC links).
- **AWS services directly**: for example, writing an item to DynamoDB or sending a message to SQS, with no code in between.

## REST, HTTP or WebSocket

| | REST API | HTTP API | WebSocket API |
|---|---|---|---|
| Best for | Feature-rich public or private APIs | Simple, low-cost, low-latency APIs | Two-way, long-lived connections |
| API keys and usage plans | Yes | No | No |
| Request validation, caching | Yes | No | No |
| Private endpoint (VPC only) | Yes | No | No |
| AWS WAF | Yes | No | No |
| JWT authorizers | No (use Cognito or Lambda authorizers) | Yes | No |
| Cost and latency | Higher | Lower | Per message and connection minute |

**WebSocket APIs** keep connections open so the server can push messages to clients (chat, live dashboards, games). Routes such as `$connect`, `$disconnect` and custom message routes invoke your back end.

## Endpoint types (REST APIs)

| Type | How clients reach it | Use when |
|---|---|---|
| **Edge-optimized** | Through CloudFront edge locations | Clients are spread around the world |
| **Regional** | Directly in the API's Region | Clients are in the same Region, or you add your own CloudFront distribution |
| **Private** | Only through an interface VPC endpoint | Internal APIs used from your VPCs |

## Authorization

| Method | How it works | Fits |
|---|---|---|
| **IAM** | Requests signed with AWS credentials (SigV4) | Other AWS services, internal tools |
| **Cognito user pool authorizer** | Validates tokens from a Cognito user pool | Your app's signed-in users |
| **Lambda authorizer** | Your function decides and returns a policy | Custom or legacy tokens |
| **JWT authorizer** (HTTP APIs) | Validates tokens from any OIDC provider | Standard OAuth 2.0/OIDC tokens |

Private REST APIs and others can also use **resource policies**, for example to allow calls only from a specific VPC endpoint.

## Throttling

- An **account-level limit** per Region applies across all APIs (see the current quotas page).
- **Stage and method limits** keep one busy route from starving the rest.
- **Usage plans** (REST APIs) give each client a rate, burst and quota, identified by an **API key**. API keys identify and meter clients; do not use them as the only security control.
- Requests over a limit receive `429 Too Many Requests`; clients should retry with exponential backoff.
- REST APIs can also cache responses to reduce load on back ends.

## Stages, deployments and custom domains

- A **deployment** is a snapshot of the API configuration. You deploy it to a **stage** such as `dev` or `prod`; each stage has its own URL, settings, logging and throttling.
- A **custom domain name** such as `api.example.com` maps to a stage. Its certificate comes from **AWS Certificate Manager**: for an edge-optimized endpoint it must be in `us-east-1`; for a regional endpoint, in the API's Region.

## Worked example

A delivery app exposes a public REST API, edge-optimized, at `api.example.com` with an ACM certificate from `us-east-1`. Customer calls use a Cognito user pool authorizer; partner companies get API keys in usage plans with their own rate limits and monthly quotas. AWS WAF is attached to block common attacks. The `GET /orders/{id}` method reads DynamoDB directly; `POST /orders` invokes a Lambda function. A separate HTTP API with a JWT authorizer serves the internal dashboard at lower cost, and a WebSocket API pushes driver locations to customers.

## Try it

1. In the API Gateway console in `us-east-1`, choose **Create API > HTTP API > Build**. Add an integration: **Lambda**, choose any test function (or create the `lab-hello` function first). API name: `lab-api`.
2. Keep the route the console proposes (`ANY /lab-hello`, named after your function) and the `$default` stage, then open the **Invoke URL** followed by `/lab-hello` in a browser: you should see the function's response.
3. Clean up: delete `lab-api` (and the test function if you created it).

## Exam tips

- "Per-client quotas with API keys" points to REST API usage plans.
- "Lowest cost API in front of Lambda with OIDC tokens" points to an HTTP API with a JWT authorizer.
- "Real-time two-way communication" points to a WebSocket API.
- "API reachable only from inside a VPC" points to a private REST API with an interface VPC endpoint.
- Throttling and caching protect back ends from spikes; a `429` means a limit was reached.

## Key terms

- **Integration**: the back end a route sends requests to.
- **Authorizer**: the mechanism that decides whether a caller may invoke the API.
- **Usage plan**: per-client throttling and quotas tied to API keys.
- **Stage**: a named deployment of an API, with its own URL and settings.
- **Throttling**: limiting request rates to protect back ends.
