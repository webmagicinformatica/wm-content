# Lab: Serve a private S3 website through CloudFront with origin access control

**Goal:** serve a page from a private S3 bucket through Amazon CloudFront over HTTPS, prove that the bucket can't be reached directly, and use an invalidation to publish a new version before the cached copy expires.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell, Region us-east-1 for the bucket (CloudFront itself is global). About 25 minutes, most of it waiting for the distribution to deploy. Cost: effectively nothing at lab volumes; a few requests and kilobytes, and the first invalidation paths each month are free. Don't turn on AWS WAF protections in this lab, because they are charged.

**Before you start:** sign in as your admin identity, switch the console to **US East (N. Virginia) us-east-1** and open AWS CloudShell from the console toolbar. Pick a bucket name that is unique worldwide, for example `saa-lab-cf-` followed by your initials and a few digits.

## Part 1: Create a private bucket and a page

1. Open the **Amazon S3** console and choose **Create bucket**.
2. **Bucket type:** General purpose. **Bucket name:** your chosen name. Leave **Block all public access** ticked (the default) and choose **Create bucket**.
3. In CloudShell, set your bucket name and upload a first version of the page:

```bash
B=saa-lab-cf-xy-4821
echo '<h1>Version 1</h1>' > index.html
aws s3 cp index.html s3://$B/index.html --content-type text/html
```

The output ends with `upload: ./index.html to s3://saa-lab-cf-xy-4821/index.html`. (CLI alternative for step 2: `aws s3 mb s3://$B --region us-east-1`; new buckets block public access by default.)

## Part 2: Create the distribution

4. Open the **CloudFront** console and choose **Distributions > Create distribution**.
5. **Origin domain:** choose your bucket from the list (the entry ending in `s3.us-east-1.amazonaws.com` or `s3.amazonaws.com`).
6. **Origin access:** choose **Origin access control settings (recommended)**, then **Create new OAC**. Keep the defaults (**Sign requests**) and choose **Create**.
7. Under **Default cache behavior**, **Viewer protocol policy:** choose **Redirect HTTP to HTTPS**. Keep the default cache policy (**CachingOptimized**).
8. **Web Application Firewall (WAF):** choose **Do not enable security protections**.
9. Under **Settings**, **Default root object:** type `index.html`.
10. Choose **Create distribution**. Note the **Distribution domain name** (like `d111111abcdef8.cloudfront.net`) and the distribution **ID**.

If your console shows a guided wizard instead, choose the same things: pay-as-you-go pricing if you're asked for a plan, an Amazon S3 origin with private access through origin access control, no security protections, and then set the default root object under **General > Settings > Edit**.

## Part 3: Apply the bucket policy

11. A banner says the S3 bucket policy needs to be updated. Choose **Copy policy**, then the link to the bucket's permissions.
12. In S3, on the bucket's **Permissions** tab, under **Bucket policy**, choose **Edit**, paste the policy and choose **Save changes**.

The policy allows only the CloudFront service, and only for your distribution, to read objects. CLI fallback (replace the ID with your distribution ID):

```bash
DIST=E2EXAMPLE12345
ACCT=$(aws sts get-caller-identity --query Account --output text)
cat > policy.json <<JSON
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Principal": { "Service": "cloudfront.amazonaws.com" },
    "Action": "s3:GetObject",
    "Resource": "arn:aws:s3:::$B/*",
    "Condition": { "StringEquals": { "AWS:SourceArn": "arn:aws:cloudfront::$ACCT:distribution/$DIST" } }
  }]
}
JSON
aws s3api put-bucket-policy --bucket $B --policy file://policy.json
```

`put-bucket-policy` prints nothing when it succeeds. Block Public Access stays on: this policy isn't public, because it names one service and one distribution.

## Part 4: Test both paths

13. In the **Distributions** list, wait until **Last modified** shows a date instead of **Deploying** (often 5 to 10 minutes).
14. Open `https://` followed by your distribution domain name in a browser. You see **Version 1**, with a padlock.
15. In CloudShell, check the HTTP redirect and the direct S3 path (replace the domain with yours):

```bash
CF=d111111abcdef8.cloudfront.net
curl -sI http://$CF/ | head -1
curl -s https://$B.s3.amazonaws.com/index.html | head -3
```

The first command prints a `301 Moved Permanently` line: HTTP is redirected to HTTPS. The second prints an XML error containing `<Code>AccessDenied</Code>`: the bucket can't be read directly.

## Part 5: Publish a new version with an invalidation

16. Upload a changed page:

```bash
echo '<h1>Version 2</h1>' > index.html
aws s3 cp index.html s3://$B/index.html --content-type text/html
```

17. Reload the CloudFront page. It still shows **Version 1**, because the edge serves its cached copy until the TTL ends.
18. In CloudFront, open your distribution, choose the **Invalidations** tab, then **Create invalidation**. **Add object paths:** `/index.html` and, on a second line, `/` (the root URL is cached under its own path). Choose **Create invalidation**.

```bash
DIST=E2EXAMPLE12345   # your distribution ID
aws cloudfront create-invalidation --distribution-id $DIST --paths "/index.html" "/"
```

19. When the invalidation's **Status** shows **Completed** (usually within a minute or two), reload the page. It shows **Version 2**.

## Check your work

- The page loads over HTTPS from the CloudFront domain name, and HTTP is redirected to HTTPS.
- The direct S3 URL returns **AccessDenied**.
- After the invalidation, the CloudFront page shows **Version 2**.

## Clean up

No later lab in this section needs these resources, so remove them all.

1. In CloudFront, select the distribution and choose **Disable**. Wait until **Last modified** shows a date again (several minutes), then select it and choose **Delete**.
2. Optional: under **Security > Origin access**, delete the origin access control you created.
3. Empty and delete the bucket:

```bash
aws s3 rb s3://$B --force
```

The output lists the deleted object, then `remove_bucket: saa-lab-cf-xy-4821`. Cost: effectively nothing at lab volumes (the first invalidation paths each month are free).
