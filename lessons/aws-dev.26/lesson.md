# Certificates and keys for developers: ACM, AWS Private CA, TLS and SSH key pairs

You create a certificate for `shop.example.com` in AWS Certificate Manager, open Amazon CloudFront to attach it, and the certificate isn't in the list. A week later a teammate commits an SSH private key to the repository "just for testing". Certificates and keys are small things that cause big outages and big leaks. Here is how developers get and handle them safely on AWS.

## AWS Certificate Manager (ACM)

**ACM** issues **public TLS certificates** at no extra charge for use with integrated services: **Elastic Load Balancing**, **Amazon CloudFront**, **Amazon API Gateway** custom domains and others. ACM stores the private key for you and deploys the certificate to the service.

- **Validation** proves you control the domain. **DNS validation** asks you to create a CNAME record; with Amazon Route 53, the console can create it in one click. Email validation also exists, but DNS is preferred.
- **Renewal** is automatic for DNS-validated certificates that are in use, as long as the CNAME record stays in place.
- **Region rule**: an ACM certificate can only be used in its own Region. **Amazon CloudFront** (and edge-optimized API Gateway endpoints) only use certificates from **US East (N. Virginia), us-east-1**. A load balancer or a Regional API in eu-west-1 needs a certificate in eu-west-1.

## Imported and exportable certificates

- You can **import** a certificate from another certificate authority. ACM doesn't renew imported certificates; it sends expiry events to Amazon EventBridge so you can act in time.
- Certificates ACM issues for integrated services can't be downloaded with their private key. ACM also offers **exportable public certificates** for your own servers, at a charge; check the current documentation for details.

## AWS Private CA

For **internal** names (`orders.internal`) and **mutual TLS (mTLS)** between services, you need certificates that only your own systems trust. **AWS Private CA** runs a private certificate authority for you. ACM can issue private certificates from it and renew them, and services can request short-lived certificates directly. Private CA has its own pricing, including a cheaper **short-lived certificate** mode for certificates valid only for days; check the current pricing page.

In **mutual TLS**, the client also presents a certificate, and the server checks it against the CA it trusts. **API Gateway custom domains** support mTLS: you upload a **truststore** (the CA certificates you trust) to Amazon S3 and point the domain at it; turn off the default `execute-api` endpoint so clients can't bypass the check.

## TLS in transit

Terminate TLS with an ACM certificate on CloudFront, the load balancer or API Gateway, and use TLS from there to your backend where the data is sensitive. AWS service endpoints already use TLS; your SDK calls are encrypted by default.

## Certificates for local development

For a local HTTPS server, a **self-signed** certificate is enough:

```bash
openssl req -x509 -newkey rsa:2048 -nodes -keyout dev-key.pem -out dev-cert.pem \
  -days 30 -subj "/CN=localhost"
```

Browsers warn about it, which is correct: nothing trusts it. Use it only on your machine, never in production, and never commit the key.

## SSH key pairs for Amazon EC2

An **EC2 key pair** is a public key that EC2 places on a Linux instance at launch; you keep the private key. EC2 supports **ED25519** and **RSA** keys (ED25519 is for Linux instances only). Create one in the console (you download the private key once) or create your own and import the public half:

```bash
ssh-keygen -t ed25519 -f ~/.ssh/dev-key -C dev-key
aws ec2 import-key-pair --key-name dev-key --public-key-material fileb://~/.ssh/dev-key.pub
```

Better still, avoid long-lived keys:

- **EC2 Instance Connect** pushes a temporary public key to the instance for one connection, controlled by IAM.
- **AWS Systems Manager Session Manager** opens a shell with no inbound SSH port and no key at all, controlled by IAM and logged.

## Keep private keys out of code

Private keys (TLS, SSH, CloudFront signing keys) belong in **AWS Secrets Manager** or **Systems Manager Parameter Store** as a `SecureString`, encrypted with KMS and read at run time by a role that needs them. Add `*.pem` and key files to `.gitignore`, and scan commits for secrets.

## Worked example

The shop requests a public certificate for `shop.example.com` and `api.example.com` **in us-east-1**, validates it with a Route 53 CNAME, and attaches it to the CloudFront distribution and to an edge-optimized API Gateway custom domain. The internal order and payment services use certificates from AWS Private CA and talk mutual TLS. Developers reach instances with Session Manager, so no SSH keys are shared at all.

## Try it

In CloudShell (no charge):

1. Run the `openssl req` command above, then `openssl x509 -in dev-cert.pem -noout -subject -enddate` to read its name and expiry.
2. Run `ssh-keygen -t ed25519 -f dev-key -N "" -C dev-key` and `aws ec2 import-key-pair --key-name dev-key --public-key-material fileb://dev-key.pub`.
3. Run `aws ec2 describe-key-pairs --key-names dev-key` and note the key type.
4. Clean up: `aws ec2 delete-key-pair --key-name dev-key` and `rm dev-key dev-key.pub dev-key.pem dev-cert.pem`.

## Exam tips

- Certificate for CloudFront: request or import it in **us-east-1**. For a load balancer or Regional API: the **same Region**.
- Automatic renewal: ACM-issued, DNS-validated certificates; imported certificates are **not** renewed.
- Internal TLS and mutual TLS: **AWS Private CA**.
- Shell access without managing SSH keys: **Session Manager** or **EC2 Instance Connect**.
- Private keys go in **Secrets Manager** or Parameter Store `SecureString`, never in code.

## Key terms

- **ACM**: AWS Certificate Manager, which issues and renews TLS certificates.
- **DNS validation**: proving domain control with a CNAME record.
- **AWS Private CA**: a managed private certificate authority.
- **Mutual TLS**: both client and server present certificates.
- **Key pair**: a public key on the instance and a private key you keep.
