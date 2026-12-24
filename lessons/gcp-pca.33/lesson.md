# Calling Google APIs well: client libraries, credentials, retries and quotas

A nightly job copies thousands of files through the Cloud Storage API. One night it fails halfway with a `429 Too Many Requests` error and stops. When someone looks at the code, they also find a service account key file checked into the repository. Both problems are common, and both are avoidable. Code that calls Google Cloud APIs well uses the right library, gets credentials safely, retries sensibly and respects quotas.

## Three ways to call an API

| Option | What it is | When |
|---|---|---|
| **Cloud Client Libraries** | Idiomatic, hand-tuned libraries per language, such as `google-cloud-storage` for Python | The **recommended** default |
| **Google API Client Libraries** | Older libraries generated from API discovery documents, one style for every API | When no Cloud Client Library covers the API |
| **REST or gRPC directly** | Your own HTTP or gRPC calls | Unusual cases, or languages without a library |

Cloud Client Libraries handle authentication, pagination and many retries for you, and many use gRPC for performance.

## Application Default Credentials

**Application Default Credentials (ADC)** is how client libraries find credentials without you hard-coding them. The lookup order is:

1. The **`GOOGLE_APPLICATION_CREDENTIALS`** environment variable, if set, pointing to a credential file (for example, a Workload Identity Federation configuration).
2. Your own user credentials from **`gcloud auth application-default login`**, for local development.
3. The **attached service account** from the metadata server, when the code runs on Compute Engine, GKE, Cloud Run and similar services.

In production, attach a service account to the workload and let ADC find it. Avoid **service account key files**: they are long-lived secrets that leak. Outside Google Cloud, use Workload Identity Federation instead of keys.

## Retries with exponential backoff and jitter

Some errors are temporary: **429** (too many requests or quota exceeded) and **5xx** errors such as 500, 502, 503 and 504. Retry them with **exponential backoff**: wait a short time, then double the wait each attempt, up to a maximum, with a total deadline. Add **jitter**, a random part of each wait, so that many clients don't retry at exactly the same moment.

- Don't retry errors that will not change, such as 400 (bad request) or 403 (permission denied).
- Retry only **idempotent** operations, ones that give the same result when repeated, or make them idempotent, for example with a request ID or a precondition.
- Cloud Client Libraries already retry many idempotent calls; you can tune the policy.

## Quotas and rate limits

Every API has **quotas**, such as requests per minute per project. To stay inside them:

- View usage and **request increases** on the **Quotas & System Limits** page in the console.
- Use **batch requests** where the API supports them, so many operations share one call.
- Use **pagination**: request lists page by page with page tokens, rather than everything at once.
- Spread load over time, and alert on quota usage before you hit the limit.

## Endpoints and network path

- Some services offer **regional endpoints**, such as `us-central1-aiplatform.googleapis.com`, which keep requests and processing in one region.
- **Private Service Connect endpoints for Google APIs** give the APIs an internal IP address in your VPC, so private workloads reach them without the internet. Private Google Access is the simpler alternative for VMs without external addresses.

## Least privilege for the caller

Give the calling identity only the IAM roles it needs, on the narrowest resource, such as one bucket. On Compute Engine, access scopes also limit a VM's service account; the usual practice is the `cloud-platform` scope with tight IAM roles.

## Observability

Client libraries can emit traces and metrics, increasingly through OpenTelemetry. Send traces to Cloud Trace and watch error rates and latency per API method, so you see 429s and slow calls before users do.

## Worked example: a retry policy in Python

```python
from google.api_core import exceptions, retry
from google.cloud import storage

client = storage.Client()  # credentials from ADC

policy = retry.Retry(
    predicate=retry.if_exception_type(
        exceptions.TooManyRequests, exceptions.ServiceUnavailable),
    initial=1.0, multiplier=2.0, maximum=30.0, timeout=300.0)

for blob in client.list_blobs("my-bucket", retry=policy):
    print(blob.name)
```

The client finds credentials with ADC, waits 1, 2, 4 and up to 30 seconds (with jitter) between attempts for 429 and 503 errors, gives up after 300 seconds, and pages through the bucket automatically.

## Try it

1. In Cloud Shell, ADC already works. Print a token: `gcloud auth application-default print-access-token | cut -c1-20`.
2. Call the REST API directly: `curl -s -H "Authorization: Bearer $(gcloud auth application-default print-access-token)" "https://storage.googleapis.com/storage/v1/b?project=PROJECT_ID"`.
3. Do the same with a library: `pip install google-cloud-storage`, then `python3 -c "from google.cloud import storage; print([b.name for b in storage.Client().list_buckets()])"`.
4. Open **IAM & Admin > Quotas & System Limits** and filter for the Cloud Storage API.
5. Nothing was created. If you ran `gcloud auth application-default login` on your own laptop, remove the credentials with `gcloud auth application-default revoke`.

## Exam tips

- "No key files" plus "code on Google Cloud" means an attached service account found by ADC.
- 429 and 5xx: retry with exponential backoff and jitter; 4xx such as 403: fix the cause.
- Private workloads calling Google APIs: Private Google Access or Private Service Connect endpoints.
- Prefer Cloud Client Libraries over generated libraries or raw REST.

## Key terms

- **ADC:** the standard way libraries find credentials.
- **Exponential backoff:** waiting longer after each failed attempt.
- **Jitter:** randomness added to each wait.
- **Idempotent:** safe to repeat with the same result.
