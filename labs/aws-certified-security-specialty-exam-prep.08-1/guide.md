# Lab: Contain a 'compromised' EC2 instance and capture evidence

**Goal:** practise the first hour of an EC2 incident on a test instance: preserve it, isolate it with a quarantine security group, capture a tagged EBS snapshot and the instance metadata, and revoke its role's active sessions.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell, Region US East (N. Virginia) us-east-1. About 25 minutes. A t3.micro instance is covered by the free tier in many accounts; otherwise it costs a few cents for the time you run it. The snapshot of an 8 GiB volume costs very little for the short time you keep it. Check the current EC2 and EBS pricing pages, and finish the clean-up today.

**Before you start:** sign in as your admin user (not root) and check that the Region selector in the top bar shows **N. Virginia**. Nothing in this lab is really compromised; you are rehearsing the steps.

## 1. Launch the "victim" instance

1. Open **IAM > Roles > Create role**.
   - Trusted entity type: **AWS service**. Use case: **EC2**. Choose **Next**.
   - Permissions: search for and tick `AmazonSSMManagedInstanceCore`. Choose **Next**.
   - Role name: `scs-lab-victim-role`. Choose **Create role**. The console also creates an instance profile with the same name.
2. Open **EC2 > Instances > Launch instances**.
   - Name: `scs-lab-victim`.
   - Application and OS Images: **Amazon Linux 2023 AMI** (the default).
   - Instance type: `t3.micro`.
   - Key pair: **Proceed without a key pair**.
   - Network settings: choose **Edit**. Keep the default VPC. Choose **Create security group**, Security group name: `scs-lab-web`. Remove the SSH inbound rule so there are no inbound rules. (Outbound traffic is allowed by default.)
   - Advanced details > IAM instance profile: `scs-lab-victim-role`.
   - Choose **Launch instance**, then **View all instances**. Wait until the state is **Running**.

## 2. Tag and protect it

1. Select `scs-lab-victim`, open the **Tags** tab, choose **Manage tags > Add new tag**: Key `Status`, Value `Quarantined`. Add a second tag: Key `CaseId`, Value `IR-LAB-001`. Choose **Save**.
2. With the instance selected, choose **Actions > Instance settings > Change termination protection**, tick **Enable**, and **Save**.
3. Choose **Actions > Instance settings > Change stop protection**, tick **Enable**, and **Save**.

CLI fallback (open CloudShell from the icon in the top bar). The first command stores the instance ID for the rest of the lab:

```bash
ID=$(aws ec2 describe-instances \
  --filters Name=tag:Name,Values=scs-lab-victim Name=instance-state-name,Values=running \
  --query 'Reservations[0].Instances[0].InstanceId' --output text)
echo $ID
aws ec2 create-tags --resources $ID --tags Key=Status,Value=Quarantined Key=CaseId,Value=IR-LAB-001
aws ec2 modify-instance-attribute --instance-id $ID --disable-api-termination
aws ec2 modify-instance-attribute --instance-id $ID --disable-api-stop
```

`echo $ID` prints an ID such as `i-0abc1234def567890`; the other commands print nothing when they succeed. Try **Instance state > Terminate instance** in the console: it is refused because of termination protection.

## 3. Isolate it with a quarantine security group

1. Open **EC2 > Security Groups > Create security group**.
   - Security group name: `scs-lab-quarantine`. Description: `No traffic in or out`. VPC: the default VPC.
   - Inbound rules: none.
   - Outbound rules: choose **Delete** on the default "All traffic" rule so there are none.
   - Choose **Create security group**.
2. Back in **Instances**, select `scs-lab-victim`, choose **Actions > Security > Change security groups**. Remove `scs-lab-web`, add `scs-lab-quarantine`, and choose **Save**.

CLI fallback:

```bash
VPC=$(aws ec2 describe-vpcs --filters Name=is-default,Values=true --query 'Vpcs[0].VpcId' --output text)
QSG=$(aws ec2 create-security-group --group-name scs-lab-quarantine \
  --description "No traffic in or out" --vpc-id $VPC --query GroupId --output text)
aws ec2 revoke-security-group-egress --group-id $QSG \
  --ip-permissions '[{"IpProtocol":"-1","IpRanges":[{"CidrIp":"0.0.0.0/0"}]}]'
aws ec2 modify-instance-attribute --instance-id $ID --groups $QSG
```

The revoke command returns `"Return": true`. Remember from the lesson: connections already tracked by the old group may carry on. In a real incident you would add a network ACL deny on the subnet if a session was still open.

## 4. Capture evidence

1. In **Instances**, select the instance, open the **Storage** tab and choose the **Volume ID** link.
2. With the volume selected, choose **Actions > Create snapshot**.
   - Description: `IR-LAB-001 root volume of scs-lab-victim`.
   - Tags: `CaseId` = `IR-LAB-001`, `CapturedAt` = the current time (for example `2026-12-22T10:30Z`), `Analyst` = `<your-initials>`.
   - Choose **Create snapshot**.
3. In CloudShell, save the metadata and hash it:

```bash
aws ec2 describe-instances --instance-ids $ID > scs-lab-victim-metadata.json
sha256sum scs-lab-victim-metadata.json | tee scs-lab-victim-metadata.sha256
```

The second command prints a 64-character hash and the file name. In a real case, both files go to the evidence bucket and the hash goes in the chain of custody record.

CLI fallback for the snapshot:

```bash
VOL=$(aws ec2 describe-instances --instance-ids $ID \
  --query 'Reservations[0].Instances[0].BlockDeviceMappings[0].Ebs.VolumeId' --output text)
aws ec2 create-snapshot --volume-id $VOL --description "IR-LAB-001 root volume of scs-lab-victim" \
  --tag-specifications 'ResourceType=snapshot,Tags=[{Key=CaseId,Value=IR-LAB-001},{Key=Analyst,Value=lab}]'
```

The output shows a `SnapshotId` and `"State": "pending"`; it becomes `completed` after a few minutes.

## 5. Revoke the role's active sessions

1. Open **IAM > Roles > scs-lab-victim-role**.
2. Open the **Revoke sessions** tab and choose **Revoke active sessions**. Confirm.
3. Open the **Permissions** tab. A new inline policy, `AWSRevokeOlderSessions`, is listed. Open it: it denies every action (`"Action": ["*"]`) when `aws:TokenIssueTime` is earlier than the moment you revoked.

Notice what this does and doesn't do: every existing session for this role, on any instance, is now denied, but the instance can still fetch new credentials from its metadata service. In a real incident you would also remove the instance profile from the instance.

## Check your work

```bash
aws ec2 describe-instances --instance-ids $ID --query 'Reservations[0].Instances[0].SecurityGroups[].GroupName'
aws ec2 describe-snapshots --owner-ids self --filters Name=tag:CaseId,Values=IR-LAB-001 --query 'Snapshots[].[SnapshotId,State]'
aws iam list-role-policies --role-name scs-lab-victim-role
```

You are done when the instance has only the quarantine security group (`["scs-lab-quarantine"]`), a tagged snapshot exists, and the role carries the `AWSRevokeOlderSessions` inline policy.

## Clean up

The next lab doesn't use any of this, so remove it all.

1. **EC2 > Instances**, select `scs-lab-victim`: **Actions > Instance settings > Change termination protection**, untick **Enable**, Save. Do the same for **Change stop protection**.
2. **Instance state > Terminate (delete) instance**. Wait until the state is **Terminated**.
3. **EC2 > Snapshots**: select the `IR-LAB-001` snapshot, **Actions > Delete snapshot**.
4. **EC2 > Security Groups**: delete `scs-lab-quarantine` and `scs-lab-web`. The default security group stays.
5. **IAM > Roles**: select `scs-lab-victim-role` and choose **Delete**. The console also deletes its instance profile.
6. In CloudShell, remove the local files: `rm scs-lab-victim-metadata.*`.

CLI fallback for steps 1 and 2:

```bash
aws ec2 modify-instance-attribute --instance-id $ID --no-disable-api-termination
aws ec2 modify-instance-attribute --instance-id $ID --no-disable-api-stop
aws ec2 terminate-instances --instance-ids $ID
```
