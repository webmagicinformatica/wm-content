# Amazon API Gateway: REST, HTTP and WebSocket APIs and integration types

You need a public HTTPS endpoint for an order service. You could run servers, load balancers and an authentication layer yourself, or you could put **Amazon API Gateway** in front of your code. The first decision is which kind of API to create; the second is how each route reaches your backend. Get those right and most of the later choices follow.

## What API Gateway does

Amazon API Gateway is a managed front door for **HTTPS and WebSocket APIs**. It takes care of:

- **authentication and authorization** (IAM, Amazon Cognito, JWT and Lambda authorizers);
- **throttling** and quotas;
- **request and response transformation** and validation;
- **monitoring** with Amazon CloudWatch metrics and logs;
- **stages** such as `dev` and `prod`, each with its own URL.

You pay per request (and per connection minute for WebSocket APIs), with no servers to manage.

## Three API types

| | REST API | HTTP API | WebSocket API |
|---|---|---|---|
| Best for | full-featured APIs | simple, low-cost proxies | two-way, real-time messages |
| Auth | IAM, Cognito user pools, Lambda authorizers | IAM, **JWT authorizers**, Lambda authorizers | IAM, Lambda authorizers |
| Extras | API keys and usage plans, request validation, mapping templates, caching, AWS WAF, private endpoints, response streaming | automatic deployments, built-in CORS | `$connect`, `$disconnect`, `$default` routes |

**REST APIs** have the most features. Choose one when you need API keys and usage plans, request validation, mapping templates, caching, AWS WAF or a private API. REST APIs also support **response streaming**, so a backend can send a large or slow response in pieces.

**HTTP APIs** are simpler and cost less per request. They have **JWT authorizers** that check tokens from any OpenID Connect provider, including Amazon Cognito, and a `$default` stage that can deploy changes automatically. Choose one when a plain proxy to Lambda or an HTTP backend is enough.

**WebSocket APIs** keep a connection open so the server can push messages, for chat, live dashboards or notifications. A **route selection expression** picks a route from each message (for example `$request.body.action`). Three routes are special: `$connect`, `$disconnect` and `$default` (no other route matches). The backend sends messages back to a client through the **@connections API**, using the client's connection ID.

## Endpoint types

- **Edge-optimized** (REST only): requests enter at the nearest CloudFront point of presence; good for clients spread around the world.
- **Regional**: requests go straight to the Region; best for clients in the same Region, or when you put your own CloudFront distribution in front.
- **Private** (REST only): reachable only from your VPCs through an **interface VPC endpoint** for `execute-api`.

## Integration types

An **integration** connects a route or method to the backend.

| Type | What it does |
|---|---|
| **Lambda proxy** (`AWS_PROXY`) | passes the whole request to the function as the event; the function returns status code, headers and body |
| **Lambda custom** (`AWS`, non-proxy) | you map the request and response yourself with mapping templates |
| **HTTP proxy** | passes the request through to an HTTP endpoint |
| **HTTP** (non-proxy) | an HTTP endpoint with mapping templates |
| **AWS service** | calls an AWS API directly, for example Amazon SQS `SendMessage`, with no Lambda in between |
| **Mock** | API Gateway returns a response itself, with no backend |

On a REST API, a request passes through four stages you can configure: **method request** (auth, validation), **integration request** (mapping to the backend), **integration response** and **method response**. With proxy integrations, the middle two pass straight through.

## Timeouts: why long work goes asynchronous

A REST API waits **29 seconds** by default for an integration. For Regional and private REST APIs you can request a higher limit, but a client waiting a long time is usually a design smell. For long work, accept the request, put it on a queue (an AWS service integration to Amazon SQS does this with no code), return **202 Accepted** with an ID, and let the client check back later.

## Worked example

A Lambda proxy handler for `POST /orders`:

```python
import json

def handler(event, context):
    order = json.loads(event.get("body") or "{}")
    return {
        "statusCode": 201,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({"orderId": "o-1001", "total": order.get("total")}),
    }
```

API Gateway passes the method, path, headers and body string in the event, and turns the returned dictionary back into an HTTP response.

## Try it

1. Create a Python function `dev-api` with the handler above.
2. In the API Gateway console, choose **Create API > HTTP API**, add a Lambda integration to `dev-api`, set the route to `POST /orders`, and keep the `$default` stage with automatic deployment.
3. Copy the **Invoke URL** and run `curl -X POST <invoke-url>/orders -H 'Content-Type: application/json' -d '{"total": 42}'` in AWS CloudShell.
4. Clean up: delete the API, the function and its log group.

## Exam tips

- Need API keys, usage plans, request validation, caching or AWS WAF? Choose a REST API. Need a cheap proxy with JWT auth? Choose an HTTP API.
- WebSocket APIs use `$connect`, `$disconnect` and `$default` routes and post back through `@connections`.
- Lambda proxy passes the whole request through; non-proxy integrations use mapping templates.
- An AWS service integration can call Amazon SQS or other services directly, with no Lambda function.
- REST integrations time out at 29 seconds by default; move long work to an asynchronous pattern.

## Key terms

- **Integration**: the connection from an API method or route to its backend.
- **Lambda proxy integration**: the whole request is the event; the function builds the response.
- **Edge-optimized endpoint**: a REST endpoint served through CloudFront locations.
- **JWT authorizer**: an HTTP API authorizer that validates OpenID Connect tokens.
