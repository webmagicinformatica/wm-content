# Securing APIs: IAM, Amazon Cognito and Lambda authorizers in API Gateway

Your API works, and anyone on the internet can call it. Some callers are your own backend services, some are signed-in users of a mobile app, and one partner sends a custom token from their own system. Amazon API Gateway can check each kind of caller **before** your code runs, so the backend only ever sees requests that passed.

## IAM authorization

With **IAM authorization** (`AWS_IAM` on REST APIs, IAM on HTTP and WebSocket APIs), callers sign each request with **Signature Version 4 (SigV4)** using AWS credentials. API Gateway checks the signature and that the caller's identity policy allows `execute-api:Invoke` on the method:

```json
{ "Effect": "Allow", "Action": "execute-api:Invoke",
  "Resource": "arn:aws:execute-api:us-east-1:111122223333:a1b2c3d4e5/prod/GET/orders" }
```

Best for **AWS-to-AWS** callers: Lambda functions, containers, other accounts' roles, or apps with temporary credentials from a Cognito identity pool. The AWS SDKs sign requests for you. Cross-account callers also need the REST API's resource policy to allow them.

## Amazon Cognito user pool authorizers (REST APIs)

A **Cognito user pool** signs users in and issues JSON Web Tokens (JWTs). A **Cognito user pool authorizer** on a REST API validates the token in the `Authorization` header: signature, expiry and issuer. Send the **ID token** for identity; send the **access token** when the method requires **OAuth scopes** (for example `orders/read`).

Don't confuse the two Cognito parts: a **user pool** authenticates users and issues tokens; an **identity pool** exchanges a token for **temporary AWS credentials**, which the app then uses with IAM authorization.

## JWT authorizers (HTTP APIs)

HTTP APIs use a **JWT authorizer**: you give it an **issuer** URL and an **audience** (client ID), and it validates tokens from any OpenID Connect or OAuth 2.0 provider, including Cognito. You can require scopes per route.

## Lambda authorizers

When the token is custom, or the decision needs your own logic, a **Lambda authorizer** runs a function first:

- **TOKEN** type (REST APIs): receives one header value, such as a bearer token.
- **REQUEST** type: receives headers, query strings, stage variables and context, so it can combine several inputs.

The function returns a **principal ID**, an **IAM policy** that allows or denies `execute-api:Invoke`, and optional **context** values passed to the backend. HTTP APIs can also use a simple response (`{"isAuthorized": true}`).

**Caching**: API Gateway can cache the authorizer's result for a TTL (300 seconds by default, up to one hour; 0 turns it off), keyed by the token or by the identity sources you choose. Caching cuts latency and cost, but a cached policy is reused for **every method** the caller hits until it expires, so return a policy that covers all the methods that caller may use, or a policy that's too narrow causes unexpected 403s.

## Resource policies

A **resource policy** on a REST API says who may call it at all: only certain AWS accounts, only source IP ranges (`aws:SourceIp`), or only through a VPC endpoint (`aws:SourceVpce`, required for **private APIs**). It works together with the authorizers above.

## Identity in the backend

The backend reads who called from `requestContext`:

| Authorizer | Where the identity is |
|---|---|
| Cognito (REST) | `requestContext.authorizer.claims` |
| JWT (HTTP API) | `requestContext.authorizer.jwt.claims` |
| Lambda | `requestContext.authorizer.principalId` and the context keys |
| IAM | `requestContext.identity` (REST) or `requestContext.authorizer.iam` (HTTP API) |

Use the `sub` claim, not a user ID from the request body, to decide whose data to return.

## Errors and protection

- **401 Unauthorized**: no token or an invalid one (the identity source is missing, or the authorizer rejects it).
- **403 Forbidden**: the caller is known but not allowed (a deny policy, a resource policy, missing scope or a failed IAM check).
- **AWS WAF** on REST APIs adds rate-based rules and managed rules for common exploits.

## Worked example

An orders API has four doors. Internal services call `POST /orders/sync` with **IAM** authorization. The mobile app's users call `GET /orders` with a **Cognito** access token carrying the `orders/read` scope. A partner calls `GET /partner/orders` with its own token, checked by a **Lambda authorizer** with a five-minute cache. A **resource policy** limits `/partner` to the partner's IP range. The Lambda backend reads `sub` from the claims and returns only that user's orders.

## Try it

1. Create a Python Lambda function named `dev-hello` with the default code.
2. In the API Gateway console, create an **HTTP API** with a Lambda integration to `dev-hello` and a route `GET /hello`.
3. Under **Authorization**, attach **IAM** to the route.
4. In CloudShell, run `curl -i https://<api-id>.execute-api.us-east-1.amazonaws.com/hello`: you get **403**.
5. Sign the request: run `eval "$(aws configure export-credentials --format env)"`, then `curl -i --aws-sigv4 "aws:amz:us-east-1:execute-api" --user "$AWS_ACCESS_KEY_ID:$AWS_SECRET_ACCESS_KEY" -H "x-amz-security-token: $AWS_SESSION_TOKEN" https://<api-id>.execute-api.us-east-1.amazonaws.com/hello`: you get **200**.
6. Clean up: delete the API, the function and its log group.

## Exam tips

- AWS services or roles calling the API: **IAM authorization** with SigV4.
- Users signed in with a Cognito user pool: **Cognito authorizer** (REST) or **JWT authorizer** (HTTP API).
- Custom tokens or logic: **Lambda authorizer** (TOKEN or REQUEST), with result caching.
- Restrict by account, IP or VPC endpoint: a **resource policy** on a REST API.
- 401 means not authenticated; 403 means authenticated but not allowed.

## Key terms

- **SigV4**: the AWS request-signing process.
- **User pool / identity pool**: Cognito sign-in and tokens / temporary AWS credentials.
- **Lambda authorizer**: a function that returns an IAM policy for a request.
- **Resource policy**: a policy on the API itself that limits who can call it.
