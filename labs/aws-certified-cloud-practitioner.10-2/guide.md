# Lab: Serve a private S3 bucket through Amazon CloudFront

**Goal:** put a web page in a private Amazon S3 bucket, serve it to the world through an Amazon CloudFront distribution that alone can read the bucket (origin access control), see caching at the edge, and clear the cache with an invalidation.

**Where and cost:** your own AWS account, in AWS CloudShell and the AWS Management Console in your browser, Region US East (N. Virginia) `us-east-1` (CloudFront itself is global). About 35 minutes, most of it waiting for CloudFront to deploy. CloudFront's always-free allowance covers 1 TB of data transfer out and 10 million requests a month, and the first 1,000 invalidation paths each month are free, so this lab costs nothing; the S3 bucket holds two tiny files. Delete the distribution and the bucket at the end.

**Before you start:** sign in as your admin identity, check the Region is `us-east-1`, and open **AWS CloudShell**. Use one CloudShell tab for the whole lab: later steps use variables set in earlier ones.

## 1. Create a private bucket with a page

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
BUCKET=clf-lab-cdn-$ACCOUNT
aws s3 mb s3://$BUCKET --region us-east-1
echo '<h1>Hello from CloudFront, version 1</h1>' > index.html
aws s3 cp index.html s3://$BUCKET/index.html --content-type text/html
curl -s -o /dev/null -w "%{http_code}\n" https://$BUCKET.s3.us-east-1.amazonaws.com/index.html
```

The last line prints `403`: new buckets block all public access, so nobody can read the page directly from S3. Keep it that way.

## 2. Create an origin access control

An **origin access control (OAC)** makes CloudFront sign its requests to S3, so the bucket can trust CloudFront without being public.

```bash
OAC=$(aws cloudfront create-origin-access-control --origin-access-control-config \
  Name=clf-lab-oac,SigningProtocol=sigv4,SigningBehavior=always,OriginAccessControlOriginType=s3 \
  --query OriginAccessControl.Id --output text); echo $OAC
```

## 3. Create the distribution

```bash
cat > dist.json <<EOF2
{
  "CallerReference": "clf-lab-$(date +%s)",
  "Comment": "clf-lab-cdn",
  "Enabled": true,
  "DefaultRootObject": "index.html",
  "PriceClass": "PriceClass_100",
  "Origins": {"Quantity": 1, "Items": [{
    "Id": "s3-origin",
    "DomainName": "$BUCKET.s3.us-east-1.amazonaws.com",
    "OriginAccessControlId": "$OAC",
    "S3OriginConfig": {"OriginAccessIdentity": ""}
  }]},
  "DefaultCacheBehavior": {
    "TargetOriginId": "s3-origin",
    "ViewerProtocolPolicy": "redirect-to-https",
    "CachePolicyId": "658327ea-f89d-4fab-a63d-7e88639e58f6",
    "Compress": true
  }
}
EOF2
DIST=$(aws cloudfront create-distribution --distribution-config file://dist.json --query Distribution.Id --output text)
DOMAIN=$(aws cloudfront get-distribution --id $DIST --query Distribution.DomainName --output text)
echo $DIST $DOMAIN
```

You see an ID and a domain such as `d111111abcdef8.cloudfront.net`. Some settings to notice:

- `CachePolicyId` `658327ea-...` is the AWS managed **CachingOptimized** policy: it caches objects for up to a day by default.
- `redirect-to-https` sends any `http://` visitor to `https://`, with a free certificate for the `cloudfront.net` domain.
- `PriceClass_100` uses edge locations in North America and Europe only, the cheapest price class.

## 4. Let only this distribution read the bucket

```bash
cat > policy.json <<EOF2
{"Version": "2012-10-17", "Statement": [{
  "Effect": "Allow",
  "Principal": {"Service": "cloudfront.amazonaws.com"},
  "Action": "s3:GetObject",
  "Resource": "arn:aws:s3:::$BUCKET/*",
  "Condition": {"StringEquals": {"AWS:SourceArn": "arn:aws:cloudfront::$ACCOUNT:distribution/$DIST"}}
}]}
EOF2
aws s3api put-bucket-policy --bucket $BUCKET --policy file://policy.json
```

The policy allows the CloudFront service to read objects, but only when the request comes from **your** distribution. Block Public Access stays on, because this is not public access.

## 5. Open the page through CloudFront

Wait for the distribution to deploy to the edge locations (5 to 15 minutes):

```bash
aws cloudfront wait distribution-deployed --id $DIST && echo deployed
```

Meanwhile, open **CloudFront** in the console, choose the distribution `clf-lab-cdn`, and read the **Origins** and **Behaviors** tabs.

Then:

```bash
curl -s https://$DOMAIN/
curl -s -o /dev/null -D - https://$DOMAIN/ | grep -i -E '^x-cache|^x-amz-cf-pop|^age'
curl -s -o /dev/null -D - https://$DOMAIN/ | grep -i -E '^x-cache|^x-amz-cf-pop|^age'
```

The first line prints the page. The headers show `x-cache: Miss from cloudfront` or `Hit from cloudfront`, and `x-amz-cf-pop`, the edge location that answered (for example `IAD89-C1`, near Washington DC). On the repeated request you see `Hit from cloudfront` and an `age` header: the edge served its cached copy without asking S3. Open `https://` plus the domain in your browser too.

S3 directly still returns `403`; only CloudFront can read the bucket.

## 6. Change the page and invalidate the cache

```bash
echo '<h1>Hello from CloudFront, version 2</h1>' > index.html
aws s3 cp index.html s3://$BUCKET/index.html --content-type text/html
curl -s https://$DOMAIN/
```

You still see **version 1**: the edge keeps its cached copy until it expires. Tell CloudFront to drop it:

```bash
INV=$(aws cloudfront create-invalidation --distribution-id $DIST --paths "/" "/index.html" \
  --query Invalidation.Id --output text)
aws cloudfront wait invalidation-completed --distribution-id $DIST --id $INV && curl -s https://$DOMAIN/
```

Now you see **version 2**. In real sites, versioned file names (such as `app.3f2a1.js`) avoid most invalidations.

## Check your work

- S3 directly returns `403`, and CloudFront returns the page over HTTPS.
- A repeated request shows `Hit from cloudfront`.
- After the invalidation, CloudFront serves version 2.

## Clean up

A distribution must be disabled, and the change deployed, before it can be deleted:

```bash
aws cloudfront get-distribution-config --id $DIST > dc.json
ETAG=$(jq -r .ETag dc.json)
jq '.DistributionConfig | .Enabled=false' dc.json > dc-off.json
aws cloudfront update-distribution --id $DIST --if-match $ETAG --distribution-config file://dc-off.json \
  --query Distribution.Status --output text
aws cloudfront wait distribution-deployed --id $DIST
aws cloudfront delete-distribution --id $DIST \
  --if-match $(aws cloudfront get-distribution --id $DIST --query ETag --output text)
aws cloudfront delete-origin-access-control --id $OAC \
  --if-match $(aws cloudfront get-origin-access-control --id $OAC --query ETag --output text)
aws s3 rb s3://$BUCKET --force
rm -f index.html dist.json policy.json dc.json dc-off.json
```

Disabling takes 5 to 15 minutes. If you have to leave, come back later and run the commands from `delete-distribution` on, after setting `DIST`, `OAC` and `BUCKET` again (find the IDs in the CloudFront console).

## Troubleshooting

- **CloudFront returns `403 AccessDenied`**: check the bucket policy's `AWS:SourceArn` has your distribution ID, and that the origin `DomainName` is the bucket's Regional name (`BUCKET.s3.us-east-1.amazonaws.com`).
- **The browser downloads the page instead of showing it**: the object's content type is wrong; upload it again with `--content-type text/html`.
- **`DistributionNotDisabled` when deleting**: the disable hasn't finished deploying; run the `wait` command again.
- **`Your account must be verified before you can add new CloudFront resources`**: some new accounts need a check by AWS first. Open **Support**, create a case under **Account and billing**, and ask for CloudFront to be enabled; try the lab again when they reply.
- **`PreconditionFailed`**: the ETag changed; run the command again so it reads the current ETag.
