# Lab: An Application Load Balancer with a target tracking Auto Scaling group

**Goal:** build a small, self-healing web tier: an Auto Scaling group in two Availability Zones behind an Application Load Balancer, with ELB health checks and a target tracking policy.

**Where and cost:** your own AWS account, us-east-1, in the console. About 35 minutes. Two or three t3.micro instances and an Application Load Balancer for an hour cost well under one US dollar (instances may be covered by the AWS Free Tier on newer accounts: check the current Free Tier page). A load balancer bills by the hour, so do the clean-up as soon as you finish.

**Before you start:** sign in as your admin identity and check the Region is **US East (N. Virginia)**. You'll use the **default VPC** and two of its public subnets.

## 1. Create two security groups

1. Open **EC2 > Security Groups > Create security group**.
2. **Name:** `lab-alb-sg`, **VPC:** default. **Inbound:** HTTP (80) from `0.0.0.0/0`. Create it.
3. Create another: **Name:** `lab-web-sg`, **VPC:** default. **Inbound:** HTTP (80), **Source:** Custom, `lab-alb-sg`. Create it.

The web servers accept traffic only from the load balancer, health checks included.

## 2. Create the launch template

1. Open **EC2 > Launch Templates > Create launch template**.
2. **Name:** `lab-web-lt`. Tick **Provide guidance to help me set up a template that I can use with EC2 Auto Scaling**.
3. **AMI:** Amazon Linux 2023. **Instance type:** `t3.micro`. **Key pair:** Don't include in launch template.
4. **Network settings:** don't choose a subnet; **Security groups:** `lab-web-sg`.
5. **Advanced details > User data:**

```bash
#!/bin/bash
dnf install -y httpd
TOKEN=$(curl -s -X PUT "http://169.254.169.254/latest/api/token" -H "X-aws-ec2-metadata-token-ttl-seconds: 300")
ID=$(curl -s -H "X-aws-ec2-metadata-token: $TOKEN" http://169.254.169.254/latest/meta-data/instance-id)
AZ=$(curl -s -H "X-aws-ec2-metadata-token: $TOKEN" http://169.254.169.254/latest/meta-data/placement/availability-zone)
echo "<h1>Hello from $ID in $AZ</h1>" > /var/www/html/index.html
systemctl enable --now httpd
```

6. Choose **Create launch template**.

## 3. Create the target group

1. Open **EC2 > Target Groups > Create target group**.
2. **Target type:** Instances. **Name:** `lab-web-tg`. **Protocol:** HTTP, **Port:** 80, **VPC:** default.
3. **Health checks:** HTTP, **Path** `/`. Under **Advanced health check settings**, set **Healthy threshold** `2` and **Interval** `10` seconds, so new instances turn healthy quickly.
4. Choose **Next**, don't register any targets, and choose **Create target group**.

## 4. Create the load balancer

1. Open **EC2 > Load Balancers > Create load balancer**, and choose **Application Load Balancer**.
2. **Name:** `lab-web-alb`. **Scheme:** Internet-facing. **IP address type:** IPv4.
3. **Network mapping:** default VPC; tick two Availability Zones, such as `us-east-1a` and `us-east-1b`, with their default public subnets.
4. **Security groups:** remove `default`, choose `lab-alb-sg`.
5. **Listeners:** HTTP 80, forward to `lab-web-tg`.
6. Choose **Create load balancer**. It takes a few minutes to become **Active**.

## 5. Create the Auto Scaling group

1. Open **EC2 > Auto Scaling Groups > Create Auto Scaling group**.
2. **Name:** `lab-web-asg`. **Launch template:** `lab-web-lt`, version **Default**. Choose **Next**.
3. **VPC:** default. **Availability Zones and subnets:** the same two subnets you used for the load balancer. Choose **Next**.
4. **Load balancing:** Attach to an existing load balancer, choose `lab-web-tg`.
5. **Health checks:** tick **Turn on Elastic Load Balancing health checks**. **Health check grace period:** `120` seconds. Choose **Next**.
6. **Group size:** **Desired** `2`, **Min** `1`, **Max** `4`.
7. **Automatic scaling:** Target tracking scaling policy, **Metric type** Average CPU utilization, **Target value** `50`. **Instance warmup:** `120` seconds. Choose **Next** through to **Create Auto Scaling group**.

## 6. See it working

1. Open **EC2 > Target Groups > lab-web-tg > Targets** and wait until both instances are **healthy** (a few minutes).
2. Copy the load balancer's **DNS name** from **Load Balancers** and open `http://<DNS name>` in your browser.
3. Refresh several times. The page alternates between two instance IDs in two zones.

## 7. Watch it heal

1. In **EC2 > Instances**, select one of the `lab-web-asg` instances and choose **Instance state > Terminate instance**.
2. Open **Auto Scaling Groups > lab-web-asg > Activity**. Within a minute or two there's an activity that launches a replacement to get back to the desired capacity of 2.
3. In the target group, the new instance appears, starts as **initial**, then becomes **healthy**. Refreshing the page shows its ID.

## Check your work

- The load balancer answers with two different instance IDs.
- The **Activity** tab shows a replacement launched after the instance you terminated.
- **Automatic scaling** shows the target tracking policy at 50% CPU, and CloudWatch has two alarms it created (`TargetTracking-lab-web-asg-AlarmHigh-...` and `...AlarmLow-...`).

## Clean up

1. **Auto Scaling Groups:** delete `lab-web-asg`. This terminates its instances and removes the policy's alarms. Wait until it is gone.
2. **Load Balancers:** delete `lab-web-alb`.
3. **Target Groups:** delete `lab-web-tg`.
4. **Launch Templates:** delete `lab-web-lt`.
5. **Security Groups:** delete `lab-web-sg`, then `lab-alb-sg` (once the load balancer is fully deleted).
