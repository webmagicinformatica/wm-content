# Amazon S3 performance and transfers: multipart upload, Transfer Acceleration and Requester Pays

A film studio in Mumbai uploads 40 GB video files to a bucket in us-east-1. Each upload takes hours, and a dropped connection means starting again. S3 has several tools for this: scaling by prefix, multipart upload, Transfer Acceleration, and billing options that put transfer costs where they belong.

## Request rates and prefixes

- Each **prefix** in a bucket supports at least **3,500 PUT/COPY/POST/DELETE** and **5,500 GET/HEAD** requests per second.
- There is no limit on the number of prefixes. An application that needs more throughput spreads its keys across prefixes (for example `customer-0001/`, `customer-0002/`) and sends requests in parallel.
- S3 scales gradually as load grows; a sudden jump may briefly return `503 Slow Down` responses, which SDKs retry.

## Multipart upload

Multipart upload splits one object into parts that upload independently and in parallel, then S3 assembles them.

- **Recommended** for objects over **100 MB**; **required** over **5 GB**, the limit of a single PUT. Objects can be up to 50 TB.
- Up to 10,000 parts. A failed part is retried on its own.
- The AWS CLI (`aws s3 cp`) and SDKs switch to multipart automatically above a threshold you can configure.
- Incomplete uploads leave stored parts you pay for: add a lifecycle rule to **abort incomplete multipart uploads**.
- For downloads, **byte-range GETs** fetch ranges of an object in parallel, and also let you read just the part you need.

## S3 Transfer Acceleration

- Uploads and downloads go to the nearest **Amazon CloudFront edge location** and then travel over the AWS global network to the bucket's Region, avoiding most of the public internet.
- Turn it on in the bucket's properties and use the endpoint `bucketname.s3-accelerate.amazonaws.com`. The bucket name must not contain dots.
- It adds a per-GB charge, applied only when acceleration is likely to be faster. AWS offers a speed comparison tool to test it from your location.
- Best for large files sent over long distances. It combines with multipart upload.

## Paying less for transfers

- **Batch small files**: every request is charged and has overhead, so combine many small files into larger objects (for example, a daily archive) where the application allows it.
- **Requester Pays buckets**: the requester pays for requests and data transfer; the owner pays for storage. Requesters must be authenticated AWS identities and send the `x-amz-request-payer` header (the CLI's `--request-payer requester`). Use it to share large datasets with other organisations.
- **Amazon CloudFront**: caching popular objects at the edge cuts latency and the number of requests to S3. Data transfer from S3 to CloudFront is not charged; check the current pricing page for data transfer prices.
- **S3 Batch Operations** run one operation (copy, tag, restore, invoke Lambda) across billions of existing objects, instead of scripts sending one request each.

## Reading faster

- **S3 Express One Zone** stores data in **directory buckets** in one Availability Zone you choose, with consistent single-digit millisecond latency. Put it in the same AZ as the compute that reads it, such as machine learning training or interactive analytics. Data is in one AZ, so keep another copy of anything you cannot recreate.
- To read part of an object, use **byte-range GETs**, or query data in place with **Amazon Athena**. **S3 Select** is closed to new customers, so do not design new solutions around it.

## Worked example

The studio turns on Transfer Acceleration for its bucket and sets its upload tool to use the accelerate endpoint with multipart upload in 100 MB parts and ten parallel threads. Dropped connections now retry one part, and uploads travel the AWS network from the Mumbai edge. A lifecycle rule aborts incomplete uploads after 7 days. Partners who download raw footage use a Requester Pays bucket, so their downloads are billed to them.

```bash
aws s3api put-bucket-accelerate-configuration \
  --bucket example-studio-footage \
  --accelerate-configuration Status=Enabled
aws configure set default.s3.use_accelerate_endpoint true
aws configure set default.s3.multipart_chunksize 100MB
aws s3 cp film.mov s3://example-studio-footage/raw/
```

## Try it

1. In CloudShell, create a 200 MB test file: `dd if=/dev/zero of=big.bin bs=1M count=200`.
2. Upload it with `aws s3 cp big.bin s3://<your-bucket>/`; the CLI uses multipart automatically.
3. Clean up: delete the object and the local file (`rm big.bin`), and the bucket if you created one.

## Exam tips

- SAA-C03 questions about slow uploads of large files point to multipart upload; over 5 GB it is required.
- "Users far from the bucket's Region upload slowly" points to S3 Transfer Acceleration.
- "Share data, but others should pay for downloads" points to Requester Pays.
- "Thousands of requests per second are throttled" points to spreading keys across prefixes.
- "Single-digit millisecond access from compute in one AZ" points to S3 Express One Zone.

## Key terms

- **Prefix**: the start of an object key; request rates scale per prefix.
- **Multipart upload**: uploading one object as parts in parallel.
- **Byte-range GET**: a download of a specific range of bytes.
- **Transfer Acceleration**: routing transfers through edge locations and the AWS network.
- **Requester Pays**: a bucket setting that bills requests and transfer to the requester.
