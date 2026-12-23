# AWS Systems Manager: managed nodes, Session Manager, Run Command and Parameter Store

You have fifty instances, and a security fix needs one command run on each of them. Opening SSH port 22, sharing keys and logging in fifty times is slow and risky. **AWS Systems Manager** lets you run that command, open a shell or read a setting on every server, with access controlled by IAM and every action logged.

## Managed nodes

Systems Manager works on **managed nodes**: EC2 instances, on-premises servers and virtual machines in other clouds. A node becomes managed when three things are true:

1. **The SSM Agent** is installed and running. It is preinstalled on many AWS-provided AMIs, including Amazon Linux 2023 and recent Windows Server and Ubuntu images.
2. **Permissions.** An instance profile with the managed policy `AmazonSSMManagedInstanceCore`, or **Default Host Management Configuration**, which gives every EC2 instance in a Region the permissions through a Systems Manager setting.
3. **A network path** from the agent, outbound over HTTPS, to the Systems Manager endpoints: through an internet gateway, a NAT gateway, or **interface VPC endpoints** for `ssm`, `ssmmessages` and `ec2messages` in private subnets.

No inbound ports are needed: the agent always connects out.

For servers outside AWS, create a **hybrid activation**; the code and ID register the server as a managed node with an `mi-` ID.

**Fleet Manager** in the console shows all managed nodes, their OS, agent version and status, and lets you browse files, view logs and manage users. The Systems Manager console can show nodes across accounts and Regions of an organization.

## Session Manager

**Session Manager** opens an interactive shell (or PowerShell) on a managed node from the console, the AWS CLI or a Session Manager plugin.

- No SSH keys, no open inbound ports, no bastion hosts.
- Access is IAM: allow `ssm:StartSession` on chosen instances or tags.
- Sessions can be **logged** to Amazon S3 or CloudWatch Logs, and the start and end are recorded in CloudTrail.
- **Port forwarding** reaches, for example, a database through the node.

## Run Command

**Run Command** runs an SSM **document** on many nodes at once, such as `AWS-RunShellScript`, `AWS-RunPowerShellScript` or `AWS-ConfigureAWSPackage`.

- **Targets**: instance IDs, tags (for example `Environment=prod`) or resource groups.
- **Rate control**: concurrency (how many nodes at a time) and an error threshold that stops the run if too many fail.
- Output goes to the console, Amazon S3 or CloudWatch Logs; status changes can notify through Amazon SNS.

```bash
aws ssm send-command \
  --document-name AWS-RunShellScript \
  --targets Key=tag:Environment,Values=prod \
  --parameters 'commands=["sudo dnf -y update openssl"]' \
  --max-concurrency 10% --max-errors 1
```

## Parameter Store

**Parameter Store** keeps configuration and secrets centrally:

| Type | Use |
|---|---|
| `String` | Plain values such as an endpoint URL |
| `StringList` | Comma-separated values |
| `SecureString` | Values encrypted with AWS KMS (the AWS managed key or your own) |

- **Hierarchies** such as `/prod/web/db-host` let IAM policies allow a whole path.
- **Standard** tier is free with smaller values; **Advanced** tier allows larger values and parameter policies (such as expiration), for a charge.
- Applications read values with `GetParameter` (add `--with-decryption` for SecureString), and CloudFormation can reference them.
- For automatic rotation of secrets, use AWS Secrets Manager instead.

## Troubleshooting a node that doesn't appear

1. Is the **agent** running? (`sudo systemctl status amazon-ssm-agent` on Linux)
2. Does the instance have the **instance profile** or Default Host Management Configuration?
3. Can it **reach** the endpoints? Private subnets need a NAT gateway or the three interface endpoints.
4. Is the instance's **clock** and DNS working? The agent's log is in `/var/log/amazon/ssm/`.

## Try it

1. Launch a small Amazon Linux 2023 instance with an instance profile that has `AmazonSSMManagedInstanceCore`, no key pair and no inbound rules.
2. Find it in **Fleet Manager** and start a **Session Manager** session.
3. Tag it `Patch=lab` and run `AWS-RunShellScript` with `uptime` against that tag.
4. Create a `SecureString` parameter and read it back with decryption.
5. Clean up: terminate the instance, delete the parameter and the role.

## Exam tips

- "Shell access without SSH or open ports" means Session Manager.
- A node missing from Fleet Manager: check agent, instance profile and network path, in that order.
- Run Command targets by tag with concurrency and error thresholds.
- Parameter Store SecureString encrypts with KMS but doesn't rotate; Secrets Manager rotates.

## Key terms

- **Managed node**: a server Systems Manager can manage, with the SSM Agent, permissions and a network path.
- **SSM document**: a JSON or YAML definition of actions Systems Manager runs.
- **Session Manager**: browser or CLI shell access to managed nodes through IAM.
- **SecureString**: a Parameter Store value encrypted with AWS KMS.
