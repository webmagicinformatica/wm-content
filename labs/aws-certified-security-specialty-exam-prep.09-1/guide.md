# Lab: Put a private S3 site behind CloudFront with OAC and an AWS WAF rate limit

**Goal:** serve a page from a private S3 bucket through Amazon CloudFront only, using origin access control (OAC), then protect the distribution with an AWS WAF web ACL that has the Core rule set and a rate-based rule, tested in Count mode before you switch it to Block.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell, Region **US East (N. Virginia) us-east-1**. About 20 minutes, plus a few minutes of waiting while CloudFront deploys. S3 storage and a few hundred CloudFront requests cost nothing or fractions of a cent. **AWS WAF is not free:** it bills per web ACL and per rule each month (prorated) plus per million requests, so delete the web ACL the same day. Check the current pricing pages. Console screens change over time; if a label differs slightly, look for the closest match.

**Before you start**

- Sign in as an administrator user (not the root user) and choose us-east-1.
- Pick a unique suffix for the bucket name, for example `<your-initials>-4821`.

## Step 1: Create a private bucket with a page

1. In CloudShell, create the bucket and a page:

```bash
aws s3 mb s3://scs-lab-site-<your-initials>-4821 --region us-east-1
echo '<html><body><h1>Served through CloudFront only</h1></body></html>' > index.html
aws s3 cp index.html s3://scs-lab-site-<your-initials>-4821/index.html --content-type text/html
```

Expected output: `make_bucket:` then `upload: ./index.html to s3://...`.

2. Confirm **Block Public Access** is on (it is by default for new buckets):

```bash
aws s3api get-public-access-block --bucket scs-lab-site-<your-initials>-4821
```

All four settings should be `true`.

## Step 2: Create the distribution with OAC

1. Open **CloudFront > Distributions > Create distribution**. If you are asked to choose a pricing plan, choose the **pay-as-you-go** option.
2. **Distribution name:** `scs-lab-site`. Choose **Single website or app**, then **Next**. Skip the optional domain setup with **Next**.
3. **Specify origin:** **Origin type** **Amazon S3**. For **S3 origin**, choose **Browse S3** and select `scs-lab-site-<your-initials>-4821`.
4. **Settings:** **Use recommended origin settings**. For an S3 origin this sets up origin access control (OAC), so CloudFront signs its requests to the bucket and viewers are redirected to HTTPS. Choose **Next**.
5. **Enable security protections:** choose **Do not enable security protections**. You will attach your own web ACL in Step 4. Choose **Next**.
6. Review and choose **Create distribution**. CloudFront updates the bucket policy for you.
7. Check it: open **S3 > scs-lab-site-<your-initials>-4821 > Permissions > Bucket policy**. The policy allows the `cloudfront.amazonaws.com` service principal to call `s3:GetObject`, only when `AWS:SourceArn` is your distribution. (If the policy is empty, open the distribution's **Origins** tab, edit the origin, choose **Copy policy** and paste it here.)
8. Back in CloudFront, wait until **Last modified** changes from **Deploying** to a date (a few minutes). Note the **Distribution domain name**, such as `d111111abcdef8.cloudfront.net`.

Older versions of the console show one long form instead of these steps. If you see it, choose the bucket as **Origin domain**, choose **Origin access control settings (recommended)** with **Create new OAC**, choose **Do not enable security protections**, create the distribution, then use the banner's **Copy policy** to update the bucket policy.

## Step 3: Confirm CloudFront works and S3 refuses

In CloudShell (use your own domain name and bucket):

```bash
curl -s -o /dev/null -w "%{http_code}\n" https://d111111abcdef8.cloudfront.net/index.html
curl -s -o /dev/null -w "%{http_code}\n" https://scs-lab-site-<your-initials>-4821.s3.amazonaws.com/index.html
```

Expected output: `200` for CloudFront and `403` for the S3 URL. The bucket is private; only your distribution can read it.

## Step 4: Create the web ACL

1. Open **WAF & Shield**. The newer console calls a web ACL a **protection pack (web ACL)** and offers templates; this lab uses the **standard console**, which you can open from the navigation pane. There, open **Web ACLs** and choose **Create web ACL**.
2. **Resource type:** **Amazon CloudFront distributions** (CloudFront web ACLs are global). **Name:** `scs-lab-acl`. **CloudWatch metric name:** `scs-lab-acl`.
3. **Associated AWS resources > Add AWS resources:** select your distribution and choose **Add**. Choose **Next**.
4. **Add rules > Add managed rule groups > AWS managed rule groups:** turn on **Add to web ACL** for **Core rule set**. Choose **Add rules**.
5. **Add rules > Add my own rules and rule groups:**
   - **Rule type:** **Rate-based rule**
   - **Name:** `rate-100`
   - **Rate limit:** `100`
   - **Evaluation window:** **5 minutes**
   - **Request aggregation:** **Source IP address**
   - **Scope of inspection and rate limiting:** **Consider all requests**
   - **Action:** **Count**
   
   Choose **Add rule**.
6. **Default web ACL action for requests that don't match any rules:** **Allow**. Choose **Next**.
7. **Set rule priority:** move `rate-100` to the top, above the Core rule set. Choose **Next**.
8. Keep **Request sampling options** and **CloudWatch metrics** turned on. Choose **Next**, review, and **Create web ACL**.

## Step 5: Send a burst and read the results

1. In CloudShell, send 300 requests and count the status codes:

```bash
for i in $(seq 1 300); do
  curl -s -o /dev/null -w "%{http_code}\n" https://d111111abcdef8.cloudfront.net/index.html
done | sort | uniq -c
```

Expected output: `300 200`. The rule is only counting, so nothing is blocked.

2. Wait two or three minutes; rate-based rules take a short time to react. Open **Web ACLs > scs-lab-acl** (choose **Global (CloudFront)** if asked for a Region).
3. On the **Traffic overview** or **Overview** tab, look at the metrics for `rate-100`: the **Counted** requests should rise. In **Sampled requests**, filter on the rule `rate-100` and check that the source IP is your CloudShell address.
4. Switch to Block: on the **Rules** tab, select `rate-100`, choose **Edit**, set **Action** to **Block**, and **Save rule**.
5. Run the burst again. After the rule reacts, the output includes `403` responses, for example `220 200` and `80 403`. Exact numbers vary.

## Check your work

- The page loads through the CloudFront domain (`200`) and is refused on the S3 URL (`403`).
- The web ACL's metrics or sampled requests show `rate-100` matching your burst.

## Clean up

The next lab does not use any of this. Remove it all today, because the web ACL is billed monthly while it exists:

1. **Web ACL:** **Web ACLs > scs-lab-acl > Associated AWS resources**, select the distribution, **Disassociate**. Then on the Web ACLs list, select `scs-lab-acl` and **Delete**, typing `delete` to confirm.
2. **Distribution:** **CloudFront > Distributions**, select it, **Disable**. Wait until it finishes deploying (several minutes), then select it again and **Delete**. Optionally delete the OAC under **CloudFront > Origin access**.
3. **Bucket:** empty and delete it:

```bash
aws s3 rb s3://scs-lab-site-<your-initials>-4821 --force
rm index.html
```

Expected output: `delete:` for the object, then `remove_bucket:`.
