# Lab: Manage a server with no SSH: Systems Manager Session Manager and Run Command

**Goal:** launch an Amazon EC2 instance with **no inbound ports open and no key pair**, manage it with AWS Systems Manager: open a shell in the browser with Session Manager, run a command on it with Run Command, see its details in Fleet Manager, and find the audit trail in AWS CloudTrail.

**Where and cost:** your own AWS account, in AWS CloudShell and the AWS Management Console in your browser, Region US East (N. Virginia) `us-east-1`. About 25 minutes. Session Manager and Run Command are free for EC2 instances. The one `t3.micro` instance and its public IPv4 address are covered by your Free Tier credits, and otherwise cost a few cents for the half hour. Terminate the instance at the end.

**Before you start:** sign in as your admin identity, check the Region is `us-east-1`, and open **AWS CloudShell**. Use one CloudShell tab for the whole lab. This lab uses the default VPC.

## 1. Give the instance permission to talk to Systems Manager

The SSM Agent on the instance connects **out** to Systems Manager; it needs an IAM role that allows this.

```bash
aws iam create-role --role-name clf-lab-ssm-ec2 --assume-role-policy-document \
  '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"Service":"ec2.amazonaws.com"},"Action":"sts:AssumeRole"}]}' \
  --query Role.Arn --output text
aws iam attach-role-policy --role-name clf-lab-ssm-ec2 \
  --policy-arn arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore
aws iam create-instance-profile --instance-profile-name clf-lab-ssm-ec2 --query InstanceProfile.Arn --output text
aws iam add-role-to-instance-profile --instance-profile-name clf-lab-ssm-ec2 --role-name clf-lab-ssm-ec2
sleep 15
```

The pause gives IAM a few seconds to make the new instance profile usable by EC2.

## 2. Launch an instance with no way in

```bash
VPC=$(aws ec2 describe-vpcs --filters Name=is-default,Values=true --query 'Vpcs[0].VpcId' --output text)
SG=$(aws ec2 create-security-group --group-name clf-lab-ssm-sg --description "No inbound rules" \
  --vpc-id $VPC --query GroupId --output text)
sleep 10
INST=$(aws ec2 run-instances --image-id resolve:ssm:/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64 \
  --instance-type t3.micro --security-group-ids $SG --iam-instance-profile Name=clf-lab-ssm-ec2 \
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=clf-lab-ssm}]' \
  --query 'Instances[0].InstanceId' --output text); echo "instance: $INST"
aws ec2 describe-security-groups --group-ids $SG --query 'SecurityGroups[0].IpPermissions'
```

Check that `instance:` shows an ID such as `i-0abc...`; if it is empty, read the error above it (see Troubleshooting) and run the `INST=...` command again. The last command prints `[]`: the security group allows **no** inbound traffic. There is no key pair either. Amazon Linux 2023 has the SSM Agent installed already.

Wait until Systems Manager sees the instance (2 to 4 minutes; run it again until it prints `Online`):

```bash
aws ssm describe-instance-information --filters Key=InstanceIds,Values=$INST \
  --query 'InstanceInformationList[0].[PingStatus,PlatformName,AgentVersion]' --output text
```

## 3. Open a shell with Session Manager

1. In the console, open **AWS Systems Manager**. In the left menu, under **Node tools**, choose **Session Manager**, then **Start session**.
2. Select `clf-lab-ssm` and choose **Start session**. A terminal opens in a new browser tab.
3. Run:

```bash
whoami
cat /etc/os-release | head -2
sudo dnf check-update --security | tail -3
```

You are `ssm-user`, on Amazon Linux 2023, and can use `sudo`. No port was opened and no key was shared.

4. Choose **Terminate** at the top right to end the session.

## 4. Run a command on many servers at once with Run Command

Back in CloudShell, run a shell script on every instance with the tag `Name=clf-lab-ssm` (here, one):

```bash
CMD=$(aws ssm send-command --document-name AWS-RunShellScript \
  --targets Key=tag:Name,Values=clf-lab-ssm \
  --parameters 'commands=["uptime","df -h /","rpm -q amazon-ssm-agent"]' \
  --comment "CLF lab health check" --query Command.CommandId --output text)
sleep 5; aws ssm wait command-executed --command-id $CMD --instance-id $INST
aws ssm get-command-invocation --command-id $CMD --instance-id $INST \
  --query '[Status,StandardOutputContent]' --output text
```

You see `Success`, the uptime, the root disk use and the agent version. With tags as targets, the same command reaches ten or ten thousand instances, with rate controls and the output kept for you. In the console, open **Run Command** and then **Command history** to see the same run.

## 5. See the instance in Fleet Manager

1. In Systems Manager, under **Node tools**, choose **Fleet Manager**.
2. Choose `clf-lab-ssm` (shown by its instance ID). Open **General**: the platform, agent version and IP address. Look at **File system** too: you can browse the instance's files from the console.

## 6. Find the audit trail

1. Open **CloudTrail**, then **Event history**.
2. Filter **Event name** by `StartSession`, then by `SendCommand`. Each event shows who did it, when, and to which instance. Events can take up to 5 minutes to appear.

Compare this with SSH: no open port 22, no keys to rotate or lose, IAM decides who may connect, and every session and command is recorded.

## Check your work

- The instance's security group has no inbound rules, and you still opened a shell on it.
- Run Command returned `Success` with the uptime and disk output.
- CloudTrail shows `StartSession` and `SendCommand` events for your user.

## Clean up

```bash
aws ec2 terminate-instances --instance-ids $INST --query 'TerminatingInstances[0].CurrentState.Name' --output text
aws ec2 wait instance-terminated --instance-ids $INST
aws ec2 delete-security-group --group-id $SG
aws iam remove-role-from-instance-profile --instance-profile-name clf-lab-ssm-ec2 --role-name clf-lab-ssm-ec2
aws iam delete-instance-profile --instance-profile-name clf-lab-ssm-ec2
aws iam detach-role-policy --role-name clf-lab-ssm-ec2 --policy-arn arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore
aws iam delete-role --role-name clf-lab-ssm-ec2
```

## Troubleshooting

- **`Invalid IAM Instance Profile name` when launching**: the profile is a few seconds old; wait 15 seconds and run `run-instances` again.
- **The instance never shows `Online`**: it needs outbound internet access to reach Systems Manager. Check it got a public IPv4 address (the default VPC's subnets assign one) and that the role is attached (**EC2**, select the instance, **Security** tab).
- **Session Manager asks you to set up or shows no instances**: check the Region is `us-east-1` and wait a minute after the instance is `Online`.
- **`InvalidInstanceId` from `get-command-invocation`**: the command hasn't reached the instance yet; wait a few seconds and run it again.
