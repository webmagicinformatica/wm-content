# Instance profiles, service roles, execution roles and IMDSv2

A web application on EC2 has a small bug: it fetches any URL a user gives it. An attacker gives it `http://169.254.169.254/latest/meta-data/iam/security-credentials/`, and the application fetches the instance's AWS credentials and shows them on the page. This is server-side request forgery (SSRF), and it has caused real breaches. Two things decide how bad it gets: which role the instance has, and which version of the Instance Metadata Service it uses.

## Roles for compute, not keys

Compute should never hold long-term access keys. Keys in a file or an environment variable can be copied and used for months. Instead, every AWS compute service can take an IAM role and receive **temporary credentials** that rotate automatically.

| Compute | How it gets a role |
|---|---|
| EC2 | An **instance profile**, a container that holds one IAM role. Credentials come from the Instance Metadata Service. |
| ECS task | A **task role** for the application's own AWS calls. |
| ECS agent | A **task execution role** for pulling images from ECR, writing logs to CloudWatch Logs and fetching secrets named in the task definition. |
| Lambda | An **execution role**. |
| EKS pods | **IAM roles for service accounts (IRSA)**, through the cluster's OIDC provider, or **EKS Pod Identity**, through the Pod Identity Agent and an association between a service account and a role. |

The ECS pair is a classic trap. If the container can't pull its image or write logs, fix the **execution role**. If the application can't read from S3, fix the **task role**.

## Service roles and service-linked roles

- A **service role** is a role you create for a service to act for you, such as a role that CodeBuild or AWS Config uses. You control its permissions.
- A **service-linked role** is predefined by the service and linked to it. Only that service can assume it, and you can't change its permissions. It is usually created for you when you first use the feature.

## iam:PassRole is a privilege

When you launch an instance with a profile, or create a Lambda function with a role, you **pass** a role to a service. That needs `iam:PassRole`.

PassRole matters because it is a route to privilege escalation. A user who can launch instances and pass an administrator role can start an instance with that role and use its credentials. Limit it to specific roles and services:

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Action": "iam:PassRole",
    "Resource": "arn:aws:iam::111122223333:role/app-web-role",
    "Condition": {"StringEquals": {"iam:PassedToService": "ec2.amazonaws.com"}}
  }]
}
```

Never allow `iam:PassRole` on `"Resource": "*"` for people who shouldn't become administrators.

## IMDSv2

The **Instance Metadata Service** (IMDS) at `169.254.169.254` gives an instance information about itself, including its role's temporary credentials.

- **IMDSv1** answers simple GET requests. Any SSRF bug that can make a GET can steal credentials.
- **IMDSv2** is session-oriented. The caller first sends a **PUT** request to get a session token, then sends the token in a header with every request:

```bash
TOKEN=$(curl -s -X PUT "http://169.254.169.254/latest/api/token" \
  -H "X-aws-ec2-metadata-token-ttl-seconds: 21600")
curl -s -H "X-aws-ec2-metadata-token: $TOKEN" \
  http://169.254.169.254/latest/meta-data/instance-id
```

Why this stops most SSRF:

- Most SSRF bugs can only make GET requests and can't add custom headers.
- IMDSv2 refuses a token request that carries an `X-Forwarded-For` header, which is what many proxies add.
- The **hop limit** (the PUT response's IP time to live) defaults to a small value, so the token can't travel through extra network hops. Containers on EC2 that use the host's metadata may need a hop limit of 2.

## Requiring IMDSv2

- At launch: **Metadata version: V2 only (token required)** in the console, or `--metadata-options HttpTokens=required`.
- For a running instance: `aws ec2 modify-instance-metadata-options --instance-id <id> --http-tokens required`.
- As the **account default** in a Region: `aws ec2 modify-instance-metadata-defaults --http-tokens required`.
- In AMIs: register the image with IMDS support set to v2.0.
- Across an organization: an SCP that denies `ec2:RunInstances` unless `ec2:MetadataHttpTokens` is `required`, or a declarative policy.
- Before switching, the CloudWatch metric `MetadataNoToken` shows which instances still make IMDSv1 calls.

## When credentials are stolen anyway

Amazon GuardDuty watches for instance credentials being used from somewhere else. Its **InstanceCredentialExfiltration** findings report credentials from an instance role used outside AWS, or from another AWS account. Respond by revoking the role's active sessions and fixing the SSRF bug.

## Worked example

A company's web servers run with IMDSv1 allowed, and an SSRF bug is reported.

1. CloudWatch `MetadataNoToken` shows only the old AWS SDK in one service uses IMDSv1. The team updates it.
2. They set `--http-tokens required` on the running instances and as the account default in each Region.
3. They narrow the instance role to the one S3 bucket the application needs, and limit `iam:PassRole` for developers to that role.
4. An SCP now denies launches without IMDSv2. A repeat of the SSRF attack gets no token, so no credentials.

## Try it

In AWS CloudShell (us-east-1), read your current account default. This changes nothing:

1. `aws ec2 get-instance-metadata-defaults`
2. If the output shows no `HttpTokens` value, the account default is not set, and each AMI and launch decides. Note it for the next lab.
3. Nothing was created, so there is nothing to clean up.

## Exam tips

- "Image pull fails" or "logs missing" in ECS: the task execution role. "App can't call AWS": the task role.
- SSRF stealing instance credentials: require IMDSv2, then reduce the role's permissions. GuardDuty detects the exfiltration.
- `iam:PassRole` on `*` is privilege escalation. Scope it to role ARNs and `iam:PassedToService`.
- Long-term access keys on an instance are always the wrong answer.

## Key terms

- **Instance profile**: the container that attaches one IAM role to an EC2 instance.
- **Task execution role**: what the ECS agent uses to pull images, write logs and fetch secrets.
- **Service-linked role**: a predefined role that only its service can assume.
- **IMDSv2**: the token-based version of the Instance Metadata Service.
- **Hop limit**: how many network hops the IMDSv2 token response can travel.
