# Secure administrative access: Session Manager and EC2 Instance Connect

A team runs a bastion host: one public instance with port 22 open to the internet, and a shared SSH key that every administrator has a copy of. Nobody knows who ran which command last week, and a former contractor may still have the key. AWS gives you ways to reach instances with no open inbound ports, no shared keys and a full record of every session.

## AWS Systems Manager Session Manager

Session Manager opens a shell (or a PowerShell session on Windows) to an instance from the console, the AWS CLI or an SDK.

- **No inbound ports.** The **SSM Agent** on the instance makes an **outbound** HTTPS connection to Systems Manager. The security group can have no inbound rules at all.
- **No SSH keys.** Access is controlled by **IAM**: who may call `ssm:StartSession` on which instances. You can limit it by instance tags.
- **Session logging.** Session data, meaning the commands typed and their output, can be written to an **S3 bucket** and/or **CloudWatch Logs**. CloudTrail also records who started each session.
- **KMS encryption.** You can encrypt session data with your own **KMS key**, in addition to TLS.
- **Port forwarding.** Forward a local port to the instance, or through the instance to a remote host such as a private database. No inbound rule is needed for that either.
- **Preferences** set the idle timeout, maximum session duration and the operating system user that sessions run as.

An IAM policy that lets the web team start sessions only on instances tagged `Team=web`:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "ssm:StartSession",
      "Resource": "arn:aws:ec2:us-east-1:111122223333:instance/*",
      "Condition": {"StringEquals": {"ssm:resourceTag/Team": "web"}}
    },
    {
      "Effect": "Allow",
      "Action": "ssm:StartSession",
      "Resource": "arn:aws:ssm:us-east-1:111122223333:document/SSM-SessionManagerRunShell"
    }
  ]
}
```

## What Session Manager needs

Three things, and the exam often removes one of them:

1. **The SSM Agent**, running. It is preinstalled on Amazon Linux 2023 and many other AWS-provided AMIs.
2. **Permissions for the instance**: an instance profile with the `AmazonSSMManagedInstanceCore` managed policy. (Default Host Management Configuration can provide these permissions for a whole account and Region instead.) If sessions are logged or encrypted, the role also needs permission to write to the bucket or log group, and `kms:Decrypt` for the key.
3. **A network route to Systems Manager**: either outbound internet access, through a NAT gateway, or **VPC interface endpoints** for `ssm`, `ssmmessages` and `ec2messages` in a private subnet. Add endpoints for CloudWatch Logs, KMS and an S3 gateway endpoint if you use logging and encryption from an isolated subnet.

## EC2 Instance Connect

EC2 Instance Connect gives you SSH without managing long-term keys.

- You call the Instance Connect API. It **pushes a one-time public key** to the instance's metadata, where it is valid for only 60 seconds. You connect with the matching private key in that time.
- IAM controls who can push keys to which instances and operating system users. CloudTrail records each push.
- It still uses SSH, so the instance's security group must allow port 22 from where you connect.

**EC2 Instance Connect Endpoint** removes the need for a public IP address or a bastion host. You create the endpoint in a subnet of the VPC. It connects to instances in private subnets over SSH or RDP. The instance's security group allows port 22 only from the endpoint's security group, not from the internet.

## EC2 serial console

The **EC2 serial console** gives text access to an instance's serial port, as if a keyboard and screen were attached. It works even when networking or SSH is broken, for example after a bad firewall or boot configuration. It must be turned on at account level, it is controlled by IAM, and it needs an operating system user with a password. Treat it as **break-glass** access: rarely used and closely watched.

## Worked example

A company removes its bastion host:

1. All instances use Amazon Linux 2023 with an instance profile that includes `AmazonSSMManagedInstanceCore`.
2. Private subnets have VPC endpoints for `ssm`, `ssmmessages`, `ec2messages`, `logs` and `kms`.
3. Session Manager preferences send session logs to a CloudWatch Logs group and encrypt sessions with a KMS key.
4. IAM policies let each team start sessions only on instances with their team's tag.
5. Developers reach a private database with port forwarding:

```bash
aws ssm start-session --target i-0123456789abcdef0 \
  --document-name AWS-StartPortForwardingSessionToRemoteHost \
  --parameters '{"host":["db.example.internal"],"portNumber":["5432"],"localPortNumber":["15432"]}'
```

6. The bastion's security group rule for port 22 is deleted, and the bastion is terminated. Every session is now logged with the user's identity.

## Try it

The guided lab that follows builds this end to end. For a quick look:

1. In the console in us-east-1, open **Systems Manager > Session Manager > Preferences** and read the logging, encryption and timeout settings. Don't change them yet.
2. Open **Systems Manager > Fleet Manager** to see whether you have any managed nodes.
3. Nothing was created, so there is nothing to clean up.

## Exam tips

- "No inbound ports, no SSH keys, every command logged" points to Session Manager.
- A private-subnet instance doesn't appear in Session Manager: check the agent, the instance profile, and the route to Systems Manager (NAT or the `ssm`, `ssmmessages` and `ec2messages` endpoints).
- EC2 Instance Connect still needs port 22 open from the source. EC2 Instance Connect Endpoint reaches private instances without public IPs.
- The serial console is for break-glass troubleshooting when the network or SSH is broken.

## Key terms

- **Managed node**: an instance that Systems Manager can manage through its agent.
- **Session logging**: recording session commands and output to S3 or CloudWatch Logs.
- **Port forwarding**: tunnelling a local port through Session Manager to an instance or a remote host.
- **EC2 Instance Connect Endpoint**: a VPC endpoint for SSH or RDP to private instances.
- **Break-glass access**: emergency access used rarely and audited closely.
