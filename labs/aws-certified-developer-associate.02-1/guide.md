# Lab: Write resilient SDK code with paginators, waiters and retries

**Goal:** write small boto3 programs that use a retry configuration, a waiter, a paginator and proper error handling, and round-trip JSON that carries a timestamp and binary data.

**Where and cost:** your own AWS account, in AWS CloudShell (us-east-1). About 20 minutes. The lab makes about 1,250 S3 requests and stores 1,200 tiny objects for a few minutes: a few cents at most, often covered by the S3 free tier. Check the current Amazon S3 pricing page if you are unsure.

**Before you start:**

- Open AWS CloudShell in **US East (N. Virginia) us-east-1** as your admin identity (not root).
- Make a working folder and choose a bucket name. Replace `xy` with your initials in lowercase; the digits come from the clock, so the name is unique:

```bash
mkdir -p ~/dva-sdk && cd ~/dva-sdk
export BUCKET="dva-lab-xy-$(date +%s)"
echo $BUCKET
```

If CloudShell restarts, `cd ~/dva-sdk` and set `BUCKET` again to the same name (the echo above shows it).

## 1. Build a client with a retry configuration

Every script in this lab imports one shared module, so the client is configured in one place:

```bash
cat > dva_s3.py <<'EOF'
import os

import boto3
from botocore.config import Config

BUCKET = os.environ["BUCKET"]

config = Config(
    region_name="us-east-1",
    retries={"mode": "standard", "max_attempts": 5},
    max_pool_connections=20,
)
s3 = boto3.client("s3", config=config)
EOF
```

`mode: standard` retries throttling and transient errors with exponential backoff and jitter. `max_attempts: 5` counts the first call too, so up to four retries. `max_pool_connections` lets the upload step use 20 threads without warnings.

## 2. Create the bucket and wait for it

```bash
cat > create_bucket.py <<'EOF'
from dva_s3 import BUCKET, s3

s3.create_bucket(Bucket=BUCKET)  # us-east-1 needs no CreateBucketConfiguration
s3.get_waiter("bucket_exists").wait(Bucket=BUCKET)
print("Bucket ready:", BUCKET)
EOF
python3 create_bucket.py
```

Expected: `Bucket ready: dva-lab-xy-...`. A waiter polls a describe-style call (here `HeadBucket`) until the resource reaches the state you want, so your next call doesn't race the creation.

## 3. Upload 1,200 objects and list without a paginator

```bash
cat > upload.py <<'EOF'
from concurrent.futures import ThreadPoolExecutor

from dva_s3 import BUCKET, s3


def put(i):
    s3.put_object(Bucket=BUCKET, Key=f"items/{i:05d}.txt", Body=str(i).encode())


with ThreadPoolExecutor(max_workers=20) as pool:
    list(pool.map(put, range(1200)))
print("Uploaded 1200 objects")
EOF
python3 upload.py
```

This takes under a minute. Boto3 clients are safe to share between threads.

Now list them with a single call:

```bash
cat > list_once.py <<'EOF'
from dva_s3 import BUCKET, s3

resp = s3.list_objects_v2(Bucket=BUCKET, Prefix="items/")
print("Keys in one call:", len(resp.get("Contents", [])))
print("IsTruncated:", resp["IsTruncated"])
EOF
python3 list_once.py
```

Expected: `Keys in one call: 1000` and `IsTruncated: True`. One `ListObjectsV2` page holds at most 1,000 keys. Code that ignores `IsTruncated` silently misses data.

## 4. List with a paginator

```bash
cat > list_all.py <<'EOF'
from dva_s3 import BUCKET, s3

paginator = s3.get_paginator("list_objects_v2")
total = 0
pages = 0
for page in paginator.paginate(Bucket=BUCKET, Prefix="items/"):
    pages += 1
    total += len(page.get("Contents", []))
print(f"Keys with paginator: {total} in {pages} pages")
EOF
python3 list_all.py
```

Expected: `Keys with paginator: 1200 in 2 pages`. The paginator passes the continuation token for you.

## 5. Handle a service error

```bash
cat > missing.py <<'EOF'
from botocore.exceptions import ClientError

from dva_s3 import BUCKET, s3

try:
    s3.head_object(Bucket=BUCKET, Key="does-not-exist.txt")
except ClientError as err:
    print("Error code:", err.response["Error"]["Code"])
    print("HTTP status:", err.response["ResponseMetadata"]["HTTPStatusCode"])
EOF
python3 missing.py
```

Expected: `Error code: 404` and `HTTP status: 404`. `HeadObject` has no response body, so S3 can't send a named code such as `NoSuchKey`; you get the status code as the error code. A 404 is not retried, because retrying won't change the answer. Throttling (`SlowDown`, HTTP 503) and 500 errors are retried by the standard mode.

## 6. Round-trip JSON with a timestamp and binary data

```bash
cat > json_roundtrip.py <<'EOF'
import base64
import json
import os
from datetime import datetime, timezone

from dva_s3 import BUCKET, s3

raw = os.urandom(16)
doc = {
    "orderId": "o-1001",
    "createdAt": datetime.now(timezone.utc).isoformat(),
    "signature": base64.b64encode(raw).decode("ascii"),
}
s3.put_object(Bucket=BUCKET, Key="doc.json", Body=json.dumps(doc).encode("utf-8"),
              ContentType="application/json")

body = s3.get_object(Bucket=BUCKET, Key="doc.json")["Body"].read()
back = json.loads(body)
print(json.dumps(back, indent=2))
print("Same document:", back == doc)
print("Same bytes:", base64.b64decode(back["signature"]) == raw)
print("Parsed time:", datetime.fromisoformat(back["createdAt"]))
EOF
python3 json_roundtrip.py
```

Expected: the document printed with a `createdAt` such as `2026-12-23T10:15:30.123456+00:00`, then `Same document: True` and `Same bytes: True`. JSON has no date or binary type, so you agree on a text form: ISO 8601 in UTC for times, base64 for bytes.

## Check your work

- `list_once.py` printed 1000 and `list_all.py` printed 1200.
- `missing.py` printed error code 404 and HTTP status 404.
- `json_roundtrip.py` printed `True` twice.

## Clean up

Empty and delete the bucket, then remove the folder:

```bash
aws s3 rb "s3://$BUCKET" --force
cd ~ && rm -rf ~/dva-sdk
```

`rb --force` deletes every object and then the bucket; the last line reads `remove_bucket: dva-lab-xy-...`. Confirm with `aws s3 ls | grep dva-lab-`, which should print nothing. The next lab doesn't need anything from this one.
