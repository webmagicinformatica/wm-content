# API Gateway stages, deployments, custom domains, throttling and usage plans

You change a REST API in the console, call it, and nothing is different. Later, a partner's script floods the API and slows it down for everyone else. Both problems are about how an Amazon API Gateway REST API is **released** and **shared**: deployments and stages decide what callers see, and throttling and usage plans decide how much each caller gets.

## Deployments and stages

Editing a REST API changes only its working draft. A **deployment** is a **snapshot** of the API at that moment. A **stage** (`dev`, `test`, `prod`) points at one deployment and has its own invoke URL:

```
https://a1b2c3d4e5.execute-api.us-east-1.amazonaws.com/prod/orders
```

So a change goes live only when you **deploy it to a stage**. Each stage has its own settings: logging, throttling, caching and stage variables. (HTTP APIs can deploy to the `$default` stage automatically.)

## Stage variables

A **stage variable** is a name-value pair on a stage, like an environment variable for the API. A common use is pointing each stage at a different **Lambda alias**:

```
arn:aws:lambda:us-east-1:111122223333:function:orders:${stageVariables.lambdaAlias}
```

With `lambdaAlias=dev` on the dev stage and `lambdaAlias=prod` on the prod stage, one API definition calls different versions of the function. Because the ARN is built at run time, API Gateway can't add permissions for you: **each alias needs a resource-based policy statement** allowing API Gateway to invoke it, for example with `aws lambda add-permission --qualifier prod`.

## Canary releases

A REST API stage can have **canary settings**: a percentage of traffic (for example 10%) goes to a new deployment, while the rest stays on the current one. The canary can override stage variables, and it has its own logs and metrics. When it looks healthy, you **promote** it; otherwise you remove it.

## Custom domain names

Callers shouldn't see `a1b2c3d4e5.execute-api...`. A **custom domain name** such as `api.example.com` needs:

- an **AWS Certificate Manager** certificate for the name (for an edge-optimized endpoint the certificate must be in `us-east-1`; for a Regional endpoint, in the API's Region);
- **base path mappings** (for example `/orders` to the `orders` API's `prod` stage), or **routing rules**, which can also route by header; check the current documentation for which API types support them;
- a DNS record: in **Amazon Route 53**, an **alias record** to the domain's API Gateway target name.

## Throttling

API Gateway protects your backend with a **token bucket**: a **rate** (steady requests per second) and a **burst** (how many can arrive at once). Limits apply at several levels:

- the **account** in each Region (by default 10,000 requests per second with a burst of 5,000; check the current quotas);
- the **stage** and individual **methods**, which you set lower;
- each **client**, through usage plans.

Requests over a limit get **429 Too Many Requests**. Clients should retry with backoff.

## Usage plans and API keys

A **usage plan** sets per-client **throttling** (rate and burst) and a **quota** (requests per day, week or month) for one or more API stages. Clients are identified by **API keys** linked to the plan; they send the key in the `x-api-key` header, and the method must have **API key required** turned on.

**API keys are not authentication.** They are easy to share or leak, and they identify a client for metering. Protect the API with IAM, Amazon Cognito or a Lambda authorizer as well.

## Mock integrations

A **mock integration** returns a response from API Gateway itself. Use it to publish a `GET /health` route, or to give front-end teams a working contract before the backend exists.

## Logs and metrics

- **Execution logs**: what API Gateway did with each request (useful for debugging, verbose).
- **Access logs**: one line per request in a format you choose with `$context` variables, such as `$context.requestId` and `$context.status`.
- **Metrics** in Amazon CloudWatch: `Count`, `Latency` (total), `IntegrationLatency` (backend only), `4XXError` and `5XXError`. If `Latency` is high but `IntegrationLatency` is low, the time is spent in API Gateway (auth, mapping), not your backend.

## Worked example

```python
import boto3
apigw = boto3.client("apigateway")
API = "a1b2c3d4e5"

apigw.create_deployment(restApiId=API, stageName="prod",
                        variables={"lambdaAlias": "prod"})

plan = apigw.create_usage_plan(name="partners-basic",
    apiStages=[{"apiId": API, "stage": "prod"}],
    throttle={"rateLimit": 10, "burstLimit": 20},
    quota={"limit": 1000, "period": "DAY"})
key = apigw.create_api_key(name="partner-a", enabled=True)
apigw.create_usage_plan_key(usagePlanId=plan["id"], keyId=key["id"], keyType="API_KEY")
```

This deploys the API to `prod` with a stage variable, then gives partner A an API key with 10 requests per second, bursts of 20 and 1,000 requests a day.

## Try it

1. On a test REST API, add a `GET /health` method with a **mock** integration returning `{"status": "ok"}`, and deploy it to a new stage `dev`.
2. Call the invoke URL with `curl`, then set **Method request > API key required** to true, redeploy, and call again: you get 403.
3. Create a usage plan for the `dev` stage, an API key, and call with `-H "x-api-key: <key>"`: you get 200.
4. Clean up: delete the usage plan, the API key and the API.

## Exam tips

- Changes reach callers only after a deployment to a stage; each stage has its own URL and settings.
- Stage variables can point stages at Lambda aliases; each alias needs its own invoke permission.
- Usage plans set per-client throttles and quotas; API keys identify clients but are not authentication.
- 429 means throttling at the account, stage, method or usage-plan level.
- Mock integrations let you build and test an API before the backend exists.

## Key terms

- **Deployment**: a snapshot of a REST API's configuration.
- **Stage**: a named reference to a deployment, with its own URL and settings.
- **Stage variable**: a name-value pair on a stage, used in integration settings.
- **Usage plan**: per-client throttling and quotas, tied to API keys.
