# Presigned URLs and signed URLs: time-limited access with Amazon S3 and Amazon CloudFront

A learning app lets users upload profile photos and download their invoices. Making the bucket public is out of the question, and sending every file through your API servers is slow and expensive. What you want is a link that lets **one person** do **one thing** with **one file** for **a few minutes**. That is exactly what a presigned URL is.

## What a presigned URL is

A **presigned URL** is an ordinary Amazon S3 URL with a signature and an expiry time in its query string. It was signed with **your** credentials, so anyone who holds it can perform that **one operation** (for example `GET` or `PUT`) on that **one object** until it expires, with your permissions. The bucket stays private, and no AWS credentials are given to the browser.

Two consequences follow:

- The signer must itself be allowed to do the operation. If your role can't `s3:GetObject`, the URL fails.
- Signing is a local calculation with no call to AWS, so it succeeds even when the permission is missing. The URL is checked **when it is used**, not when it is created. If the signer loses the permission, or its credentials expire, the URL stops working.

## Generating them

```python
import boto3
s3 = boto3.client("s3", region_name="us-east-1")
download = s3.generate_presigned_url(
    "get_object", Params={"Bucket": "my-app-files", "Key": "invoices/inv-1001.pdf"}, ExpiresIn=300)
upload = s3.generate_presigned_url(
    "put_object", Params={"Bucket": "my-app-files", "Key": "photos/u-42.jpg",
                          "ContentType": "image/jpeg"}, ExpiresIn=300)
```

- `generate_presigned_post` creates a **presigned POST** for HTML form uploads, with conditions such as a maximum file size (`content-length-range`) and a key prefix.
- The CLI's `aws s3 presign s3://bucket/key --expires-in 300` creates **download** URLs only (default one hour).

## How long can it last

- Signed with an IAM user's long-term access keys: up to **7 days** (604,800 seconds).
- Signed with **temporary credentials** (an assumed role, a Lambda execution role, an EC2 instance profile, CloudShell): it stops working when those credentials expire, **even if you asked for longer**.

Keep expiry short: minutes for an upload, a little longer for a large download.

## Uploads straight from the browser

1. The browser asks your API for an upload URL; the API checks who the user is and picks the key (`photos/u-42.jpg`), never trusting a key from the client.
2. The API returns a presigned `PUT` URL or POST form.
3. The browser uploads directly to Amazon S3, so the file never passes through your servers.
4. An S3 event notification can then process the new photo.

The bucket needs a **CORS** configuration that allows `PUT` (or `POST`) from your site's origin, and the browser must send the same `Content-Type` that was signed.

## When the URL fails

| Symptom | Likely cause |
|---|---|
| `AccessDenied` with "Request has expired" | the expiry passed, or the signing credentials expired |
| `AccessDenied` | the signer lacks the permission, or a bucket policy denies it |
| `SignatureDoesNotMatch` | a different method, `Content-Type` or header than was signed |
| Redirect or Region error | the client was created for a different Region than the bucket |

## Amazon CloudFront signed URLs and signed cookies

When content is served through **Amazon CloudFront**, you sign CloudFront URLs instead:

- **Signed URL**: access to **one file**, good for a single download or for clients that don't support cookies.
- **Signed cookies**: access to **many files** without changing their URLs, good for a video made of hundreds of segments or a whole premium folder.

You upload a **public key** to CloudFront, add it to a **key group**, and set the distribution's behaviour to require signed requests from that key group. Your application signs with the matching **private key** (kept in AWS Secrets Manager, never in code). A canned policy sets only an expiry; a custom policy can also set a start time, IP range and a wildcard path.

Keep the bucket private behind CloudFront with **origin access control (OAC)**: the bucket policy allows only that distribution to read, so nobody can bypass the signed URLs by going to Amazon S3 directly.

## Choosing an approach

| Need | Use |
|---|---|
| Short-term access to one S3 object | S3 presigned URL |
| Private content at the edge, one file | CloudFront signed URL |
| Private content at the edge, many files | CloudFront signed cookies |
| An app that calls many AWS APIs for each user | Cognito identity pool credentials, scoped per user |
| Truly public assets | CloudFront with OAC, no signing |

## Worked example

A user opens "My invoices". The API checks the user owns invoice 1001, then returns a five-minute presigned `GET` URL; the browser downloads directly from S3. For the premium video course page, the server sets CloudFront signed cookies for `/videos/premium/*` valid for two hours, and the player fetches every segment without any further signing.

## Try it

In CloudShell:

1. `aws s3 mb s3://dev-presign-<your-initials>-<random-number>` and `echo hello > hello.txt && aws s3 cp hello.txt s3://<bucket>/`.
2. `aws s3 presign s3://<bucket>/hello.txt --expires-in 60`, then `curl "<url>"`: you see `hello`.
3. Wait over a minute and run the same `curl`: you get an `AccessDenied` error saying the request has expired.
4. Clean up: `aws s3 rb s3://<bucket> --force` and `rm hello.txt`.

## Exam tips

- Temporary access to one private S3 object, without making it public: **presigned URL**.
- A presigned URL carries the **signer's** permissions and can't outlive the signer's temporary credentials; the maximum is 7 days.
- Browser uploads without going through your servers: presigned **PUT** or **POST**, plus bucket **CORS**.
- CloudFront: **signed URL** for one file, **signed cookies** for many; **OAC** keeps the bucket private.

## Key terms

- **Presigned URL**: an S3 URL that grants one operation on one object until it expires.
- **Signed cookie**: a CloudFront cookie that grants access to many files.
- **Key group**: the public keys CloudFront trusts to verify signatures.
- **Origin access control (OAC)**: lets only CloudFront read a private S3 origin.
