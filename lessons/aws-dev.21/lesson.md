# Amazon S3 for developers: SDK uploads, multipart, event notifications and lifecycle

A user uploads a 3 GB video from a hotel Wi-Fi connection. At 95 percent the connection drops, and the upload starts again from zero. Then, when it finally lands, nothing happens until someone runs a script by hand. Amazon S3 can do much better: upload in parallel parts that resume, start processing the moment an object arrives, and move old data to cheaper storage on its own.

## Buckets, keys and consistency

A **bucket** holds **objects**; each object has a **key** such as `uploads/2026/12/clip.mp4`. There are no real folders: `uploads/2026/` is a **prefix**, and the console just draws it as a folder. Each object has system metadata (size, content type), optional user metadata (`x-amz-meta-*`) and up to 10 **tags**.

Amazon S3 gives **strong read-after-write consistency** for all requests: after a successful `PUT` or `DELETE`, the next `GET` or `LIST` sees the change. You don't need to wait or retry for new objects to appear.

## The calls you use from code

| SDK call | What it does |
|---|---|
| `PutObject` | uploads an object in one request (up to 5 GB) |
| `GetObject` | downloads it; a `Range` header fetches only some bytes |
| `HeadObject` | returns metadata only, for example to check an object exists |
| `ListObjectsV2` | lists keys under a prefix, up to 1,000 per page with a continuation token |
| `DeleteObject` | deletes (or, with versioning, adds a delete marker) |

```python
import boto3
s3 = boto3.client("s3")
s3.upload_file("clip.mp4", "my-media-bucket", "uploads/clip.mp4")   # transfer manager
meta = s3.head_object(Bucket="my-media-bucket", Key="uploads/clip.mp4")
part = s3.get_object(Bucket="my-media-bucket", Key="uploads/clip.mp4", Range="bytes=0-1048575")
```

## Multipart upload

**Multipart upload** splits an object into parts that upload in parallel and can be retried one at a time:

1. `CreateMultipartUpload` returns an upload ID.
2. `UploadPart` sends each part (up to 10,000 parts).
3. `CompleteMultipartUpload` joins them into one object.

AWS recommends it for objects over **100 MB**, and it is **required above 5 GB**. The largest object Amazon S3 accepts is now 50 TB; check the current documentation for part sizes. You rarely call these APIs by hand: the SDK **transfer manager** (`upload_file` in boto3, `TransferManager` in Java, `Upload` in JavaScript) switches to multipart above a size threshold.

Parts of an upload that is never completed or aborted stay in the bucket, and you pay for them. Add a **lifecycle rule** that aborts incomplete multipart uploads after a few days.

## Faster transfers

- **S3 Transfer Acceleration** routes uploads and downloads through Amazon CloudFront edge locations to the bucket. Turn it on per bucket and use the `bucket.s3-accelerate.amazonaws.com` endpoint. It helps users far from the bucket's Region and has an extra charge.
- **Byte-range fetches** download several ranges of one object in parallel, or only the part you need.

## Event notifications

**S3 Event Notifications** react to events such as `s3:ObjectCreated:*` and `s3:ObjectRemoved:*`, filtered by key prefix and suffix, and send them to:

- an **AWS Lambda** function;
- an **Amazon SQS** standard queue;
- an **Amazon SNS** topic;
- **Amazon EventBridge**, when you turn it on for the bucket. EventBridge receives all events and adds richer filtering, many targets, and archive and replay.

Delivery is usually within seconds and **at least once**, so make the handler idempotent. Watch for **recursive triggers**: a function that writes its output back to the same bucket and prefix triggers itself again. Write results to another bucket, or to a prefix the notification does not watch.

## Storage classes and lifecycle

Storage classes trade storage cost against retrieval cost and speed: **S3 Standard**, **S3 Standard-IA** (infrequent access), **S3 Glacier Instant Retrieval** (millisecond access for rarely used data), **S3 Glacier Flexible Retrieval** (minutes to hours) and **S3 Glacier Deep Archive** (hours, lowest cost). The colder classes have a minimum storage duration and retrieval charges. **S3 Intelligent-Tiering** moves objects between tiers by access pattern when you can't predict it.

A **lifecycle configuration** applies rules by prefix or tag: **transition** objects to a colder class after N days, **expire** (delete) them later, expire noncurrent versions, and abort incomplete multipart uploads.

## Versioning and Object Lock

**Versioning** keeps every version of an object. A delete adds a **delete marker** instead of removing data, so you can recover from mistakes. Once enabled, versioning can only be suspended, not turned off. **Object Lock** (which needs versioning) blocks deletion for a retention period: **governance mode** can be overridden with a special permission, **compliance mode** can't be overridden by anyone. A **legal hold** blocks deletion until it is removed.

S3 Select is closed to new customers; to query data in place, use **Amazon Athena**.

## Worked example

The video app uploads with the transfer manager, so a dropped connection only retries one part. The object lands under `uploads/`; an event notification on that prefix with suffix `.mp4` invokes a Lambda function, which writes a thumbnail to `thumbnails/`, a prefix the notification doesn't watch. A lifecycle rule moves `uploads/` to S3 Standard-IA after 30 days, to S3 Glacier Flexible Retrieval after 180 days, and aborts incomplete uploads after 7 days.

## Try it

1. In CloudShell, create a bucket with a unique name: `aws s3 mb s3://dev-s3-demo-<your-initials>-<random-number>`.
2. Turn on versioning: `aws s3api put-bucket-versioning --bucket <name> --versioning-configuration Status=Enabled`.
3. Run `echo hello > notes.txt`, then upload the same file twice (`aws s3 cp notes.txt s3://<name>/`), then run `aws s3api list-object-versions --bucket <name>` and see two versions.
4. In the console, open the bucket's **Management** tab and add a lifecycle rule that deletes expired delete markers and incomplete multipart uploads.
5. Clean up: in the console, select the bucket, choose **Empty** (it removes all versions), then **Delete**.

## Exam tips

- Objects over 100 MB: **multipart upload**; over 5 GB it is required. Add a lifecycle rule to abort incomplete uploads.
- Faster uploads from far away: **S3 Transfer Acceleration**; faster or partial downloads: byte-range fetches.
- Process each new object: **S3 Event Notifications** to Lambda, SQS or SNS; many targets or advanced filtering: **EventBridge**. Avoid recursive triggers.
- Cheaper storage over time: **lifecycle rules**; unknown access patterns: **S3 Intelligent-Tiering**.
- Protection from deletes: **versioning**; mandatory retention: **Object Lock**.

## Key terms

- **Prefix**: the start of a key, used like a folder.
- **Multipart upload**: an upload split into parts sent separately and joined at the end.
- **Event notification**: a message Amazon S3 sends when objects are created or removed.
- **Lifecycle rule**: a rule that transitions or expires objects by age.
- **Delete marker**: the placeholder a delete creates in a versioned bucket.
