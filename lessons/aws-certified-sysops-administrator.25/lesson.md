# Encryption in transit: AWS Certificate Manager, TLS on load balancers and CloudFront

At 2 a.m. your site starts showing a certificate warning. Someone bought a certificate two years ago, installed it by hand and left the company. AWS Certificate Manager (ACM) exists so this never happens: it issues certificates, attaches them to AWS services and renews them for you. You still need to know where certificates can go, how validation works and what breaks.

## Public certificates from ACM

ACM issues **public TLS certificates** for your domain names. Public certificates used with integrated services cost nothing extra. Before ACM issues one, you prove you control the domain:

- **DNS validation**: ACM gives you a CNAME record to add to your DNS zone. If the zone is in Amazon Route 53, the console can create the record for you. As long as the record stays in place and the certificate is in use, ACM **renews automatically**. This is the recommended method.
- **Email validation**: ACM emails the domain's contacts, and someone must approve. Renewal also needs a person to act.

One certificate can cover several names. A wildcard such as `*.example.com` covers `www.example.com` and `api.example.com` but not `example.com` itself or `a.b.example.com`, so add the apex as a second name.

```bash
aws acm request-certificate \
  --domain-name example.com \
  --subject-alternative-names "*.example.com" \
  --validation-method DNS \
  --region us-east-1
```

## Where ACM certificates attach

ACM certificates are used by integrated services; you do not install them on an EC2 instance yourself.

| Service | Where the certificate must be |
|---|---|
| Elastic Load Balancing (ALB, NLB) | Same Region as the load balancer |
| Amazon CloudFront | **US East (N. Virginia) us-east-1**, whatever Region your origin is in |
| Amazon API Gateway | Regional endpoints: same Region; edge-optimized endpoints: us-east-1 |

You can also **import** a certificate from another certificate authority. ACM does **not** renew imported certificates: you must import a new one before it expires.

For private names inside your network, **AWS Private CA** runs a private certificate authority, and ACM can issue and renew private certificates from it.

## Watching expiry

- ACM publishes the **DaysToExpiry** metric in CloudWatch for each certificate. Alarm on it, especially for imported certificates.
- ACM sends daily **ACM Certificate Approaching Expiration** events to Amazon EventBridge, by default from 45 days before expiry for imported and private certificates and 30 days for public ones (you can change this in ACM settings). Route them to Amazon SNS.
- The AWS Config managed rule `acm-certificate-expiration-check` reports certificates close to expiry.

## HTTPS on load balancers

An Application Load Balancer **HTTPS listener** on port 443 uses an ACM certificate and a **security policy** that sets the TLS versions and ciphers, for example `ELBSecurityPolicy-TLS13-1-2-2021-06`, which allows TLS 1.3 and 1.2. Add an **HTTP listener on port 80 with a redirect action** to HTTPS, so nobody stays on plain HTTP.

The load balancer ends the TLS session. If traffic must stay encrypted all the way to the instances, **end-to-end encryption**, set the target group protocol to HTTPS and run TLS on the targets too. A Network Load Balancer can use a TLS listener, or pass TCP through so the targets handle TLS themselves.

CloudFront has similar settings: a **viewer protocol policy** of "Redirect HTTP to HTTPS" or "HTTPS only" between viewers and CloudFront, and an **origin protocol policy** between CloudFront and the origin.

## Enforcing TLS for Amazon S3

A bucket policy can refuse any request not sent over TLS:

```json
{
  "Sid": "DenyInsecureTransport",
  "Effect": "Deny",
  "Principal": "*",
  "Action": "s3:*",
  "Resource": ["arn:aws:s3:::reports-example", "arn:aws:s3:::reports-example/*"],
  "Condition": {"Bool": {"aws:SecureTransport": "false"}}
}
```

## Troubleshooting

- **Pending validation** for days: the CNAME record is missing, was added to the wrong hosted zone, or the domain's name servers do not point to that zone. A CAA record that does not allow Amazon can also block issuance.
- **The certificate does not appear in the CloudFront console**: it was requested in the wrong Region. Request or import it in us-east-1.
- **Browser name mismatch**: the certificate does not list the name the user typed, often the apex or a second-level subdomain missing from a wildcard.
- **Renewal failed** on a DNS-validated certificate: someone deleted the validation CNAME record.
- **Imported certificate expired**: ACM never renews imports; alarm on DaysToExpiry.

## Try it

1. Open **AWS Certificate Manager** in us-east-1 and choose **Request > Request a public certificate**.
2. If you own a test domain in Route 53, request `test.<your-domain>` with **DNS validation** and choose **Create records in Route 53**. Otherwise, just read the form and cancel.
3. Watch the status change from **Pending validation** to **Issued**.
4. Clean up: delete the certificate if it is not in use, and delete the validation CNAME record.

## Exam tips

- CloudFront only uses ACM certificates from us-east-1.
- DNS-validated ACM certificates renew automatically; imported certificates never do.
- Watch expiry with DaysToExpiry alarms and EventBridge expiry events.
- Redirect HTTP to HTTPS with an ALB listener rule or a CloudFront viewer protocol policy.
- `aws:SecureTransport` set to false in a bucket policy Deny forces TLS for S3.

## Key terms

- **DNS validation**: proving domain control with a CNAME record; enables automatic renewal.
- **Security policy**: the TLS versions and ciphers a load balancer listener accepts.
- **End-to-end encryption**: TLS from the client to the load balancer and again to the target.
- **Imported certificate**: a certificate from another authority, stored in ACM without renewal.
- **DaysToExpiry**: the CloudWatch metric counting days until a certificate expires.
