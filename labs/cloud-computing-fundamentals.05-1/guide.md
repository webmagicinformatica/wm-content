# Lab: Launch a small Linux virtual machine on AWS, connect from the browser and delete it

## Goal

Launch a small Amazon EC2 instance, connect to it from your browser with EC2 Instance Connect (no key file to look after), run a few commands, then see the difference between stopping and terminating it.

## Where and cost

- **Where:** your own AWS account (the Free plan works), in the AWS Management Console in your browser.
- **Time:** about 25 minutes.
- **Cost:** a small instance for half an hour costs very little and is covered by Free plan credits. It keeps costing while it runs, so finish with the clean-up. Check the instance types marked **Free tier eligible** in the launch page, because the list differs by region and account.

## Before you start

- Signed in to your AWS account with MFA, using the budget from the earlier lab.
- Every resource gets the tag `project` = `cloudfund`.

## 1. Start the launch wizard

1. In the Region menu at the top right, choose a region near you, for example **Asia Pacific (Mumbai)**.
2. Search `EC2` and open **EC2**. Select **Launch instance**.
3. **Name and tags:** Name `cloudfund-vm`. Select **Add additional tags** and add Key `project`, Value `cloudfund`.
4. **Application and OS Images:** choose **Amazon Linux** and the default **Amazon Linux 2023** image marked **Free tier eligible**.
5. **Instance type:** pick a small type marked **Free tier eligible** (for example `t3.micro` or `t2.micro`, depending on the region).
6. **Key pair (login):** choose **Proceed without a key pair**. You will connect with EC2 Instance Connect from the browser.

## 2. Allow SSH only from EC2 Instance Connect

Browser connections through EC2 Instance Connect come from an AWS address range for your region, not from your own computer. So you allow SSH from that range only.

7. Under **Network settings**, select **Edit**. Keep the default VPC and a subnet with **Auto-assign public IP: Enable**.
8. Choose **Create security group**, name `cloudfund-vm-sg`.
9. In the inbound rule for **ssh** (port 22), set **Source type: Custom** and in **Source** start typing `ec2-instance-connect`. Choose the managed prefix list named `com.amazonaws.<your-region>.ec2-instance-connect` (for example `com.amazonaws.ap-south-1.ec2-instance-connect`).
10. Do **not** use `0.0.0.0/0` (anywhere) for SSH.
11. **Configure storage:** keep the default small gp3 root volume.
12. Select **Launch instance**, then **View all instances**.

## 3. Connect and look around

13. Wait until **Instance state** is **Running** and **Status check** shows checks passed (a minute or two).
14. Select the instance, then **Connect** > **EC2 Instance Connect** tab > **Connect**. A terminal opens in a new tab.
15. Run:

```bash
uname -a
df -h
ec2-metadata --instance-type --availability-zone
```

- `uname -a` prints the Linux kernel version.
- `df -h` shows the root disk, which is an Amazon EBS volume attached over the network.
- `ec2-metadata` prints the instance type you chose and the Availability Zone it runs in.

If the connection fails, check that the security group rule uses the prefix list for the **same region** as the instance.

## 4. Stop, then terminate

16. Back on the **Instances** page, select the instance > **Instance state** > **Stop instance**. When it shows **Stopped**, open **Elastic Block Store > Volumes** in the left menu. The root volume is still there and still costs a little: a stopped VM is not a deleted VM.
17. Return to **Instances**, select the instance > **Instance state** > **Terminate (delete) instance** > **Terminate (delete)**.
18. After a minute, refresh **Volumes**. The root volume is gone, because it was set to delete on termination.

## Check your work

You connected to the VM in the browser and ran the three commands, then terminated it, and its volume is gone from the Volumes list.

## Clean up

- Make sure the instance shows **Terminated** (it disappears from the list after a while).
- In **Volumes** and **Elastic IPs**, check nothing is left with the tag `project=cloudfund`.
- Delete the security group: **Network & Security > Security Groups**, select `cloudfund-vm-sg` > **Actions** > **Delete security groups** (it can be deleted once the instance is terminated). It costs nothing, but tidy up.
