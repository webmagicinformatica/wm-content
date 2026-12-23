# CloudFront security: origin access control, signed URLs, headers and geo restriction

A training company sells video courses. The videos sit in S3 behind Amazon CloudFront. One day they find their course files shared on a forum, as direct S3 links that work for anyone, and the forum links bypass CloudFront entirely, so the AWS WAF rules on the distribution never see those requests. CloudFront security means three things: the origin only talks to CloudFront, only the right viewers get private content, and every response carries the right protections.

## Lock the origin

**Origin access control (OAC)** lets CloudFront sign its requests to an S3 origin, so the bucket can stay **private** with Block Public Access on. It replaces the older origin access identity (OAI) and also supports buckets encrypted with SSE-KMS and requests that write objects. The bucket policy allows only the CloudFront service, and only for your distribution:

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Principal": { "Service": "cloudfront.amazonaws.com" },
    "Action": "s3:GetObject",
    "Resource": "arn:aws:s3:::example-courses/*",
    "Condition": { "StringEquals": {
      "AWS:SourceArn": "arn:aws:cloudfront::111122223333:distribution/EDFDVBD6EXAMPLE"
    } }
  }]
}
```

If objects use SSE-KMS, the KMS key policy must also let `cloudfront.amazonaws.com` decrypt, with the same `AWS:SourceArn` condition.

For a **load balancer origin**, which must be reachable from CloudFront:

- In the ALB's security group, allow inbound only from the AWS managed prefix list **`com.amazonaws.global.cloudfront.origin-facing`**, which holds CloudFront's origin-facing addresses.
- Add a **custom header** with a secret value in the CloudFront origin settings, and have the ALB (a listener rule) or a regional WAF web ACL reject requests without it. The prefix list proves the request came from CloudFront; the header proves it came from **your** distribution.
- Newer designs can use **CloudFront VPC origins**, which reach an ALB or instances in private subnets with no public exposure at all.

## Private content: signed URLs and signed cookies

For paid or private content, CloudFront checks a signature before serving.

| | Signed URL | Signed cookies |
|---|---|---|
| Grants access to | One file per URL | Many files, such as a whole folder or a video's segments |
| URL changes? | Yes, the signature is in the query string | No, the signature travels in cookies |
| Good for | A single download, clients without cookie support | Streaming video made of many segments, a members' area |

Your application signs with a **private key**; you upload the matching **public key** to CloudFront and add it to a **key group**, which the cache behaviour trusts. A **custom policy** can also limit the viewer's IP range, a start time and wildcard paths; a **canned policy** only sets an expiry. Key groups are managed with IAM permissions and are the recommended method, rather than the older root-user CloudFront key pairs.

## TLS between viewers and CloudFront

- **Viewer protocol policy** per behaviour: allow HTTP and HTTPS, **redirect HTTP to HTTPS**, or HTTPS only.
- **Security policy**: the minimum TLS version and ciphers for viewers (for example a TLS 1.2 policy).
- **Custom domain certificates** must come from **AWS Certificate Manager in us-east-1** (N. Virginia), whatever Region your origin is in, or be imported into IAM.
- **Origin protocol policy** separately controls HTTPS from CloudFront to the origin.

## Response headers policies

A **response headers policy** adds headers to every response without changing the origin. The managed security headers policy adds:

- **Strict-Transport-Security (HSTS)**: browsers use only HTTPS for your domain;
- **X-Frame-Options**: stops other sites framing your pages (clickjacking);
- **X-Content-Type-Options** and **Referrer-Policy**.

A custom policy can add a **Content-Security-Policy**, which tells browsers which sources of scripts and styles are allowed, a strong control against cross-site scripting.

## Geo restriction or WAF geo match

- **CloudFront geo restriction**: an allow list or block list of countries for the whole distribution. Simple, no extra cost, returns 403.
- **AWS WAF geo match**: a rule condition you can combine with others, such as "block these countries only on `/admin`", or count first, or add a label. Use it when the decision needs more than the country.

**Field-level encryption** encrypts chosen form fields (for example a card number) at the edge with your public key, so only the back-end service holding the private key can read them.

## S3 CORS is not access control

**CORS** (cross-origin resource sharing) settings on a bucket tell browsers whether JavaScript from another website may read a response. They don't stop anyone fetching the object with `curl`. Access control is the bucket policy, OAC and signed URLs; CORS only relaxes a browser rule.

## Worked example

The training company fixes their setup: the bucket becomes private with OAC and the policy above; course videos require **signed cookies** issued after login, because each video is hundreds of segment files; the distribution redirects HTTP to HTTPS with a TLS 1.2 security policy and an ACM certificate from us-east-1; a response headers policy adds HSTS and a content security policy; and geo restriction blocks the two countries where they have no licence to sell.

## Try it

In CloudShell, list CloudFront's origin-facing prefix list and check your distributions:

```bash
aws ec2 describe-managed-prefix-lists --region us-east-1 \
  --filters Name=prefix-list-name,Values=com.amazonaws.global.cloudfront.origin-facing \
  --query 'PrefixLists[].[PrefixListId,PrefixListName]'
aws cloudfront list-distributions --query 'DistributionList.Items[].[Id,DomainName]'
```

Nothing is created, so there is nothing to clean up.

## Exam tips

- "S3 content must be reachable only through CloudFront": **OAC** plus a bucket policy with `AWS:SourceArn`; keep Block Public Access on.
- One file: **signed URL**. Many files without changing URLs: **signed cookies**.
- A custom certificate for CloudFront must be in **ACM in us-east-1**.
- Country blocking for the whole site: **geo restriction**; country plus other conditions: **WAF geo match**.
- CORS is not a security boundary.

## Key terms

- **OAC**: lets CloudFront sign requests to a private S3 origin.
- **Key group**: public keys CloudFront trusts for signed URLs and cookies.
- **Viewer protocol policy**: how CloudFront treats HTTP from viewers.
- **Response headers policy**: headers CloudFront adds to responses.
- **CORS**: browser rules for cross-origin reads.
