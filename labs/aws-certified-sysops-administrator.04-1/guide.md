# Lab: Change an EBS volume from gp2 to gp3 and read its metrics

**Goal:** see a gp2 volume's size-based performance and burst balance, then change it to gp3 while it is attached and in use.

**Where and cost:** your own AWS account, us-east-1, in the console and AWS CloudShell. About 20 minutes. A t3.micro instance and a 10 GiB volume for under an hour cost a few US cents (they may be covered by the AWS Free Tier on newer accounts: check the current Free Tier page). Terminate the instance and delete the volume at the end.

**Before you start:** sign in as your admin identity and check the Region is **US East (N. Virginia)**. If you don't have a role with **AmazonSSMManagedInstanceCore** for EC2, create one called `lab-ssm-role` (**IAM > Roles > Create role**, AWS service, EC2, tick the policy).

## 1. Launch an instance with a gp2 data volume

1. Open **EC2 > Instances > Launch instances**.
2. **Name:** `lab-ebs`. **AMI:** Amazon Linux 2023. **Instance type:** `t3.micro`. **Key pair:** Proceed without a key pair. Use the default VPC and a security group with **no inbound rules**.
3. Under **Configure storage**, keep the root volume and choose **Add new volume**: **Size** `10` GiB, **Volume type** `gp2`. Under **Advanced**, set **Delete on termination** to **Yes** for the new volume.
4. **Advanced details > IAM instance profile:** `lab-ssm-role`.
5. Choose **Launch instance**.

## 2. Read the gp2 volume's performance

1. Open **EC2 > Volumes** and find the 10 GiB volume. Note **IOPS: 100**. gp2 gives 3 IOPS per GiB with a minimum of 100, and small volumes burst to 3,000 IOPS while they have credits.
2. Copy the **Volume ID**.

## 3. Put some reads on it

1. Select the instance and choose **Connect > Session Manager > Connect**.
2. Find the data volume and read it:

```bash
lsblk
sudo dd if=/dev/nvme1n1 of=/dev/null bs=1M count=3000 status=progress
```

Use the device name `lsblk` shows for the 10 GiB disk if it is different.

## 4. Look at the metrics

1. Open **CloudWatch > Metrics > All metrics > EBS > Per-Volume Metrics** and search for your volume ID.
2. Tick **VolumeReadOps** and **BurstBalance**. Set the period to **1 minute** and the range to **1h**.
3. EBS metrics for most volumes arrive every minute, so after a few minutes you see the read operations from `dd`, and `BurstBalance` (it starts at 100% and drops while the volume bursts above its baseline).

## 5. Change the volume to gp3 while it is in use

1. In **EC2 > Volumes**, select the volume and choose **Actions > Modify volume**.
2. **Volume type:** `gp3`. **IOPS:** `3000`. **Throughput:** `125`. Choose **Modify**, then confirm.
3. In CloudShell, watch the modification:

```bash
aws ec2 describe-volumes-modifications --volume-ids vol-0123456789abcdef0 \
  --query 'VolumesModifications[0].[ModificationState,Progress,TargetVolumeType,TargetIops]' --output text
```

Replace the ID with yours. The state goes **modifying**, then **optimizing**, then **completed**. During optimizing, performance is between the old and new settings; it reaches the new settings at completed. Size increases apply once optimizing starts, and the instance keeps running the whole time.

4. You can't change this volume again until this modification is completed, and at most four times in 24 hours. That's expected.

## 6. See what Compute Optimizer says

1. Open **AWS Compute Optimizer**.
2. If the account isn't opted in, the console offers **Get started**: read what it collects, and opt in only if you are happy to (it is free for the standard recommendations).
3. If you are opted in, open **EBS volumes**. A new volume has no finding yet: Compute Optimizer needs about 30 hours of metrics before it recommends anything.

## Check your work

- The data volume shows **Volume type gp3** with **3,000 IOPS** and **125 MiB/s**.
- `describe-volumes-modifications` reports **completed** (or **optimizing** if it is still finishing).
- You saw `VolumeReadOps` rise in CloudWatch while `dd` ran.

## Clean up

1. **EC2:** terminate `lab-ebs`, then delete its security group (`launch-wizard-N`) once the instance is gone.
2. **EC2 > Volumes:** check that no 10 GiB volume is left in the **available** state; delete it if it is.
3. **IAM:** delete `lab-ssm-role` if you created it for this lab and don't need it for others.
