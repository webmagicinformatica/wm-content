# Google Cloud client libraries for Python: Application Default Credentials and Cloud Storage

You have a script that uploads a daily report and lists older ones, and it needs to run in three places: on your laptop while you develop it, in a Cloud Run service, and in a CI pipeline. You don't want three versions of the code, and you certainly don't want a key file copied to each place. Google Cloud's Python client libraries and **Application Default Credentials** solve both problems.

## Client libraries, one per service

Google Cloud publishes **idiomatic client libraries** for Python, one package per service, on PyPI:

- `google-cloud-storage` for Cloud Storage
- `google-cloud-pubsub` for Pub/Sub
- `google-cloud-bigquery` for BigQuery
- and many more, all named `google-cloud-<service>`

Add the one you need, for example `uv add google-cloud-storage`. Each library follows the same pattern: create a **client**, get a **resource** from it, call **methods** on the resource, and loop over **iterators** for lists.

## Application Default Credentials (ADC)

ADC is a lookup order the libraries follow to find credentials automatically, like a valet who already knows which car is yours, whether you are at home, at the office or in the cloud:

1. **The `GOOGLE_APPLICATION_CREDENTIALS` environment variable**, if set, pointing to a credentials file. This is how workload identity federation configurations are used outside Google Cloud, for example from CI.
2. **Your own login** from `gcloud auth application-default login`, stored by the gcloud CLI on your machine. This is the normal choice for local development.
3. **The attached service account** of the resource the code runs on, such as a Cloud Run service, a Compute Engine VM or a GKE workload, read from the metadata server.

Your code just calls `storage.Client()`; it never mentions a key. The same code runs everywhere, and each place supplies its own identity.

**Avoid service account key files.** They are long-lived secrets that are easy to leak and hard to rotate: anyone who copies one can act as that service account until someone notices and deletes the key. Prefer your own login locally, attached service accounts on Google Cloud, and **workload identity federation** elsewhere (for example from GitHub Actions), which swaps a short-lived token from the other platform for Google credentials.

## The project

Most calls happen inside a **project**. The client takes it from the environment (for example the `GOOGLE_CLOUD_PROJECT` variable, or the project of the credentials), or you pass it explicitly: `storage.Client(project="my-project")`. Being explicit avoids surprises when you work with several projects.

## Cloud Storage from Python

Cloud Storage keeps **objects** (called **blobs** in the library) inside **buckets**. Bucket names are global, so real names must be unique.

```python
from google.cloud import storage
from google.api_core.exceptions import NotFound

client = storage.Client()
bucket = client.bucket("my-org-reports")

blob = bucket.blob("daily/report.json")
blob.upload_from_filename("report.json", content_type="application/json")

for b in client.list_blobs("my-org-reports", prefix="daily/"):
    print(b.name, b.size)

try:
    text = bucket.blob("daily/missing.json").download_as_text()
except NotFound:
    print("Report not found")
```

- `client.bucket(name)` and `bucket.blob(name)` only build local references; no request is sent until you call a method such as `upload_from_filename`.
- Other upload and download methods include `upload_from_string`, `download_as_bytes` and `download_to_filename`.
- `client.list_blobs(...)` returns an **iterator that handles pagination for you**: keep looping and it fetches the next page when needed. `prefix=` filters by name.

## Errors and retries

Errors are exceptions from `google.api_core.exceptions`, named after the HTTP status:

| Exception | Status | Typical cause |
|---|---|---|
| `NotFound` | 404 | The bucket or object doesn't exist |
| `Forbidden` | 403 | The identity lacks permission |
| `TooManyRequests` | 429 | Rate limited |
| `ServiceUnavailable` | 503 | A temporary problem |

The libraries **retry** temporary errors with backoff by default for safe operations, and most methods accept `timeout=` and `retry=` arguments to change that. Don't add a second retry loop of your own.

## Signed URLs

A **signed URL** gives someone time-limited access to one object without a Google account, for example `blob.generate_signed_url(expiration=timedelta(hours=1), version="v4")`. Signing needs credentials that can sign: on Google Cloud that usually means the attached service account with permission to sign, rather than a key file. Check the current Cloud Storage documentation for the setup that fits where your code runs.

## The same pattern everywhere

| Step | Cloud Storage | Pub/Sub (for comparison) |
|---|---|---|
| Client | `storage.Client()` | `pubsub_v1.PublisherClient()` |
| Resource | `client.bucket("name")` | a topic path |
| Method | `blob.upload_from_filename(...)` | `publisher.publish(topic, data)` |
| Iterator | `client.list_blobs(...)` | `list_topics(...)` |

Once you know one library, the next one feels familiar.

## Try it

1. Install the gcloud CLI, then run `gcloud auth application-default login` and `gcloud config set project <your-project>`.
2. In a project, run `uv add google-cloud-storage`.
3. Create a bucket with a unique name in the console or with `gcloud storage buckets create gs://<unique-name> --location=europe-west1`.
4. Run the example with your bucket name: upload a small file, list it and ask for a missing object.
5. Clean up: delete the bucket and its objects with `gcloud storage rm --recursive gs://<unique-name>`, and run `gcloud auth application-default revoke` if you no longer need the login.

Cloud Storage has charges beyond the free tier; a few small files for a few minutes cost little or nothing, but check the current pricing page.

## Common mistakes

- Downloading a service account key file "to make it work", then committing it by accident.
- Relying on the default project when you work with several, and writing to the wrong one.
- Treating `bucket.blob(...)` as proof that the object exists. It's only a reference.
- Catching every exception instead of `NotFound` and `Forbidden`, so a permissions problem looks like a missing file.
- Reading only the first page of results by hand instead of letting the iterator page.

## Key terms

- **Client library**: the official, idiomatic Python package for one Google Cloud service.
- **Application Default Credentials (ADC)**: the lookup order libraries use to find credentials.
- **Attached service account**: the identity of the resource your code runs on.
- **Workload identity federation**: exchanging another platform's token for Google credentials, with no key file.
- **Bucket** and **blob**: a Cloud Storage container and an object inside it.
- **Signed URL**: a time-limited link to one object.
