# Lab: Launch, connect to and terminate an Amazon EC2 instance

**Goal:** launch a small Amazon EC2 instance that serves a web page using user data, open the page in your browser, read the instance's details and metrics, and terminate it.

**Where and cost:** your own AWS account, in the AWS Management Console in your browser, Region US East (N. Virginia) `us-east-1`. About 25 minutes. Use an instance type labelled **Free tier eligible**; on the free plan this is covered by your credits, and otherwise it costs a few cents for the time it runs. A public IPv4 address is also charged by the hour outside the Free Tier. Terminate the instance at the end.

**Before you start:** sign in as your admin identity and check the Region is `us-east-1`.

## 1. Choose the basics

1. Open **Amazon EC2** and choose **Launch instance**.
2. **Name**: `clf-lab-web`.
3. **Application and OS Images (Amazon Machine Image)**: choose **Amazon Linux**, and keep the default **Amazon Linux 2023 AMI** (it shows **Free tier eligible**).
4. **Instance type**: choose one marked **Free tier eligible**, such as `t3.micro` or `t2.micro`.
5. **Key pair (login)**: choose **Proceed without a key pair**. You won't use SSH.

## 2. Allow web traffic only

1. Under **Network settings**, choose **Edit**.
2. Keep the default VPC and **Auto-assign public IP**: **Enable**.
3. **Firewall (security groups)**: **Create security group**. Name: `clf-lab-web-sg`.
4. If there's an **SSH** rule, remove it.
5. Choose **Add security group rule**: Type **HTTP**, Source type **Anywhere** (`0.0.0.0/0`).

The instance will accept web requests on port 80 and nothing else from outside.

## 3. Add user data

1. Expand **Advanced details** and scroll to **User data**.
2. Paste:

```bash
#!/bin/bash
dnf install -y httpd
echo "Hello from EC2" > /var/www/html/index.html
systemctl enable --now httpd
```

User data runs once, as root, when the instance first starts: it installs the Apache web server, writes a one-line page and starts the server.

## 4. Launch and open the page

1. Choose **Launch instance**, then **View all instances**.
2. Wait until **Instance state** is **Running** and **Status check** shows **3/3 checks passed** (2 to 3 minutes). Use the refresh button.
3. Select `clf-lab-web` and copy its **Public IPv4 address** from the **Details** tab.
4. In a new browser tab, type `http://` followed by the address, for example `http://203.0.113.10`. Use `http`, not `https`.

The page says **Hello from EC2**. If it doesn't load, wait a minute for user data to finish, and check the security group has the HTTP rule.

## 5. Read the details and metrics

1. On the **Details** tab, note:
   - **Instance type** (for example `t3.micro`),
   - **AMI ID** and **AMI name**,
   - **Availability Zone** (shown on the **Networking** tab, for example `us-east-1a`).
2. Open the **Monitoring** tab and find **CPU utilization (%)**. It's low, because the instance is only serving one small page. Basic monitoring collects data every 5 minutes at no charge.

## 6. Look at the ways to connect

1. With the instance selected, choose **Connect**.
2. Read the tabs: **EC2 Instance Connect**, **Session Manager**, **SSH client** and **EC2 serial console**.
3. EC2 Instance Connect needs an inbound SSH rule (port 22). If you want to try it, add an SSH rule to `clf-lab-web-sg` with **Source type** **Custom** and the prefix list `com.amazonaws.us-east-1.ec2-instance-connect` (browser connections come from this AWS range, not from your own IP). Connect, run `curl localhost`, and then remove the rule. Otherwise, just read the options.

Session Manager connects without opening any inbound port, but needs an IAM role on the instance.

## Check your work

- Your browser shows **Hello from EC2** from the instance's public address.
- You can name the instance's type, Availability Zone and AMI.

## Clean up

1. In **Instances**, select `clf-lab-web`, choose **Instance state**, then **Terminate (delete) instance**, and confirm. Wait until the state is **Terminated**.
2. Choose **Security Groups** in the left menu, select `clf-lab-web-sg`, choose **Actions**, then **Delete security groups**, and confirm. (It can only be deleted after the instance has terminated.)

Terminating also deletes the instance's root EBS volume, so nothing keeps charging.
