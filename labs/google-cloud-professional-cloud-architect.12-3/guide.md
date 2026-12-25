# Lab: Call Google APIs well: Application Default Credentials, retries with backoff and quotas

**Goal:** give developers the right advice on calling Google Cloud APIs. You use a client library with Application Default Credentials (no key files), see exponential backoff with jitter handle transient errors, set a retry timeout on a real API call, and find the quotas that limit an API before they surprise you in production.

**Where and cost:** your `pca-lab` project, in Cloud Shell and the console. About 25 minutes. A few Cloud Storage API calls on an empty bucket cost nothing.

**Before you start:** watch the lesson "Calling Google APIs well: client libraries, credentials, retries and quotas". Continue in the project from the first lab. Cloud Shell includes Python 3.

## Step 1: Set up a Python environment

```bash
mkdir -p ~/api-calls && cd ~/api-calls
python3 -m venv .venv
source .venv/bin/activate
pip install --quiet google-cloud-storage
pip list 2>/dev/null | grep -E "google-(api-core|auth|cloud-storage) "
```

The list shows the versions of `google-api-core`, `google-auth` and `google-cloud-storage`.

## Step 2: Let Application Default Credentials find an identity

Application Default Credentials (ADC) look for credentials in a fixed order: the `GOOGLE_APPLICATION_CREDENTIALS` variable, then the file `gcloud auth application-default login` creates, then the attached service account of the platform the code runs on. The same code therefore works on a laptop, in Cloud Shell and on Cloud Run without changes, and without a key file.

```bash
cat > whoami.py <<'EOF'
import google.auth
from google.cloud import storage

credentials, project = google.auth.default()
print("Credential type:", type(credentials).__name__)
print("Project:", project)

client = storage.Client(project=project)
print("Buckets:", [b.name for b in client.list_buckets(max_results=5)])
EOF
python whoami.py
```

The output shows a credential type (in Cloud Shell, usually `Credentials` from the Compute Engine metadata server, which acts as your user), your project id and up to five bucket names, or an empty list.

Never create service account keys for code that runs on Google Cloud: attach a service account to the workload instead. For code outside Google Cloud, use Workload Identity Federation before you consider a key.

## Step 3: See exponential backoff with jitter

Transient errors such as `503 Service Unavailable` and `429 Too Many Requests` are normal in distributed systems. The right response is to retry with growing waits and a random element (jitter), so thousands of clients don't retry at the same moment. The `google-api-core` library, which every Python client library uses, provides this.

```bash
cat > backoff.py <<'EOF'
import time
from google.api_core import exceptions, retry

calls = {"n": 0}
start = time.monotonic()

def flaky_call():
    """Stands in for an API that is busy for the first three calls."""
    calls["n"] += 1
    print(f"attempt {calls['n']} at {time.monotonic() - start:4.1f}s")
    if calls["n"] < 4:
        raise exceptions.ServiceUnavailable("backend busy")
    return "ok"

backoff = retry.Retry(
    predicate=retry.if_exception_type(exceptions.ServiceUnavailable, exceptions.TooManyRequests),
    initial=1.0, multiplier=2.0, maximum=8.0, timeout=30.0,
    on_error=lambda e: print(f"  retrying after: {e}"),
)
print(backoff(flaky_call)())
EOF
python backoff.py
```

You see four attempts, three `retrying after: 503 backend busy` lines, then `ok`. The waits grow up to 1, 2 and 4 seconds, but each is a random time up to that limit, so your timings differ from run to run. That randomness is the jitter.

Run it twice and compare the times. Then note the four settings for your design document: which errors to retry (only transient ones: never a `400` or a `403`), the first wait, the growth factor and maximum wait, and an overall timeout.

## Step 4: Set a retry policy on a real call

Client libraries already retry idempotent calls by default. You can tune the policy per call, for example to give up sooner in a request path where a user is waiting:

```bash
cat > tuned.py <<'EOF'
from google.cloud import storage
from google.cloud.storage.retry import DEFAULT_RETRY

client = storage.Client()
fast_fail = DEFAULT_RETRY.with_timeout(10.0)
buckets = list(client.list_buckets(max_results=5, retry=fast_fail))
print(f"Listed {len(buckets)} bucket(s) with a 10-second retry budget")
EOF
python tuned.py
```

The output says how many buckets were listed. Nothing failed, so no retry happened; the call now has a 10-second budget instead of the default.

Write down the rule for non-idempotent calls, such as creating a resource or sending a payment: retry them only if the API gives you a way to make them idempotent, such as a request id or a precondition, or you may do the action twice.

## Step 5: Find the quotas that apply

1. In the console, open **IAM & Admin > Quotas & System Limits**.
2. In the filter, type `Cloud Storage` or another service you use, for example `Compute Engine API`. Each row shows a quota or system limit, its value, current usage and whether you can ask for more.
3. Select a Compute Engine quota such as **CPUs** for `us-central1` and open its details. You see the limit, the usage chart and, for adjustable quotas, the button to request an increase.
4. Note the two kinds of limits: rate quotas (requests per minute, which return `429` or `RESOURCE_EXHAUSTED` when exceeded) and allocation quotas (how many CPUs or IP addresses you can hold). Retries with backoff help with rate quotas; only a quota increase or a design change helps with allocation quotas.

Optionally, set an alert: open the quota's menu and select **Create usage alert** to get an email at, for example, 80% usage.

## Check your work

- `whoami.py` printed a credential type and your project without any key file.
- `backoff.py` showed growing, randomised waits and finished with `ok`.
- `tuned.py` listed buckets with a 10-second retry budget.
- You found at least one quota in **Quotas & System Limits** and know whether it is a rate or an allocation quota.

## Clean up

Nothing here costs money. Remove the folder:

```bash
deactivate
rm -rf ~/api-calls
```

## Troubleshooting

- **`DefaultCredentialsError: Your default credentials were not found`.** You are outside Cloud Shell, or the metadata server isn't reachable. Run `gcloud auth application-default login`, sign in, and run the script again.
- **`google.auth.default()` returns no project.** Set it with `gcloud config set project PROJECT_ID`, or pass `project=` to `storage.Client`.
- **`403 ... does not have storage.buckets.list access`.** Your account lacks a role that lists buckets. In your own lab project, you are an Owner; check that the project in the output is `pca-lab`.
