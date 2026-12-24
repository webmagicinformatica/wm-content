# Lab: Host a static website in a private S3 bucket behind CloudFront

## Goal

You publish a small website without ever making its bucket public. Amazon CloudFront serves the pages over HTTPS from edge locations, and origin access control (OAC) plus a bucket policy make CloudFront the only reader of the bucket. Then you change a page and use an invalidation to push the change out before the cache expires.

## Where and cost

- **Where:** your own AWS account (the Free plan works), in the AWS Management Console and AWS CloudShell in your browser.
- **Time:** about 35 minutes, plus waiting while the distribution deploys.
- **Cost:** almost nothing. Two small files in S3 cost a fraction of a cent, and a few page loads fit within CloudFront's free usage allowance on pay-as-you-go pricing. Check the current CloudFront pricing page. A distribution has no hourly charge, but you still delete it at the end.

## Before you start

Sign in as your admin user in your home Region. This lab does not need the bucket from the versioning lab.

## Step 1: Create a private bucket with two pages

1. Open **S3 > Buckets > Create bucket**. **Bucket type:** General purpose. **Bucket name:** for example `site-lab-asha-20261224`. Keep **Block all public access** ticked and every other default. Choose **Create bucket**.
2. Open **CloudShell** and create the two pages and upload them (use your bucket name):

```bash
BUCKET=site-lab-asha-20261224
cat > index.html <<'EOF'
<!doctype html>
<html><head><meta charset="utf-8"><title>Lab site</title></head>
<body><h1>Hello from CloudFront</h1><p>Version 1</p></body></html>
EOF
cat > error.html <<'EOF'
<!doctype html>
<html><head><meta charset="utf-8"><title>Not found</title></head>
<body><h1>Page not found</h1></body></html>
EOF
aws s3 cp index.html s3://$BUCKET/
aws s3 cp error.html s3://$BUCKET/
```

   Each `cp` prints an `upload:` line. The CLI sets `Content-Type: text/html` from the `.html` extension. (You can also create the files on your computer and use **Upload** in the console.)

## Step 2: Create the distribution with origin access control

1. Open **CloudFront > Distributions > Create distribution**.
2. If the console asks you to choose a pricing plan, choose **Pay as you go**.
3. **Distribution name** (if asked): `site-lab`. **Distribution type** (if asked): Single website or app. Skip any custom domain.
4. **Origin:** **Origin type:** Amazon S3. **S3 origin** (or **Origin domain**): choose your bucket, `site-lab-asha-20261224.s3.<region>.amazonaws.com`. Do not use an S3 website endpoint.
5. **Origin access:** choose the option that keeps the bucket private through CloudFront:
   - in the current wizard, keep **Allow private S3 bucket access to CloudFront** selected and the recommended origin settings; this uses OAC;
   - in the older form, choose **Origin access control settings (recommended)**, then **Create new OAC**, keep the defaults (Sign requests) and choose **Create**.
6. **Cache settings / Default cache behavior:** keep the recommended settings: **Viewer protocol policy:** Redirect HTTP to HTTPS, **Cache policy:** CachingOptimized.
7. **Web Application Firewall (WAF):** choose **Do not enable security protections** for this lab (WAF has its own charges).
8. If the page shows **Default root object**, type `index.html`.
9. Review and choose **Create distribution**. Copy the **Distribution domain name**, for example `d1234abcd5678.cloudfront.net`. **Last modified** shows **Deploying** for a few minutes.
10. If you could not set the root object in the wizard: on the distribution's **General** tab, under **Settings**, choose **Edit**, set **Default root object** to `index.html` and choose **Save changes**.

## Step 3: Apply the bucket policy

1. Open your bucket's **Permissions** tab and scroll to **Bucket policy**.
2. If the current wizard updated the policy for you, you see a statement like the one below. If the policy is empty, go back to CloudFront: a banner on the distribution (or **Origins** > select the origin > **Edit**) offers **Copy policy**. Copy it, then in S3 choose **Bucket policy > Edit**, paste it and **Save changes**.

```json
{
  "Version": "2012-10-17",
  "Statement": {
    "Sid": "AllowCloudFrontServicePrincipalReadOnly",
    "Effect": "Allow",
    "Principal": { "Service": "cloudfront.amazonaws.com" },
    "Action": "s3:GetObject",
    "Resource": "arn:aws:s3:::site-lab-asha-20261224/*",
    "Condition": {
      "StringEquals": {
        "AWS:SourceArn": "arn:aws:cloudfront::111122223333:distribution/EDFDVBD6EXAMPLE"
      }
    }
  }
}
```

The principal is the CloudFront service, and the condition limits it to your one distribution's ARN. **Block all public access** can stay on, because this policy does not grant public access.

Optional: on the distribution's **Error pages** tab choose **Create custom error response**, **HTTP error code:** 403, **Customize error response:** Yes, **Response page path:** `/error.html`, **HTTP Response code:** 404. Without list permission, S3 answers 403 for missing objects, so this shows your error page instead.

## Step 4: Test both ways in

1. When **Last modified** shows a date instead of Deploying, open `https://d1234abcd5678.cloudfront.net` (your domain). You see "Hello from CloudFront, Version 1" over HTTPS with CloudFront's certificate.
2. In S3, open `index.html` and copy its **Object URL** from **Properties**, for example `https://site-lab-asha-20261224.s3.ap-south-1.amazonaws.com/index.html`. Open it in a browser. You get an XML error with `<Code>AccessDenied</Code>`: the bucket itself stays private.

## Step 5: Change the page and invalidate it

1. In CloudShell, change the page and upload it:

```bash
BUCKET=site-lab-asha-20261224
sed -i 's/Version 1/Version 2/' index.html
aws s3 cp index.html s3://$BUCKET/
```

2. Refresh the CloudFront URL. You probably still see Version 1: the edge location serves its cached copy until the cache time (TTL) expires, which is 24 hours by default with CachingOptimized.
3. Open the distribution's **Invalidations** tab, choose **Create invalidation**, enter the object path `/index.html` and choose **Create invalidation**. Wait until **Status** shows Completed (usually under a minute or two).
4. Refresh again. You see Version 2. If the root URL still shows Version 1 but `https://<your distribution>.cloudfront.net/index.html` shows Version 2, create one more invalidation for the path `/`.

CLI fallback for the invalidation:

```bash
DIST_ID=EDFDVBD6EXAMPLE   # replace with your distribution ID from the Distributions list
aws cloudfront create-invalidation --distribution-id $DIST_ID --paths /index.html --query 'Invalidation.[Id,Status]' --output text
```

It prints an invalidation ID and `InProgress`.

## Check your work

- `https://<your distribution>.cloudfront.net` shows the page over HTTPS.
- The S3 object URL returns `AccessDenied`, and **Block all public access** is still on.
- The **Invalidations** tab lists a completed invalidation for `/index.html`, and the page now shows Version 2.

## Clean up

1. **CloudFront:** select the distribution and choose **Disable**, then confirm. Wait until **Last modified** shows a date instead of Deploying (several minutes).
2. Select it again and choose **Delete**, then confirm. Both the current wizard and the older form created an origin access control; once the distribution is gone, delete it under **Security > Origin access** (it has no charge, but it keeps the account tidy).
3. **S3:** select the bucket, choose **Empty**, type `permanently delete` and confirm. Then choose **Delete**, type the bucket name and confirm.
4. In CloudShell, remove the local copies with `rm index.html error.html` if you like.
