# Lab: Amazon S3 with boto3 against a local fake AWS

**Goal:** use boto3, the AWS SDK for Python, to work with Amazon S3: create a bucket, upload the log report from an earlier lab with a content type and metadata, read it back, upload and count 1,200 objects with a paginator, handle a missing key, share an object with a presigned URL, and add an `opsctl upload` command. Everything runs against **moto**, a local fake of the AWS APIs, so you need no AWS account and nothing can cost money.

**Where and cost:** your `py-lab` repository in a GitHub Codespace, with uv and Python 3.15 from the first lab. About 35 minutes. Free: moto runs inside your Codespace, and the credentials are dummy values that real AWS would reject.

## Before you start

- You finished the earlier labs. `out/report.json` from the log analyser lab must exist; if it doesn't, run `uv run python -m opsctl.logs` to create it.
- Open your Codespace and a terminal, and check that `pwd` prints `/workspaces/py-lab`.

## Add boto3 and moto

1. Add boto3 as a normal dependency and moto, with its server, as a development tool:

   ```bash
   uv add boto3
   uv add --dev "moto[server]"
   ```

   The quotes stop the shell from treating the square brackets as a file pattern.

## Start the fake AWS

2. Open a second terminal (**Terminal > New Terminal**) and start the moto server on port 5000:

   ```bash
   uv run moto_server -p 5000
   ```

   It prints a warning that this is a development server, then `Running on http://127.0.0.1:5000`, and keeps running. If the Codespace shows a pop-up offering to open the port in a browser, close it. Switch back to the first terminal.

3. In the first terminal, point the AWS SDK at moto with dummy credentials:

   ```bash
   export AWS_ACCESS_KEY_ID=testing
   export AWS_SECRET_ACCESS_KEY=testing
   export AWS_DEFAULT_REGION=us-east-1
   export S3_ENDPOINT_URL=http://127.0.0.1:5000
   ```

   boto3 reads the three `AWS_` variables through its normal credential chain. `S3_ENDPOINT_URL` is your own setting, which the code below passes to boto3 as `endpoint_url`. These values are not secrets: they only work with moto. If you open a new terminal later, run these four lines again.

## Write the S3 helpers

4. In the editor, create `src/opsctl/s3.py`:

   ```python
   """Amazon S3 helpers. The endpoint comes from S3_ENDPOINT_URL, so the same code runs against moto or real AWS."""
   import os
   from pathlib import Path

   import boto3
   from botocore.config import Config
   from botocore.exceptions import ClientError

   CONFIG = Config(
       retries={"max_attempts": 5, "mode": "standard"},
       connect_timeout=5,
       read_timeout=30,
   )


   def s3_client():
       # endpoint_url=None means the real AWS endpoint for the region.
       return boto3.client("s3", endpoint_url=os.environ.get("S3_ENDPOINT_URL"), config=CONFIG)


   def ensure_bucket(s3, bucket: str) -> None:
       try:
           s3.head_bucket(Bucket=bucket)
       except ClientError as err:
           if err.response["Error"]["Code"] not in ("404", "NoSuchBucket"):
               raise
           s3.create_bucket(Bucket=bucket)


   def upload_file(s3, path: Path, bucket: str, key: str | None = None) -> str:
       key = key or path.name
       content_type = "application/json" if path.suffix == ".json" else "application/octet-stream"
       s3.upload_file(
           str(path), bucket, key,
           ExtraArgs={"ContentType": content_type, "Metadata": {"source": "opsctl"}},
       )
       return key


   def read_text(s3, bucket: str, key: str) -> str | None:
       """The object's text, or None if the key doesn't exist."""
       try:
           response = s3.get_object(Bucket=bucket, Key=key)
       except ClientError as err:
           if err.response["Error"]["Code"] == "NoSuchKey":
               return None
           raise
       return response["Body"].read().decode("utf-8")


   def count_objects(s3, bucket: str, prefix: str = "") -> int:
       paginator = s3.get_paginator("list_objects_v2")
       total = 0
       for page in paginator.paginate(Bucket=bucket, Prefix=prefix):
           total += page.get("KeyCount", 0)
       return total
   ```

   What to notice:

   - **One switch for the endpoint.** With `S3_ENDPOINT_URL` set, requests go to moto. Without it, `endpoint_url` is `None` and boto3 talks to real Amazon S3, using whatever credentials it finds: environment variables, a profile, or an IAM role.
   - **Retries and timeouts.** The botocore `Config` turns on the standard retry mode with up to 5 attempts, and sets connect and read timeouts, so a slow network can't hang the script.
   - **Error codes.** boto3 raises one exception type, `ClientError`, for every service error. The real reason is in `err.response["Error"]["Code"]`, such as `NoSuchKey` or `404`. Check for the codes you expect and re-raise anything else.
   - **Paginators.** `list_objects_v2` returns at most 1,000 keys per call. The paginator makes the follow-up calls for you, and `KeyCount` says how many keys each page held.

## Try it

5. Create `s3_demo.py` in the repository root:

   ```python
   """Try the S3 helpers against the local moto server."""
   from pathlib import Path

   import httpx

   from opsctl.s3 import count_objects, ensure_bucket, read_text, s3_client, upload_file

   BUCKET = "py-lab-reports"
   s3 = s3_client()
   ensure_bucket(s3, BUCKET)

   # 1. Upload the report and read it back
   key = upload_file(s3, Path("out/report.json"), BUCKET, "reports/report.json")
   head = s3.head_object(Bucket=BUCKET, Key=key)
   print("uploaded", key, head["ContentType"], head["Metadata"])
   print("read back:", read_text(s3, BUCKET, key)[:40].replace("\n", " "), "...")

   # 2. Upload 1,200 small objects, then count them with a paginator
   for i in range(1200):
       s3.put_object(Bucket=BUCKET, Key=f"many/item-{i:04d}.txt", Body=f"item {i}".encode())
   print("objects under many/:", count_objects(s3, BUCKET, "many/"))

   # 3. A key that doesn't exist
   if read_text(s3, BUCKET, "reports/missing.json") is None:
       print("reports/missing.json: NoSuchKey, the object does not exist")

   # 4. A presigned URL, downloaded with httpx
   url = s3.generate_presigned_url("get_object", Params={"Bucket": BUCKET, "Key": key}, ExpiresIn=300)
   downloaded = httpx.get(url, timeout=10).content
   print("presigned download matches:", downloaded == Path("out/report.json").read_bytes())
   ```

6. Run it:

   ```bash
   uv run s3_demo.py
   ```

   It takes a few seconds and prints:

   ```text
   uploaded reports/report.json application/json {'source': 'opsctl'}
   read back: {   "levels": {     "INFO": 4,     "WARN ...
   objects under many/: 1200
   reports/missing.json: NoSuchKey, the object does not exist
   presigned download matches: True
   ```

   - The report was stored with its content type and your metadata, which `head_object` returns without downloading the body.
   - The paginator counted all 1,200 objects, which took two `list_objects_v2` calls.
   - The missing key was recognised by its `NoSuchKey` code instead of crashing.
   - The presigned URL let a plain HTTP client, with no AWS credentials, download the object for 300 seconds, and the bytes match the original file.

## Add the upload command

7. Add this command to the end of `src/opsctl/cli.py`:

   ```python
   @app.command()
   def upload(
       file: Annotated[Path, typer.Argument(help="The file to upload.", exists=True, dir_okay=False)],
       bucket: Annotated[str, typer.Option(help="The S3 bucket.")],
       key: Annotated[str | None, typer.Option(help="The object key; defaults to the file name.")] = None,
   ) -> None:
       """Upload a file to Amazon S3 (or to the endpoint in S3_ENDPOINT_URL)."""
       from opsctl.s3 import ensure_bucket, s3_client, upload_file

       s3 = s3_client()
       ensure_bucket(s3, bucket)
       typer.echo(f"uploaded s3://{bucket}/{upload_file(s3, file, bucket, key)}")
   ```

   `exists=True` makes Typer reject a missing file with a usage error before any AWS call happens.

8. Use it:

   ```bash
   uv run opsctl upload out/report.csv --bucket py-lab-reports
   uv run opsctl upload no-such-file.csv --bucket py-lab-reports
   ```

   The first prints `uploaded s3://py-lab-reports/report.csv`. The second prints `Invalid value for 'file': file 'no-such-file.csv' does not exist.`

9. Think about real AWS: the command would run unchanged. You would unset `S3_ENDPOINT_URL` and the dummy keys, and let boto3 find real credentials from `aws configure sso` or `AWS_PROFILE` on a laptop, or from an IAM role on an EC2 instance, a Lambda function or a CI job using OIDC. Two differences to remember: bucket names are global across all AWS accounts, and outside `us-east-1` `create_bucket` also needs `CreateBucketConfiguration={"LocationConstraint": region}`. Don't run it against real AWS in this lab.

## Commit and push

10. Delete the demo script and commit the rest:

    ```bash
    rm s3_demo.py
    git add pyproject.toml uv.lock src/opsctl
    git commit -m "Add S3 helpers and the upload command"
    git push
    ```

## Check your work

- The demo counted all 1,200 objects with the paginator.
- The missing key printed a clear `NoSuchKey` message.
- The presigned URL download matched the original file.
- `opsctl upload` stored a file in the moto bucket, and no real AWS account was used at any point.

## Clean up

In the second terminal, press **Ctrl+C** to stop the moto server. moto keeps everything in memory, so the bucket and its 1,201 objects disappear when it stops. You deleted `s3_demo.py` in step 10. Commit your work and stop the Codespace when you take a break (**Code > Codespaces**, the **...** menu, **Stop codespace**).
