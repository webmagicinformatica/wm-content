# Lab: One storage interface for three clouds, tested without accounts

**Goal:** define one `Storage` interface with `put`, `get` and `list`, and implement it three times: for Amazon S3 with boto3, Azure Blob Storage with azure-storage-blob, and Google Cloud Storage with google-cloud-storage. A factory picks the implementation from config, the `opsctl upload` command uses it, and pytest tests all three without any cloud account: S3 against moto's in-memory fake, Azure and Google Cloud with stand-in clients that record every call.

**Where and cost:** your `py-lab` repository in a GitHub Codespace, with uv and Python 3.15 from the first lab. About 35 minutes. Free: no step talks to a real cloud.

## Before you start

- You finished the S3 lab: `src/opsctl/s3.py` exists, and boto3 and `moto[server]` are in the project.
- Open your Codespace and a terminal, and check that `pwd` prints `/workspaces/py-lab`.

## Add the Azure and Google Cloud SDKs

1. Add the two SDKs, plus azure-identity for keyless sign-in:

   ```bash
   uv add azure-storage-blob azure-identity google-cloud-storage
   ```

## Write the interface and the three implementations

2. In the editor, create `src/opsctl/storage.py`:

   ```python
   """One storage interface, three clouds. Each class takes its SDK client, so tests can pass a fake."""
   from typing import Protocol


   class Storage(Protocol):
       def put(self, name: str, data: bytes) -> None: ...
       def get(self, name: str) -> bytes: ...
       def list(self, prefix: str = "") -> list[str]: ...


   class S3Storage:
       def __init__(self, client, bucket: str) -> None:
           self.client = client
           self.bucket = bucket

       def put(self, name: str, data: bytes) -> None:
           self.client.put_object(Bucket=self.bucket, Key=name, Body=data)

       def get(self, name: str) -> bytes:
           return self.client.get_object(Bucket=self.bucket, Key=name)["Body"].read()

       def list(self, prefix: str = "") -> list[str]:
           paginator = self.client.get_paginator("list_objects_v2")
           return [obj["Key"] for page in paginator.paginate(Bucket=self.bucket, Prefix=prefix)
                   for obj in page.get("Contents", [])]


   class AzureBlobStorage:
       def __init__(self, container_client) -> None:
           self.container = container_client

       def put(self, name: str, data: bytes) -> None:
           self.container.upload_blob(name, data, overwrite=True)

       def get(self, name: str) -> bytes:
           return self.container.download_blob(name).readall()

       def list(self, prefix: str = "") -> list[str]:
           return list(self.container.list_blob_names(name_starts_with=prefix or None))


   class GcsStorage:
       def __init__(self, client, bucket: str) -> None:
           self.client = client
           self.bucket = client.bucket(bucket)

       def put(self, name: str, data: bytes) -> None:
           self.bucket.blob(name).upload_from_string(data)

       def get(self, name: str) -> bytes:
           return self.bucket.blob(name).download_as_bytes()

       def list(self, prefix: str = "") -> list[str]:
           return [blob.name for blob in self.client.list_blobs(self.bucket, prefix=prefix or None)]


   def make_storage(provider: str, bucket: str, azure_account_url: str | None = None) -> Storage:
       """Build the real client for a provider. Credentials come from each SDK's default chain."""
       match provider:
           case "aws":
               from opsctl.s3 import ensure_bucket, s3_client

               client = s3_client()
               ensure_bucket(client, bucket)
               return S3Storage(client, bucket)
           case "azure":
               from azure.identity import DefaultAzureCredential
               from azure.storage.blob import BlobServiceClient

               if not azure_account_url:
                   raise ValueError("azure needs an account URL, such as https://ACCOUNT.blob.core.windows.net")
               service = BlobServiceClient(azure_account_url, credential=DefaultAzureCredential())
               return AzureBlobStorage(service.get_container_client(bucket))
           case "gcp":
               from google.cloud import storage

               return GcsStorage(storage.Client(), bucket)
           case _:
               raise ValueError(f"unknown provider {provider!r}: use aws, azure or gcp")
   ```

   How it is designed:

   - **A Protocol, not a base class.** `Storage` only describes the three methods. Any class with matching methods counts as a `Storage`, and a type checker such as mypy can confirm it, without the classes inheriting from anything.
   - **Clients come in through the constructor.** No class creates its own SDK client. That is **dependency injection**: production code passes a real client, and tests pass a fake one.
   - **Same names, different words.** S3 and Google Cloud say *bucket* and *object*; Azure says *container* and *blob*. The interface hides that: callers only say `put`, `get` and `list`.
   - **Credentials stay outside.** `make_storage` builds real clients from each SDK's default chain: boto3's credential chain, `DefaultAzureCredential` (which tries sources such as environment variables, a managed identity and your Azure CLI sign-in) and Google's Application Default Credentials. No keys appear in the code. The SDK imports sit inside each `case`, so only the chosen cloud's SDK is loaded.

## Test all three without accounts

3. Create the folder `tests` in the repository root, and in it the file `tests/test_storage.py`:

   ```python
   from unittest.mock import MagicMock, create_autospec

   import boto3
   import pytest
   from azure.storage.blob import ContainerClient
   from google.cloud import storage
   from moto import mock_aws

   from opsctl.storage import AzureBlobStorage, GcsStorage, S3Storage, make_storage


   @pytest.fixture
   def s3(monkeypatch):
       monkeypatch.setenv("AWS_ACCESS_KEY_ID", "testing")
       monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "testing")
       monkeypatch.setenv("AWS_DEFAULT_REGION", "us-east-1")
       monkeypatch.delenv("S3_ENDPOINT_URL", raising=False)
       with mock_aws():
           client = boto3.client("s3")
           client.create_bucket(Bucket="test-bucket")
           yield client


   def test_s3_round_trip(s3):
       store = S3Storage(s3, "test-bucket")
       store.put("reports/a.json", b"{}")
       store.put("reports/b.json", b"[]")
       store.put("other.txt", b"x")
       assert store.get("reports/a.json") == b"{}"
       assert store.list("reports/") == ["reports/a.json", "reports/b.json"]


   def test_azure_calls_the_container_client():
       container = create_autospec(ContainerClient, instance=True)
       container.download_blob.return_value.readall.return_value = b"hello"
       container.list_blob_names.return_value = iter(["reports/a.json"])
       store = AzureBlobStorage(container)

       store.put("reports/a.json", b"hello")
       assert store.get("reports/a.json") == b"hello"
       assert store.list("reports/") == ["reports/a.json"]

       container.upload_blob.assert_called_once_with("reports/a.json", b"hello", overwrite=True)
       container.list_blob_names.assert_called_once_with(name_starts_with="reports/")


   def test_gcs_calls_the_bucket_and_blob():
       client = create_autospec(storage.Client, instance=True)
       bucket = client.bucket.return_value
       bucket.blob.return_value.download_as_bytes.return_value = b"hello"
       listed = MagicMock()
       listed.name = "reports/a.json"
       client.list_blobs.return_value = [listed]
       store = GcsStorage(client, "test-bucket")

       store.put("reports/a.json", b"hello")
       assert store.get("reports/a.json") == b"hello"
       assert store.list("reports/") == ["reports/a.json"]

       client.bucket.assert_called_once_with("test-bucket")
       bucket.blob.return_value.upload_from_string.assert_called_once_with(b"hello")
       client.list_blobs.assert_called_once_with(bucket, prefix="reports/")


   def test_make_storage_rejects_unknown_provider():
       with pytest.raises(ValueError, match="unknown provider"):
           make_storage("oracle", "bucket")


   def test_make_storage_builds_s3(s3):
       assert isinstance(make_storage("aws", "test-bucket"), S3Storage)
   ```

   What each test does:

   - **S3 with moto.** `mock_aws()` replaces AWS with an in-memory fake inside the `with` block, so the real boto3 client works end to end, including the paginator. The fixture sets dummy credentials with `monkeypatch`, which restores the environment after each test, and removes `S3_ENDPOINT_URL` so the in-memory fake is used instead of a server.
   - **Azure and Google Cloud with stand-ins.** `create_autospec(ContainerClient, instance=True)` builds a fake with exactly the methods and signatures of the real class. You tell it what to return, run your code, then assert which calls were made. Because it is autospecced, a misspelled method name fails at once, just as it would against the real class, and `assert_called_once_with` catches a wrong argument.

4. Run the tests:

   ```bash
   uv run pytest -q
   ```

   You see five dots and `5 passed`. Nothing connected to the internet.

5. Prove the autospec is worth having. In `storage.py`, change `self.container.upload_blob(` in `AzureBlobStorage.put` to `self.container.upload_blobs(` and run `uv run pytest -q` again. `test_azure_calls_the_container_client` fails with `AttributeError: Mock object has no attribute 'upload_blobs'. Did you mean '.upload_blob'...`, because the real `ContainerClient` has no such method either. Change it back and check that all five tests pass.

## Choose the provider from config

6. Add a `storage` section to the end of `config.yaml`:

   ```yaml
   storage:
     provider: aws
     bucket: py-lab-reports
   ```

7. In `src/opsctl/cli.py`, replace the whole `upload` command from the S3 lab with this version:

   ```python
   class Provider(StrEnum):
       aws = "aws"
       azure = "azure"
       gcp = "gcp"


   @app.command()
   def upload(
       file: Annotated[Path, typer.Argument(help="The file to upload.", exists=True, dir_okay=False)],
       provider: Annotated[Provider | None, typer.Option(help="Cloud provider; defaults to storage.provider in config.yaml.")] = None,
       bucket: Annotated[str | None, typer.Option(help="Bucket or container; defaults to storage.bucket in config.yaml.")] = None,
       config: Annotated[Path, typer.Option(help="The YAML config file.")] = Path("config.yaml"),
   ) -> None:
       """Upload a file to Amazon S3, Azure Blob Storage or Google Cloud Storage."""
       import yaml

       from opsctl.storage import make_storage

       settings = {}
       if config.exists():
           settings = (yaml.safe_load(config.read_text(encoding="utf-8")) or {}).get("storage", {})
       chosen = str(provider or settings.get("provider", "aws"))
       target = bucket or settings.get("bucket")
       if not target:
           typer.echo("no bucket: pass --bucket or set storage.bucket in config.yaml", err=True)
           raise typer.Exit(code=2)
       store = make_storage(chosen, target, settings.get("azure_account_url"))
       store.put(file.name, file.read_bytes())
       typer.echo(f"uploaded {file.name} to {target} on {chosen}")
   ```

   The command-line options win over the config file, the config file wins over the built-in default of `aws`, and the `Provider` enum means Typer rejects anything other than `aws`, `azure` or `gcp`.

## Upload through the interface

8. Start moto in a second terminal, as in the S3 lab:

   ```bash
   uv run moto_server -p 5000
   ```

9. In the first terminal, set the dummy credentials and the endpoint again, then upload:

   ```bash
   export AWS_ACCESS_KEY_ID=testing AWS_SECRET_ACCESS_KEY=testing AWS_DEFAULT_REGION=us-east-1
   export S3_ENDPOINT_URL=http://127.0.0.1:5000
   uv run opsctl upload out/report.json
   uv run opsctl upload out/report.csv --provider aws --bucket other-bucket
   uv run opsctl upload out/report.csv --provider oracle
   ```

   The first prints `uploaded report.json to py-lab-reports on aws`, using the provider and bucket from `config.yaml`. The second uses the options instead. The third is a usage error: `'oracle' is not one of 'aws', 'azure', 'gcp'`.

10. Don't run `--provider azure` or `--provider gcp`: with no cloud account signed in, the SDKs would fail to find credentials. With real accounts, the same command would work after `az login` or `gcloud auth application-default login`, once you add `azure_account_url` to the `storage` section for Azure.

## Commit and push

11. Save your work:

    ```bash
    git add config.yaml pyproject.toml uv.lock src/opsctl tests
    git commit -m "Add one storage interface for three clouds, with tests"
    git push
    ```

## Check your work

- `uv run pytest` passes five tests covering all three implementations, with no cloud account and no network.
- `opsctl upload out/report.json` uploads to moto with the provider and bucket from `config.yaml`, and `--provider aws` works too.
- Breaking a method call in `AzureBlobStorage` makes its test fail.

## Clean up

In the second terminal, press **Ctrl+C** to stop the moto server; its buckets disappear with it. Nothing was created in any real cloud. Commit your work and stop the Codespace when you take a break (**Code > Codespaces**, the **...** menu, **Stop codespace**).
