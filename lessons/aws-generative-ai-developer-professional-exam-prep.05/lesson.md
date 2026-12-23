# Switching models without code changes: Lambda, API Gateway and AWS AppConfig

A provider announces that the model your application uses is moving to Legacy status. The model ID is hard-coded in six services owned by four teams, and each change needs a code review, a build and a deployment. Meanwhile a newer, cheaper model is waiting. The exam asks how to design so that this is a configuration change, not a project.

## Why hard-coded model IDs hurt

Model choices change for many reasons:

- **New versions** arrive with better quality or lower prices.
- **Lifecycle**: a model moves to Legacy and then End-of-Life.
- **Price changes** make another model better value.
- **Outages or throttling** call for a fallback model.
- **Per-tenant needs**: one customer must stay on a model approved by their compliance team.

If the model ID, prompt version and parameters live in code, every one of these events means a redeployment.

## The pattern: one internal API, configuration outside the code

1. Clients call **one internal API** on **Amazon API Gateway**. They never name a model.
2. API Gateway invokes an **AWS Lambda** function, the abstraction layer.
3. The function reads the **model ID, prompt version and inference parameters** from configuration at run time.
4. It calls Amazon Bedrock with the **Converse API**, and returns a response in your own format.

The Converse API makes this practical: because the request and response shapes are the same for every model, changing providers is mostly a change of model ID, not of parsing code. Provider-specific settings that do differ can sit in the configuration too.

## AWS AppConfig

**AWS AppConfig** (part of AWS Systems Manager) stores and deploys application configuration safely:

- **Feature flags** turn behaviour on or off, for example "use the new summariser model".
- **Freeform configuration** holds any JSON or YAML document, such as a routing table of use cases to models.
- **Validators** check a configuration before it is deployed: a JSON Schema validator or a Lambda function. A typo in a model ID can be caught before any user sees it.
- **Deployment strategies** roll a change out gradually over a period you choose, instead of all at once.
- **Automatic rollback**: if a CloudWatch alarm you attach goes into alarm during the deployment, AppConfig rolls back to the previous version.

Lambda functions usually read AppConfig through the **AWS AppConfig Agent Lambda extension**, which caches the configuration and serves it on a local HTTP endpoint, so each request does not call the service.

## Parameter Store for simple values

For a single value, such as one model ID, **AWS Systems Manager Parameter Store** is enough: a parameter like `/genai/model-id` that code reads at start-up. Standard parameters have no extra charge. It has no validators, gradual deployment or alarm-based rollback, so choose AppConfig when a bad value could hurt many users.

| Need | Parameter Store | AWS AppConfig |
|---|---|---|
| One simple value | Good fit | Works, more setup |
| Validation before deploy | No | Yes |
| Gradual rollout and rollback on alarm | No | Yes |
| Feature flags and structured configs | Limited | Yes |

## Routing tables and testing a new model

A freeform configuration can hold a **routing table**: per use case or per tenant, which model, prompt version and parameters to use. A tenant who must stay on an approved model gets its own entry. To try a new model safely, the table can send a small share of traffic to the candidate; you compare quality, latency and cost, then raise the share or roll back by changing the configuration.

## Worked example

The configuration document in AppConfig:

```json
{
  "routes": {
    "default":   {"modelId": "<inference-profile-id-a>", "maxTokens": 500, "temperature": 0.2},
    "summaries": {"modelId": "<inference-profile-id-b>", "maxTokens": 300, "temperature": 0.1}
  }
}
```

The Lambda function behind API Gateway, with the AppConfig Agent extension added:

```python
import json
import urllib.request
import boto3

bedrock = boto3.client("bedrock-runtime")
CONFIG_URL = "http://localhost:2772/applications/genai-app/environments/prod/configurations/model-routing"

def handler(event, context):
    body = json.loads(event.get("body") or "{}")
    with urllib.request.urlopen(CONFIG_URL) as r:
        routes = json.loads(r.read())["routes"]
    route = routes.get(body.get("useCase", "default"), routes["default"])
    response = bedrock.converse(
        modelId=route["modelId"],
        messages=[{"role": "user", "content": [{"text": body.get("text", "")}]}],
        inferenceConfig={"maxTokens": route["maxTokens"], "temperature": route["temperature"]},
    )
    answer = response["output"]["message"]["content"][0]["text"]
    return {"statusCode": 200, "body": json.dumps({"answer": answer, "model": route["modelId"]})}
```

To move summaries to a new model, you deploy a new configuration version with a gradual strategy and an alarm on error rate. No code changes, no Lambda redeploy, and an automatic rollback if errors rise. The function's IAM role must allow the new model and inference profile.

## Try it

1. In AWS CloudShell, create a parameter: `aws ssm put-parameter --name /genai-demo/model-id --type String --value "<inference-profile-id>"`.
2. Read it back: `aws ssm get-parameter --name /genai-demo/model-id --query Parameter.Value --output text`.
3. Update it with `--overwrite` and a second model ID, and read it again.
4. Clean up: `aws ssm delete-parameter --name /genai-demo/model-id`.

## Exam tips

- "Switch models or providers without code modifications" points to **Lambda behind API Gateway reading AWS AppConfig** (or Parameter Store) and calling the **Converse API**.
- "Catch a bad configuration before it reaches users" points to **AppConfig validators**; "roll back automatically" points to a deployment strategy with a **CloudWatch alarm**.
- Hard-coding model IDs in each client is the wrong answer whenever lifecycle or price changes appear in the question.
- When the new model fails with `AccessDeniedException`, check that the IAM policy allows the new model and inference profile ARNs.

## Key terms

- **Abstraction layer**: an internal API that hides which model serves a request.
- **AWS AppConfig**: a service to validate and gradually deploy configuration, with rollback.
- **Feature flag**: a switch in configuration that turns behaviour on or off.
- **Routing table**: configuration mapping use cases or tenants to models and parameters.
