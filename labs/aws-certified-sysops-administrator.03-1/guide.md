# Lab: Session Manager and Run Command on a managed instance

**Goal:** manage an EC2 instance with Systems Manager and no open inbound ports: a shell through Session Manager, a command on tagged instances through Run Command, and a secret in Parameter Store.

**Where and cost:** your own AWS account, us-east-1, in the console and AWS CloudShell. About 25 minutes. A t3.micro instance costs a few US cents per hour (it may be covered by the AWS Free Tier on newer accounts: check the current Free Tier page). Session Manager, Run Command and standard Parameter Store parameters have no extra charge at this scale. Terminate the instance at the end.

**Before you start:** sign in as your admin identity and check the Region is **US East (N. Virginia)**.

## 1. Create the instance role

1. Open **IAM > Roles > Create role**.
2. **Trusted entity type:** AWS service. **Use case:** EC2. Choose **Next**.
3. Search and tick **AmazonSSMManagedInstanceCore**. Choose **Next**.
4. **Role name:** `lab-ssm-role`. Choose **Create role**.

This one policy is what lets the SSM Agent on the instance register with Systems Manager and receive sessions and commands.

## 2. Launch the instance with no way in

1. Open **EC2 > Instances > Launch instances**.
2. **Name:** `lab-ssm`. **AMI:** Amazon Linux 2023 (the SSM Agent is already installed). **Instance type:** `t3.micro`.
3. **Key pair:** Proceed without a key pair.
4. **Network settings:** default VPC, a public subnet, **Auto-assign public IP: Enable**. Choose **Create security group**, and remove the SSH rule so it has **no inbound rules**.
5. **Advanced details > IAM instance profile:** `lab-ssm-role`.
6. Under **Tags** (or after launch, in the **Tags** tab), add the tag **Key** `Patch`, **Value** `lab`.
7. Choose **Launch instance**.

The instance needs outbound HTTPS to the Systems Manager endpoints. A public IP in the default VPC gives it that; in a private subnet you would use a NAT gateway or VPC endpoints for `ssm`, `ssmmessages` and `ec2messages`.

## 3. Confirm it is a managed node

1. Open **Systems Manager > Fleet Manager**.
2. Within a few minutes, `lab-ssm` appears with **SSM Agent ping status: Online**.

If it doesn't appear after 10 minutes, check the instance profile is attached and the instance has outbound internet access. Reboot it after fixing the role.

## 4. Open a shell with Session Manager

1. Select the node in Fleet Manager, choose **Node actions > Connect > Start terminal session** (or **EC2 > Connect > Session Manager > Connect**).
2. Run:

```bash
whoami
sudo dnf check-update | head
```

You are `ssm-user`, connected with no inbound port and no key pair. Choose **Terminate** to end the session.

## 5. Run a command on tagged instances

1. Open **Systems Manager > Run Command > Run command**.
2. Search for and select the document **AWS-RunShellScript**.
3. **Commands:**

```bash
uptime
hostname
```

4. **Target selection:** Specify instance tags. **Tag key** `Patch`, **Tag value** `lab`, choose **Add**.
5. **Output options:** clear **Enable an S3 bucket** (the output stays in the console).
6. Choose **Run**.
7. When **Overall status** is **Success**, select the instance ID and choose **View output**.

Targeting by tag means a new instance with the same tag is included the next time, with no list to update.

## 6. Store and read a secret in Parameter Store

1. Open **AWS CloudShell** from the console toolbar.
2. Create a SecureString parameter, encrypted with the AWS managed key `alias/aws/ssm`:

```bash
aws ssm put-parameter --name /lab/db/password --type SecureString --value 'Lab-Only-Example-1'
```

3. Read it back, first encrypted and then decrypted:

```bash
aws ssm get-parameter --name /lab/db/password --query Parameter.Value --output text
aws ssm get-parameter --name /lab/db/password --with-decryption --query Parameter.Value --output text
```

The first command prints ciphertext; the second prints `Lab-Only-Example-1`. Reading the plain value needs both `ssm:GetParameter` and permission to decrypt with the KMS key.

## Check your work

- Fleet Manager lists `lab-ssm` as **Online**, and the instance's security group has no inbound rules.
- You opened a Session Manager shell and saw `ssm-user`.
- The Run Command shows **Success** for the tagged instance, with the uptime in its output.
- `get-parameter --with-decryption` returned the value you stored.

## Clean up

1. **EC2:** terminate `lab-ssm`, then delete its security group once the instance is gone.
2. **CloudShell:** delete the parameter:

```bash
aws ssm delete-parameter --name /lab/db/password
```

3. **IAM:** delete the role `lab-ssm-role`.
