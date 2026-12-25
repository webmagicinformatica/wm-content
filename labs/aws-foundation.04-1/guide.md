# Lab: Launch a web server on EC2 with user data and connect with Session Manager

## Goal

You launch a small Amazon Linux 2023 server that sets itself up from a user data script and serves a web page. You open a shell on it with Session Manager, with no SSH port and no key pair, read its instance ID from instance metadata using IMDSv2, and take a snapshot of its root EBS volume.

## Where and cost

- **Where:** your own AWS account (the Free plan works), in the AWS Management Console and AWS CloudShell in your browser.
- **Time:** about 30 minutes.
- **Cost:** small, and charged by the hour while things exist. A `t3.micro` or `t4g.micro` instance and an 8 GiB gp3 volume are free tier eligible. The public IPv4 address is charged per hour, and the snapshot per GB-month; on the Free plan these come out of your credits. Check the current EC2 pricing page, and do the clean-up the same day.

## Before you start

- Sign in as your admin user and choose your home Region.
- This lab uses the **default VPC**, whose subnets are public and give instances a public IPv4 address. If **VPC > Your VPCs** shows no default VPC, choose **Actions > Create default VPC**.

## Step 1: Create a role for Session Manager

1. Open **IAM > Roles > Create role**.
2. **Trusted entity type:** AWS service. **Service or use case:** EC2. **Use case:** EC2. Choose **Next**.
3. Search for `AmazonSSMManagedInstanceCore`, tick it, choose **Next**.
4. **Role name:** `ec2-ssm-lab-role`. Choose **Create role**. The console also creates an instance profile with the same name, which is what you attach to an instance.

## Step 2: Launch the instance

1. Open **EC2 > Instances > Launch instances**.
2. **Name:** `web-lab`.
3. **Application and OS Images:** Quick Start > **Amazon Linux**, then **Amazon Linux 2023 AMI** (the default). **Architecture:** 64-bit (x86) for `t3.micro`, or 64-bit (Arm) for `t4g.micro`.
4. **Instance type:** `t3.micro` (or `t4g.micro` if you chose Arm). Look for the **Free tier eligible** label.
5. **Key pair (login):** Proceed without a key pair (Not recommended). You will not need SSH.
6. **Network settings:** leave the default VPC, **Subnet:** No preference, **Auto-assign public IP:** Enable. Under **Firewall (security groups)** choose **Create security group**, then:
   - untick **Allow SSH traffic from**,
   - tick **Allow HTTP traffic from the internet**,
   - leave **Allow HTTPS traffic from the internet** unticked.
7. **Configure storage:** leave 8 GiB gp3.
8. Expand **Advanced details**:
   - **IAM instance profile:** `ec2-ssm-lab-role`.
   - **Metadata version:** V2 only (token required).
   - **User data:** paste this script.

```bash
#!/bin/bash
dnf install -y httpd
echo "<h1>Hello from $(hostname -f)</h1>" > /var/www/html/index.html
systemctl enable --now httpd
```

9. Choose **Launch instance**, then **View all instances**.

## Step 3: Open the page

1. Wait until **Instance state** is Running and **Status check** shows 3/3 checks passed.
2. Select `web-lab` and copy **Public IPv4 address** from the **Details** tab.
3. In a new browser tab, open `http://` followed by the address, for example `http://203.0.113.10`. Type `http://` yourself: the browser may try `https://`, which has no listener and times out.
4. You see "Hello from ip-172-31-...". If not, wait a minute or two for user data to finish and reload.

## Step 4: Connect with Session Manager and read metadata

1. Select `web-lab` and choose **Connect**, then the **Session Manager** tab, then **Connect**. A shell opens in a browser tab. If the button is greyed out, wait a few minutes for the SSM Agent to register and try again.
2. You are `ssm-user`, and the security group has no port 22 open. Switch to bash and ask for an IMDSv2 token, then use it:

```bash
bash
TOKEN=$(curl -s -X PUT "http://169.254.169.254/latest/api/token" -H "X-aws-ec2-metadata-token-ttl-seconds: 21600")
curl -s -H "X-aws-ec2-metadata-token: $TOKEN" http://169.254.169.254/latest/meta-data/instance-id; echo
curl -s -o /dev/null -w "%{http_code}\n" http://169.254.169.254/latest/meta-data/instance-id
```

   The second command prints your instance ID, `i-` followed by 17 characters, matching the console. The third, without a token, prints `401`: IMDSv1 is turned off, so every metadata call needs a token.
3. Type `exit` twice, or choose **Terminate** at the top right, to end the session.

## Step 5: Find the root volume and snapshot it

1. Select `web-lab` and open the **Storage** tab. **Root device name** is `/dev/xvda`. Under **Block devices**, choose the **Volume ID** link.
2. On the **Volumes** page note **Volume type** (`gp3`) and **Size** (8 GiB).
3. With the volume selected choose **Actions > Create snapshot**. **Description:** `web-lab root`. Choose **Create snapshot**.
4. Open **Elastic Block Store > Snapshots**. Your snapshot shows **Pending**, then **Completed** after a few minutes.

CLI fallback in CloudShell:

```bash
VOL_ID=$(aws ec2 describe-instances --filters Name=tag:Name,Values=web-lab Name=instance-state-name,Values=running \
  --query 'Reservations[0].Instances[0].BlockDeviceMappings[0].Ebs.VolumeId' --output text)
aws ec2 describe-volumes --volume-ids $VOL_ID --query 'Volumes[0].[VolumeType,Size]' --output text
aws ec2 create-snapshot --volume-id $VOL_ID --description "web-lab root" --query '[SnapshotId,State]' --output text
```

The second command prints `gp3 8`; the third prints a `snap-` ID and `pending`.

## Check your work

- `http://<public IP>` shows your Hello page.
- You had a Session Manager shell with no SSH rule and no key pair, and read the instance ID with an IMDSv2 token.
- **Snapshots** lists `web-lab root` as Completed.

## Clean up

The next lab reuses `ec2-ssm-lab-role`, so keep the role if you are continuing.

1. **Instances:** select `web-lab`, choose **Instance state > Terminate (delete) instance**, and confirm. The root volume is deleted with it.
2. **Snapshots:** select `web-lab root`, choose **Actions > Delete snapshot**, and confirm.
3. **Security Groups:** once the instance shows Terminated, select the group the wizard created (named like `launch-wizard-1`) and choose **Actions > Delete security groups**.
4. **Volumes:** check the list is empty (or shows only volumes you created for other reasons).
5. If you are not doing the next lab, delete `ec2-ssm-lab-role` in **IAM > Roles**.
