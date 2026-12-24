# One task on three clouds: portable cloud scripts and keyless access

Your team archives a daily report to object storage. One business unit uses AWS, another Microsoft Azure, and a new project runs on Google Cloud. You could write three scripts and fix every bug three times, or write one script with a small seam where the cloud plugs in. This lesson shows the second way, and how to give that script access to each cloud without storing a single key.

## The same job, three SDKs

Each cloud has its own Python library for object storage, and the core operations line up closely:

| Operation | AWS (`boto3`) | Azure (`azure-storage-blob`) | Google Cloud (`google-cloud-storage`) |
|---|---|---|---|
| Put an object | `s3.put_object(Bucket=b, Key=k, Body=data)` | `container.upload_blob(name, data, overwrite=True)` | `bucket.blob(name).upload_from_string(data)` |
| Read it back | `s3.get_object(Bucket=b, Key=k)["Body"].read()` | `container.download_blob(name).readall()` | `bucket.blob(name).download_as_bytes()` |
| List objects | paginator over `list_objects_v2` | `container.list_blob_names(name_starts_with=p)` | `bucket.list_blobs(prefix=p)` |

## Naming differences

| Idea | Amazon S3 | Azure Storage | Cloud Storage |
|---|---|---|---|
| Top-level container | Bucket | Storage account, then a **container** | Bucket |
| An object's name | **Key** | **Blob** name | Object name (a blob in the library) |
| Where it lives | **Region** | Region, called **location** in many tools | **Location** |

The words differ, but the model is the same: a named container holding named objects.

## An interface with three implementations

Like a universal travel adaptor (one plug in your hand, a different socket in each country), you write your logic against one small **interface** and give each cloud an **implementation** of it. In Python, a `typing.Protocol` describes the methods an object must have, without forcing inheritance:

```python
from typing import Protocol

class Storage(Protocol):
    def put(self, name: str, data: bytes) -> None: ...
    def get(self, name: str) -> bytes: ...
    def list(self, prefix: str = "") -> list[str]: ...
```

Each implementation takes an already-built client in its constructor:

```python
class S3Storage:
    def __init__(self, client, bucket: str) -> None:
        self.client, self.bucket = client, bucket

    def put(self, name: str, data: bytes) -> None:
        self.client.put_object(Bucket=self.bucket, Key=name, Body=data)

    def get(self, name: str) -> bytes:
        return self.client.get_object(Bucket=self.bucket, Key=name)["Body"].read()

    def list(self, prefix: str = "") -> list[str]:
        pages = self.client.get_paginator("list_objects_v2").paginate(Bucket=self.bucket, Prefix=prefix)
        return [o["Key"] for p in pages for o in p.get("Contents", [])]


class AzureBlobStorage:
    def __init__(self, container) -> None:  # an azure.storage.blob.ContainerClient
        self.container = container

    def put(self, name: str, data: bytes) -> None:
        self.container.upload_blob(name, data, overwrite=True)

    def get(self, name: str) -> bytes:
        return self.container.download_blob(name).readall()

    def list(self, prefix: str = "") -> list[str]:
        return list(self.container.list_blob_names(name_starts_with=prefix))
```

A `GcsStorage` class follows the same shape with a `google.cloud.storage` bucket. Your business logic only knows `Storage`:

```python
def archive(store: Storage, report: bytes) -> list[str]:
    store.put("reports/daily.json", report)
    return store.list("reports/")
```

A small **factory** function reads the provider from config (`provider: aws`, `azure` or `gcp`) and builds the matching client and class. Only the factory imports cloud SDKs, so the rest of the code stays cloud-neutral.

Keep the interface small: the operations your job really needs. Features that exist on only one cloud belong in that cloud's class, not in the interface.

## Keyless access everywhere

Each cloud lets code use an identity without stored keys:

| Where the code runs | AWS | Azure | Google Cloud |
|---|---|---|---|
| Your laptop | SSO profile | Azure CLI login (`DefaultAzureCredential`) | `gcloud auth application-default login` |
| On the cloud | IAM role of the compute | Managed identity | Attached service account |
| In CI | OIDC to an IAM role | OIDC to a federated credential | Workload identity federation |

From CI such as **GitHub Actions**, the job asks GitHub for a short-lived **OIDC token** (OpenID Connect, a standard identity token) that says which repository and branch is running. Each cloud is configured to trust tokens from that repository and exchanges it for short-lived cloud credentials. There is no secret key in the repository or in CI settings to leak or rotate.

## Safety for scripts that touch clouds

- A **`--dry-run`** flag that prints what would happen without changing anything.
- **Tags** or labels and clear naming, so everything the script creates can be found.
- **Cost awareness**: storage, requests and data transfer cost money; check the current pricing pages.
- **Clean up** what the script creates, especially in test runs.
- Least privilege: give each identity only the permissions the job needs.

## Testing without accounts

- **AWS**: moto fakes the APIs in memory (`mock_aws`) or as a local server.
- **Azure Storage**: **Azurite** is Microsoft's local emulator for Blob, Queue and Table storage.
- **Anything else**: because each class takes its client in the constructor, tests can pass a fake or a `unittest.mock.Mock` and check the calls.
- Run a real-account **smoke test** only when you need proof that permissions and networking work.

## When Python is not the right tool

Creating and changing long-lived infrastructure (buckets, networks, identities) is a job for **infrastructure as code** tools such as Terraform, which track state and show a plan before changing anything. A one-off command is often simplest in the cloud's own CLI. Python shines for jobs with logic: moving data, reports, checks, clean-ups and glue between systems.

## Try it

1. Copy the `Storage` protocol, `S3Storage` and `archive` into a script with `boto3` and `moto` installed.
2. Inside `with mock_aws():`, create a bucket, build `S3Storage(boto3.client("s3", region_name="us-east-1"), "demo")` and call `archive`.
3. Pass a `unittest.mock.MagicMock()` to `AzureBlobStorage`, call `archive`, and check `upload_blob` was called with `assert_called_once_with`.
4. Clean up: nothing to clean up; moto and mocks keep everything in memory.

## Common mistakes

- Scattering `if provider == "aws"` checks through the whole program instead of one factory.
- An interface so large it copies every feature of one cloud.
- Long-lived access keys stored in CI secrets when OIDC federation is available.
- Running the first test against a real account and forgetting to clean up.
- Writing a Python script to create infrastructure that an infrastructure-as-code tool should manage.

## Key terms

- **Protocol**: a typing construct that describes required methods without inheritance.
- **Implementation**: a class that provides the interface for one cloud.
- **Factory**: a function that picks and builds the right implementation from config.
- **OIDC token**: a short-lived, signed identity token, used here to prove which CI job is running.
- **Workload identity federation**: trading an external token for short-lived cloud credentials.
- **Azurite**: the local emulator for Azure Storage.
