# Lab: A CloudFront distribution for a private S3 bucket with an invalidation

## Goal

Serve a page from a private S3 bucket through CloudFront with origin access control, prove the bucket itself stays private, and see caching and an invalidation at work.

## Where and cost

- Your own AWS account, in the AWS console and AWS CloudShell. The bucket goes in **US East (N. Virginia) us-east-1**; CloudFront is global.
- About 25 minutes, most of it waiting for the distribution to deploy.
- Cost: a few requests and a tiny object cost almost nothing. Some invalidation paths each month are free; check the current CloudFront pricing page. Choose the **pay-as-you-go** option if the console offers a flat-rate plan.

## Step 1: Create a private bucket and upload version 1

1. Open the **S3** console and choose **Create bucket**. **Bucket name**: `lab-cf-<your-account-id>`. Keep **Block all public access** ticked. Choose **Create bucket**.
2. In CloudShell, create and upload the page:

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
BUCKET=lab-cf-$ACCOUNT
aws s3api create-bucket --bucket $BUCKET   # skip if you created it in the console
echo '<h1>version 1</h1>' > index.html
aws s3 cp index.html s3://$BUCKET/index.html --content-type text/html
```

## Step 2: Create the distribution with origin access control

1. Open the **CloudFront** console and choose **Create distribution**. If the console offers plans, choose pay-as-you-go.
2. **Origin domain**: choose your bucket from the list (`lab-cf-<account-id>.s3.us-east-1.amazonaws.com`), not the website endpoint.
3. **Origin access**: **Origin access control settings (recommended)**. Choose **Create new OAC**, keep the defaults (**Sign requests**) and choose **Create**.
4. **Default cache behavior**: **Viewer protocol policy**: **Redirect HTTP to HTTPS**. **Cache policy**: **CachingOptimized**.
5. **Web Application Firewall (WAF)**: choose **Do not enable security protections** for this lab.
6. **Default root object**: `index.html`. Choose **Create distribution**.
7. A banner says the S3 bucket policy needs updating. Choose **Copy policy**, then the link to the bucket's **Permissions** tab, **Bucket policy > Edit**, paste and **Save changes**. Some console versions offer to update the policy for you; either way the policy should allow `cloudfront.amazonaws.com` to call `s3:GetObject`, with a condition on your distribution's ARN in `AWS:SourceArn`.

## Step 3: Test the distribution and the bucket

1. Wait until **Last modified** shows a date instead of **Deploying** (several minutes).
2. Copy the **Distribution domain name** (`dxxxxxxxx.cloudfront.net`) and open `https://dxxxxxxxx.cloudfront.net/` in a browser. You see **version 1**.
3. Open the object URL directly: `https://lab-cf-<account-id>.s3.us-east-1.amazonaws.com/index.html`. You get **403 Forbidden** (AccessDenied), because the bucket allows only your distribution.

From CloudShell:

```bash
CF=dxxxxxxxx.cloudfront.net   # your domain name
curl -s https://$CF/
curl -s -o /dev/null -w '%{http_code}\n' https://$BUCKET.s3.us-east-1.amazonaws.com/index.html
```

## Step 4: Upload version 2 and see the cached copy

```bash
echo '<h1>version 2</h1>' > index.html
aws s3 cp index.html s3://$BUCKET/index.html --content-type text/html
curl -s -D - https://$CF/ | grep -iE 'x-cache|version'
```

You still get **version 1**, with `x-cache: Hit from cloudfront`. The edge keeps its copy until the TTL expires; with CachingOptimized the default TTL is long (a day), so the object will not change on its own soon.

## Step 5: Invalidate and check again

1. In the distribution, open the **Invalidations** tab and choose **Create invalidation**.
2. **Add object paths**: `/index.html`. Because `/` is served through the default root object, add `/` on a second line too. Choose **Create invalidation**.
3. Wait until **Status** shows **Completed** (usually under a minute or two).
4. Refresh the browser or run:

```bash
curl -s -D - https://$CF/ | grep -iE 'x-cache|version'
```

The first request shows **version 2** with `x-cache: Miss from cloudfront`; run it again and it shows `Hit from cloudfront`.

CLI fallback for the invalidation:

```bash
DIST=$(aws cloudfront list-distributions --query "DistributionList.Items[?DomainName=='$CF'].Id" --output text)
aws cloudfront create-invalidation --distribution-id $DIST --paths /index.html /
```

For real releases, versioned file names (such as `app.3f2c1.js`) are better than invalidations.

## Check your work

- The distribution domain serves the page from the private bucket.
- The direct S3 object URL returns **403**.
- After the invalidation completes, the distribution serves **version 2**, and `x-cache` shows a Miss and then a Hit.

## Clean up

Nothing here is needed by the next lab.

1. In **CloudFront**, select the distribution and choose **Disable**. Wait until **Last modified** shows a date again (several minutes).
2. Select it and choose **Delete**.
3. Under **Security > Origin access** (or **Origin access** in the left menu), delete the OAC you created.
4. In **S3**, select the bucket, choose **Empty**, confirm, then **Delete**.

```bash
aws s3 rb s3://$BUCKET --force
```
