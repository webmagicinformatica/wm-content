# Lab: Shell into a private instance with Session Manager, IMDSv2 required and no SSH

**Goal:** launch an instance that has no inbound rules and requires IMDSv2, open a shell on it with Session Manager, prove that a metadata request without a token fails while one with a token works, and record a session in CloudWatch Logs.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell in your browser, Region **US East (N. Virginia) us-east-1**. About 20 minutes. A `t3.micro` instance is free tier eligible for many accounts; otherwise it costs a few cents per hour while it runs, plus a public IPv4 address charge per hour. Session Manager itself has no extra charge, and a few log lines in CloudWatch Logs cost very little. Check the current pricing pages, and terminate the instance at the end.

**Before you start:**

- Sign in with permissions for IAM, EC2, Systems Manager and CloudWatch Logs (an administrator role is fine in a lab account).
- Check the Region selector shows **us-east-1**.
- You need no key pair: you will not use SSH at all. Nothing from the previous lab is needed.

## Step 1: Create the instance role

1. Open **IAM > Roles > Create role**.
2. Trusted entity type: **AWS service**. Service or use case: **EC2**, use case **EC2**. Choose **Next**.
3. Search for and tick `AmazonSSMManagedInstanceCore`. Choose **Next**.
4. Role name: `scs-lab-ssm-role`. Choose **Create role**. The console also creates an instance profile with the same name.

## Step 2: Launch the instance

1. Open **EC2 > Instances > Launch instances**. Name: `scs-lab-private`.
2. **Application and OS Images**: **Amazon Linux 2023 AMI** (the SSM Agent is preinstalled).
3. **Instance type**: `t3.micro`.
4. **Key pair**: **Proceed without a key pair**.
5. **Network settings > Edit**: keep the default VPC and a default subnet, **Auto-assign public IP: Enable**. Choose **Create security group**, name `scs-lab-no-inbound`, and **remove** the SSH rule the console suggests, so there are no inbound rules at all. The public IP is only for the agent's outbound connection to Systems Manager; with no inbound rule, nothing can connect in. In a fully private subnet you would use VPC endpoints for `ssm`, `ssmmessages` and `ec2messages` instead, which cost money per hour.
6. **Advanced details**:
   - **IAM instance profile**: `scs-lab-ssm-role`.
   - **Metadata accessible**: Enabled.
   - **Metadata version**: **V2 only (token required)**.
   - **Metadata response hop limit**: `1`.
7. Choose **Launch instance**.

CLI check, in CloudShell, after a minute (replace the instance ID):

```bash
aws ec2 describe-instances --instance-ids i-0123456789abcdef0 \
  --query 'Reservations[0].Instances[0].MetadataOptions' --region us-east-1
```

Expect `"HttpTokens": "required"` and `"HttpPutResponseHopLimit": 1`.

## Step 3: Open a session and test IMDSv1

1. Wait two or three minutes for the agent to register. In **Systems Manager > Fleet Manager**, the instance should appear as a managed node.
2. Open **Systems Manager > Session Manager > Start session**, select `scs-lab-private` and choose **Start session**. (You can also use **EC2 > Instances > select the instance > Connect > Session Manager > Connect**.)
3. In the shell, run:

```bash
whoami
curl -s -o /dev/null -w "%{http_code}\n" http://169.254.169.254/latest/meta-data/
```

`whoami` prints `ssm-user`, the default Session Manager user. The `curl` prints `401`: a request with no token is refused, because the instance requires IMDSv2.

## Step 4: Use a token

Still in the session:

```bash
TOKEN=$(curl -s -X PUT "http://169.254.169.254/latest/api/token" \
  -H "X-aws-ec2-metadata-token-ttl-seconds: 21600")
curl -s -H "X-aws-ec2-metadata-token: $TOKEN" \
  http://169.254.169.254/latest/meta-data/instance-id
echo
```

The output is your instance ID, starting with `i-`. The PUT request returned a session token, and the GET request with the token in a header was answered. An SSRF bug that can only make simple GET requests could not do this.

Type `exit` to end the session.

## Step 5: Log sessions to CloudWatch Logs

1. Open **CloudWatch > Logs > Log groups > Create log group**. Name: `/scs-lab/session-manager`. Create it.
2. The instance role needs permission to write there. Open **IAM > Roles > scs-lab-ssm-role > Add permissions > Create inline policy**, choose **JSON**, paste this (replace `111122223333` with your account ID), and name it `scs-lab-session-logs`:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": ["logs:CreateLogStream", "logs:PutLogEvents", "logs:DescribeLogStreams"],
      "Resource": "arn:aws:logs:us-east-1:111122223333:log-group:/scs-lab/session-manager:*"
    },
    {
      "Effect": "Allow",
      "Action": "logs:DescribeLogGroups",
      "Resource": "*"
    }
  ]
}
```

3. Open **Systems Manager > Session Manager > Preferences > Edit**. Under **CloudWatch logging**, tick **Enable**. Clear **Allow only encrypted CloudWatch log groups** (the lab log group uses default encryption, not a KMS key). Choose the log group `/scs-lab/session-manager`. Choose **Save**.
4. Start a second session on `scs-lab-private` and run a few commands, for example `whoami`, `uname -r` and `date`. Then type `exit`.
5. Open **CloudWatch > Log groups > /scs-lab/session-manager**. A log stream named after the session ID appears (it can take a minute). Open it: you'll see the commands you typed and their output, tied to your session.

CLI check:

```bash
aws logs describe-log-streams --log-group-name /scs-lab/session-manager \
  --query 'logStreams[].logStreamName' --region us-east-1
```

Expect one stream name containing your user name and a session ID.

## Check your work

- You opened a shell with no inbound rule (the security group `scs-lab-no-inbound` has none).
- The metadata call without a token failed with `401`, and the one with a token returned the instance ID.
- The second session appears in the log group `/scs-lab/session-manager`.

## Clean up

Terminate the instance, delete the log group and the IAM role and instance profile, and reset the Session Manager preferences if you changed them.

1. **EC2 > Instances**: select `scs-lab-private`, **Instance state > Terminate (delete) instance**. Or: `aws ec2 terminate-instances --instance-ids i-0123456789abcdef0 --region us-east-1`
2. After it has terminated, delete the security group `scs-lab-no-inbound` in **EC2 > Security Groups**.
3. **Systems Manager > Session Manager > Preferences > Edit**: clear **CloudWatch logging > Enable** and save.
4. **CloudWatch > Log groups**: delete `/scs-lab/session-manager`. Or: `aws logs delete-log-group --log-group-name /scs-lab/session-manager --region us-east-1`
5. **IAM > Roles**: delete `scs-lab-ssm-role`. Deleting it in the console also deletes its instance profile and inline policy. With the CLI, remove the role from the instance profile, delete the instance profile, detach the managed policy, delete the inline policy, then delete the role.
