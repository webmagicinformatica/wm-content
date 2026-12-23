# Troubleshooting FM API integrations: access, validation, throttling and timeouts

A team moves its chat feature from a test account to production and switches to a cross-Region inference profile. The first calls fail with `AccessDeniedException`, even though the role has worked for months. An hour later, after a fix, traffic peaks and some calls fail with `ThrottlingException`. Every Amazon Bedrock error has a name, and the name tells you where to look. Learn the names, and most incidents take minutes instead of hours.

## The exceptions and their usual causes

| Exception | HTTP status | Usual causes | First fix |
|---|---|---|---|
| `AccessDeniedException` | 403 | Missing IAM action; wrong resource ARN; an SCP denies the action or Region; cross-Region destinations not allowed; provider first-time-use form not submitted | Read the message, then check the policy against the exact ARN called |
| `ValidationException` | 400 | Wrong model ID; model needs an inference profile; unsupported parameter or content type; malformed messages; schema errors; input too long | Fix the request; retrying will not help |
| `ResourceNotFoundException` | 404 | Model ID or profile does not exist in this Region, or the model reached end of life | Check the model catalog and the model's lifecycle status |
| `ThrottlingException` | 429 | Requests or tokens per minute above your quota | Retry with backoff; spread load; ask for a quota increase |
| `ServiceQuotaExceededException` | 400 | A quota is exhausted, for example tokens per day | Check Service Quotas; reduce usage or request more |
| `ModelTimeoutException` | 408 | The model took too long on this request | Smaller input or output, streaming, longer client timeout |
| `ServiceUnavailableException` / `InternalServerException` | 503 / 500 | Temporary service-side problem | Retry with backoff; fail over to another Region or model |

A useful rule: **4xx errors other than throttling are your request or your permissions**, so retrying the same request fails again. **Throttling, timeouts and 5xx errors are often temporary**, so retries with backoff help.

## Access denied: the checklist

1. **Action.** `Converse` needs `bedrock:InvokeModel`; `ConverseStream` needs `bedrock:InvokeModelWithResponseStream`.
2. **Resource ARN.** A foundation model ARN looks like `arn:aws:bedrock:us-east-1::foundation-model/<model-id>` (no account ID). An inference profile ARN includes your account: `arn:aws:bedrock:us-east-1:<account-id>:inference-profile/<profile-id>`. A policy that allows one does not allow the other.
3. **Cross-Region inference.** With a geographic or global profile, the request can run in another Region. The policy must allow the **profile** and the **foundation model in every destination Region** the profile can route to. This is the classic cause in the opening story.
4. **SCPs.** An organisation policy that denies Regions with `aws:RequestedRegion`, or denies specific models, overrides any IAM allow. Check with your organisation's administrators.
5. **Provider requirements.** Anthropic models need the one-time first-time-use form for the account.

CloudTrail helps here: a denied call appears with an error code, the calling identity and the request details. `InvokeModel` and `Converse` calls are management events, so they appear in CloudTrail **Event history** by default; knowledge base retrieval and agent calls are data events that must be turned on in a trail.

## Validation errors: read the message

The message usually names the problem:

- **Model ID**: a typo, or a model that must be called through an **inference profile ID** rather than its plain model ID. Copy IDs from the Amazon Bedrock model catalog.
- **Parameters**: `inferenceConfig` takes `maxTokens`, `temperature`, `topP` and `stopSequences`. Model-specific settings such as `top_k` go in `additionalModelRequestFields`.
- **Content**: an image sent to a text-only model, or a document type the model does not accept.
- **Messages**: the conversation must start with a `user` turn and alternate roles; a `toolResult` must answer a matching `toolUse`.
- **Schemas**: a tool's `inputSchema` or a structured-output schema that breaks the rules, such as an object without `additionalProperties` set to false.

## Throttling and timeouts

For throttling, configure the SDK to retry with exponential backoff and jitter. In boto3, the `adaptive` retry mode also slows the client down when it is throttled. Beyond retries: use a **cross-Region inference profile** to spread load, move offline work to **batch inference**, cache repeated prompts, and request a higher quota in **Service Quotas**.

For timeouts, shorten the input or the requested output, use **ConverseStream** so the first tokens arrive early, and raise the client's read timeout for long generations.

## Validate, log, analyse

- **Validate before calling**: check roles, required fields and an estimate of input size in your code, so bad requests fail fast with a clear message.
- **Log the request ID** of every call and every error. It ties your application log to invocation logs and to an AWS support case.
- **Analyse the response** too: a successful call can still end with `stopReason` `max_tokens` or `guardrail_intervened`.

```python
import boto3
from botocore.config import Config
from botocore.exceptions import ClientError

config = Config(retries={"max_attempts": 6, "mode": "adaptive"}, read_timeout=300)
client = boto3.client("bedrock-runtime", region_name="us-east-1", config=config)

messages = [{"role": "user", "content": [{"text": "Summarise our refund policy in two sentences."}]}]

try:
    response = client.converse(modelId="<inference-profile-id>", messages=messages)
    print(response["ResponseMetadata"]["RequestId"], response["stopReason"])
except ClientError as err:
    code = err.response["Error"]["Code"]
    request_id = err.response["ResponseMetadata"].get("RequestId")
    print(f"{code} request={request_id}: {err.response['Error']['Message']}")
    if code in ("AccessDeniedException", "ValidationException", "ResourceNotFoundException"):
        raise
```

The client retries throttling and temporary errors up to six attempts with adaptive backoff, and allows up to 300 seconds for a response. Errors that retrying cannot fix are logged with their code and request ID, then raised.

## Where to look

- **AWS CloudTrail**: who called what, and denied calls with their error codes.
- **Model invocation logs** (CloudWatch Logs or Amazon S3): the request and response for a request ID.
- **AWS X-Ray**: which step of a request was slow, for example retrieval, the model call or a tool.
- **CloudWatch Logs Insights**: count errors by code and model across your application logs; the CloudWatch metrics `InvocationThrottles`, `InvocationClientErrors` and `InvocationServerErrors` show trends.

## Exam tips

- `AccessDeniedException` with a **cross-Region profile** points to missing permissions on the **profile or the destination Regions' models**, or an SCP denying a Region.
- `ValidationException` means **fix the request**; retries do not help.
- `ThrottlingException` points to **backoff with jitter**, spreading load across Regions, batch, or a quota increase.
- `ModelTimeoutException` points to smaller requests, **streaming** or a longer client timeout.
- To trace one failed call, start from its **request ID**.

## Key terms

- **Exponential backoff with jitter**: waiting longer after each retry, with a random element so clients do not retry together.
- **Request ID**: the unique identifier AWS returns for each API call.
- **SCP (service control policy)**: an AWS Organizations policy that sets the maximum permissions in member accounts.
- **Quota**: a limit on requests or tokens for an account and Region.
