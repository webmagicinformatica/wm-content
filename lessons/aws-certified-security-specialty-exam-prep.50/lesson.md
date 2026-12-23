# Requiring encryption in transit: TLS policies, ACM and aws:SecureTransport

Most AWS endpoints accept HTTPS, and most of your clients probably use it. "Most" is the problem. One old script calling Amazon S3 over plain HTTP, or one load balancer listener that still accepts TLS 1.0, is enough to fail an audit or leak data on a network you don't control. The goal is not just to *offer* encryption in transit but to *require* it, so that plain connections fail.

## Load balancer security policies

An **Application Load Balancer (ALB)** HTTPS listener and a **Network Load Balancer (NLB)** TLS listener each have a **security policy**. The policy decides which TLS protocol versions and cipher suites the load balancer accepts from clients.

- AWS publishes predefined policies named like `ELBSecurityPolicy-TLS13-1-2-2021-06`, which allows TLS 1.3 and TLS 1.2 with strong ciphers. Others allow TLS 1.3 only, add FIPS-validated cryptography, or keep older versions for legacy clients.
- Choose the strictest policy your clients can use. Older policies that allow TLS 1.0 and 1.1 exist only for compatibility.
- List the policies and their protocols with `aws elbv2 describe-ssl-policies`, and change a listener with:

```bash
aws elbv2 modify-listener \
  --listener-arn <listener-arn> \
  --ssl-policy ELBSecurityPolicy-TLS13-1-2-2021-06
```

For browsers, add an **HTTP listener on port 80** whose only action is a **redirect to HTTPS on port 443** (status code 301). Users who type the plain address still end up encrypted, and nothing is served over HTTP.

## AWS Certificate Manager

A TLS listener needs a certificate. **AWS Certificate Manager (ACM)** issues public certificates at no charge for use with integrated services.

- **DNS validation**: ACM gives you a CNAME record to add to your domain. While that record stays in place, ACM **renews the certificate automatically** before it expires. With email validation, someone has to approve each renewal, which is how certificates end up expiring.
- **Where they work**: Elastic Load Balancing, Amazon CloudFront, Amazon API Gateway and other integrated services. For CloudFront, request the certificate in **US East (N. Virginia)**. A certificate is regional for load balancers, so request it in the load balancer's Region.
- ACM manages the private key for you; you can't download the key of a standard public certificate. ACM also offers **exportable public certificates**, at a charge, when you need to install one on your own servers.

## Denying plain HTTP to S3 with aws:SecureTransport

Every request to an AWS API carries the condition key **`aws:SecureTransport`**: `true` when it arrived over TLS, `false` when it didn't. A bucket policy can deny every non-TLS request:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyInsecureTransport",
      "Effect": "Deny",
      "Principal": "*",
      "Action": "s3:*",
      "Resource": [
        "arn:aws:s3:::amzn-s3-demo-bucket",
        "arn:aws:s3:::amzn-s3-demo-bucket/*"
      ],
      "Condition": { "Bool": { "aws:SecureTransport": "false" } }
    }
  ]
}
```

Notes:

- It's a **Deny**, so it overrides any Allow, for every principal, including administrators.
- Include both the bucket ARN and the objects ARN (`/*`), so list and object requests are both covered.
- The same pattern works in other resource policies, such as Amazon SNS topic policies, Amazon SQS queue policies and AWS KMS key policies.

To require a **minimum TLS version**, S3 supports the `s3:TlsVersion` condition key:

```json
"Condition": { "NumericLessThan": { "s3:TlsVersion": "1.2" } }
```

in a Deny statement, which refuses requests made with TLS older than 1.2.

## Databases and caches

- **Amazon RDS**: each engine has a parameter that rejects unencrypted connections. For PostgreSQL and SQL Server it is `rds.force_ssl`; for MySQL and MariaDB it is `require_secure_transport`. Set it in a custom DB parameter group. Newer engine versions may turn it on by default; check the documentation for your engine. Clients should also verify the server certificate using the RDS certificate bundle.
- **Amazon ElastiCache**: turn on **in-transit encryption** for the cluster, and connect with TLS-enabled clients. Plan this when you create the cluster, because changing it later needs care.

## End-to-end TLS or termination at the load balancer

- **TLS termination**: the load balancer decrypts traffic and forwards it to targets over HTTP inside your VPC. It is simpler, lets the ALB inspect requests for routing and AWS WAF, and keeps certificates in ACM.
- **End-to-end encryption**: traffic is encrypted all the way to the target. With an ALB, use an **HTTPS target group** so the ALB re-encrypts to the target. With an NLB, a **TCP listener** on port 443 passes the TLS connection through untouched, and the target holds the certificate, but the load balancer can't see inside it.

If a compliance rule says "encrypted all the way to the instance", termination alone does not meet it.

## Worked example

A company stores reports in S3 and serves an app behind an ALB. To require encryption in transit:

1. The bucket policy denies `s3:*` when `aws:SecureTransport` is `false`, and denies TLS older than 1.2.
2. The ALB has an HTTPS listener with an ACM certificate (DNS validated) and the `ELBSecurityPolicy-TLS13-1-2-2021-06` policy, plus an HTTP listener that only redirects.
3. The ALB forwards to an HTTPS target group, so traffic is encrypted to the instances.
4. The RDS PostgreSQL parameter group sets `rds.force_ssl` to 1.

## Try it

1. In AWS CloudShell (us-east-1), run `aws elbv2 describe-ssl-policies --names ELBSecurityPolicy-TLS13-1-2-2021-06 --query 'SslPolicies[].SslProtocols'` and read the allowed protocols.
2. Open any bucket's **Permissions** tab and read the bucket policy. Would a plain HTTP request be refused?
3. Nothing to clean up; these steps only read.

## Exam tips

- "Ensure all access to the bucket uses encryption in transit": a bucket policy **Deny** with `aws:SecureTransport` = `false`. Default encryption is about data at rest and doesn't help.
- "Allow only TLS 1.2 or later at the load balancer": change the listener's **security policy**.
- Certificates that keep expiring: switch to **DNS validation**.
- CloudFront certificates must be in **us-east-1**.
- "Encrypted all the way to the instance": an HTTPS target group or NLB TCP passthrough, not termination alone.

## Key terms

- **Security policy**: the TLS versions and ciphers a load balancer listener accepts.
- **DNS validation**: proving domain control with a CNAME record, allowing automatic renewal.
- **`aws:SecureTransport`**: a condition key that is true when a request used TLS.
- **TLS termination**: decrypting traffic at the load balancer.
