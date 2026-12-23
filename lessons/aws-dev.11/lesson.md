# API Gateway requests and responses: validation, mapping templates, proxy integration and errors

A client posts an order with no total, and your AWS Lambda function crashes on it. Another client gets **502 Bad Gateway** even though your function ran without an error. A browser call fails with a CORS error that only appears on some responses. All three are fixed at the API layer, not deep in your code, once you know where Amazon API Gateway checks, reshapes and answers requests.

## Request validation (REST APIs)

A REST API can reject bad requests **before your backend runs**. A **request validator** on a method checks:

- that required **query string parameters and headers** are present, and/or
- that the **body** matches a **model**: a JSON Schema (draft 4) describing the expected JSON.

```json
{
  "$schema": "http://json-schema.org/draft-04/schema#",
  "type": "object",
  "required": ["customerId", "total"],
  "properties": {
    "customerId": {"type": "string"},
    "total": {"type": "number", "minimum": 0}
  }
}
```

A request that fails gets **400 Bad Request** with a message such as `Invalid request body`. Your function is never invoked, so you don't pay for it and its code stays simpler. Keep business rules (does this customer exist?) in the backend.

## Mapping templates (non-proxy integrations)

With a **non-proxy** integration, a **mapping template** reshapes the request on its way to the backend, or the response on its way back. Templates are written in **Velocity Template Language (VTL)** and chosen by content type.

```
{
  "orderId": "$context.requestId",
  "customer": $input.json('$.customerId'),
  "total": $input.path('$.total')
}
```

- `$input` reads the request: `$input.json('$.x')` returns JSON, `$input.path('$.x')` returns a value, `$input.params('name')` reads a path, query or header parameter.
- `$context` holds request information such as `requestId`, `identity.sourceIp` and authorizer claims.
- `$util` has helpers such as `$util.escapeJavaScript()` and `$util.urlEncode()`.

Mapping templates let an **AWS service integration** call Amazon SQS or Amazon DynamoDB directly, and let you keep an old API contract while the backend changes. They do **not** apply to proxy integrations.

## Lambda proxy integration: the response contract

With a **Lambda proxy** integration, API Gateway passes the whole request in and expects this shape back:

```python
import json

def handler(event, context):
    return {
        "statusCode": 201,
        "headers": {"Content-Type": "application/json",
                    "Access-Control-Allow-Origin": "https://app.example.com"},
        "body": json.dumps({"orderId": "o-1001"}),   # a string, not a dict
        "isBase64Encoded": False,
    }
```

If the function returns anything else (a dictionary as `body`, no `statusCode`, or nothing at all), API Gateway can't build a response and the client gets **502 Bad Gateway** with `Malformed Lambda proxy response` in the execution logs. An unhandled exception in the function also ends as a 502.

## Gateway responses

When API Gateway itself rejects a request, it sends a **gateway response**. You can customise their status codes, headers and bodies, for example:

- `DEFAULT_4XX` and `DEFAULT_5XX` (all others),
- `ACCESS_DENIED`, `UNAUTHORIZED`, `MISSING_AUTHENTICATION_TOKEN`,
- `BAD_REQUEST_BODY`, `THROTTLED`, `INTEGRATION_TIMEOUT`.

## CORS

A browser on `https://app.example.com` calling an API on another domain first sends an **OPTIONS preflight** request, then checks `Access-Control-Allow-Origin` and related headers on the answer.

- **Enable CORS** on a REST API resource to add an OPTIONS method that answers the preflight.
- With **Lambda proxy**, API Gateway doesn't add headers to your function's responses: **the function must return them** too.
- Add the CORS headers to `DEFAULT_4XX` and `DEFAULT_5XX` gateway responses, or a browser hides the real error behind a CORS error.

## Status codes you'll see from the gateway

| Code | Usual cause |
|---|---|
| 400 | request validation failed |
| 403 | missing or denied auth, or a **wrong path or method** (`Missing Authentication Token`) |
| 429 | throttled by a rate limit or usage plan |
| 502 | malformed Lambda proxy response or a function error |
| 504 | integration timeout (29 seconds by default on REST APIs) |

## Binary data and payload size

To send or return binary content (images, PDFs), add the content types to the API's **binary media types** list, and return base64 data with `isBase64Encoded: true` from a proxy function. The API Gateway payload limit is **10 MB**; for bigger files, use Amazon S3 presigned URLs instead.

When you can't tell which layer answered, turn on CloudWatch **execution logs** for the stage while you debug: they show the request after validation, what was sent to the backend and what came back.

## Try it

1. On a REST API with a Lambda proxy `POST /orders`, create a model from the schema above and set **Request validator** to **Validate body** on the method.
2. Deploy to a stage and run `curl -i -X POST <invoke-url>/orders -H 'Content-Type: application/json' -d '{"customerId": "c-1"}'`: you get 400.
3. Send a valid body and get your function's response.
4. Clean up: delete the API, the function and its log group.

## Exam tips

- Request validators return 400 before the backend runs; models are JSON Schema.
- Mapping templates (VTL) work only with non-proxy integrations.
- A Lambda proxy function must return `statusCode`, `headers` and a string `body`, or the client gets 502.
- 502 means a bad backend response; 504 means the integration timed out.
- With proxy integrations, the function must return CORS headers itself.

## Key terms

- **Model**: a JSON Schema for a request or response body.
- **Mapping template**: a VTL script that reshapes a payload.
- **Gateway response**: the response API Gateway sends when it rejects a request itself.
- **Preflight**: the browser's OPTIONS request before a cross-origin call.
