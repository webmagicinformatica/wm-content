# Lab: Put a web app behind an Application Load Balancer with an Auto Scaling group

## Goal

You run a web app on two instances in two Availability Zones behind an Application Load Balancer (ALB). An Auto Scaling group keeps two healthy instances running: you terminate one by hand and watch the group replace it. Then you add a target tracking policy so the group can scale on CPU.

## Where and cost

- **Where:** your own AWS account (the Free plan works), in the AWS Management Console and AWS CloudShell in your browser.
- **Time:** about 45 minutes.
- **Cost:** an Application Load Balancer is **charged for every hour it exists** (plus a small usage charge), whether or not it serves traffic. Two `t3.micro` instances and their public IPv4 addresses are also charged by the hour outside free tier limits. On the Free plan these come out of your credits. Check the current Elastic Load Balancing and EC2 pricing pages, do the lab in one sitting and do the clean-up straight away.

## Before you start

- Sign in as your admin user in your home Region. This lab uses the **default VPC**.
- Keep `ec2-ssm-lab-role` from the previous lab. If you deleted it, create it again: **IAM > Roles > Create role**, AWS service, EC2, policy `AmazonSSMManagedInstanceCore`, name `ec2-ssm-lab-role`.

## Step 1: Create two security groups

1. Open **EC2 > Security Groups > Create security group**.
   - **Name:** `alb-sg`. **Description:** `ALB - HTTP from anywhere`. **VPC:** the default VPC.
   - Inbound: **Add rule**, **Type:** HTTP, **Source:** Anywhere-IPv4. Choose **Create security group**.
2. Create another one.
   - **Name:** `web-asg-sg`. **Description:** `Web instances - HTTP from ALB only`. **VPC:** the default VPC.
   - Inbound: **Add rule**, **Type:** HTTP, **Source:** Custom, then pick `alb-sg`. Choose **Create security group**.

The instances accept HTTP only from the load balancer, never directly from the internet.

## Step 2: Create the launch template

1. Open **EC2 > Launch Templates > Create launch template**.
2. **Launch template name:** `web-lt`. Tick **Provide guidance to help me set up a template that I can use with EC2 Auto Scaling**.
3. **Application and OS Images:** Quick Start > Amazon Linux > **Amazon Linux 2023 AMI**, 64-bit (x86).
4. **Instance type:** `t3.micro`.
5. **Key pair:** Don't include in launch template.
6. **Network settings:** **Subnet:** Don't include in launch template. **Firewall:** Select existing security group > `web-asg-sg`.
7. Expand **Advanced details**. **IAM instance profile:** `ec2-ssm-lab-role`. **Metadata version:** V2 only (token required). **User data:**

```bash
#!/bin/bash
dnf install -y httpd
TOKEN=$(curl -s -X PUT "http://169.254.169.254/latest/api/token" -H "X-aws-ec2-metadata-token-ttl-seconds: 300")
ID=$(curl -s -H "X-aws-ec2-metadata-token: $TOKEN" http://169.254.169.254/latest/meta-data/instance-id)
AZ=$(curl -s -H "X-aws-ec2-metadata-token: $TOKEN" http://169.254.169.254/latest/meta-data/placement/availability-zone)
echo "<h1>Served by $ID in $AZ</h1>" > /var/www/html/index.html
systemctl enable --now httpd
```

8. Choose **Create launch template**.

## Step 3: Create the target group and the load balancer

1. Open **EC2 > Target Groups > Create target group**.
   - **Choose a target type:** Instances. **Target group name:** `web-tg`. **Protocol : Port:** HTTP : 80. **VPC:** the default VPC.
   - **Health checks:** protocol HTTP, **Health check path:** `/`.
   - Choose **Next**, register nothing, and choose **Create target group**. The Auto Scaling group will add instances.
2. Open **EC2 > Load Balancers > Create load balancer**, and under **Application Load Balancer** choose **Create**.
   - **Load balancer name:** `web-alb`. **Scheme:** Internet-facing. **Load balancer IP address type:** IPv4.
   - **Network mapping:** VPC: the default VPC. Tick two Availability Zones, for example `ap-south-1a` and `ap-south-1b`, and keep the default subnet in each.
   - **Security groups:** remove `default` and choose `alb-sg`.
   - **Listeners and routing:** Protocol HTTP, Port 80, **Default action:** Forward to `web-tg`.
   - Choose **Create load balancer**. Its **State** changes from Provisioning to Active in a few minutes.

## Step 4: Create the Auto Scaling group

1. Open **EC2 > Auto Scaling Groups > Create Auto Scaling group**.
2. **Name:** `web-asg`. **Launch template:** `web-lt`, **Version:** Default. Choose **Next**.
3. **VPC:** the default VPC. **Availability Zones and subnets:** choose the same two subnets as the load balancer. Choose **Next**.
4. **Load balancing:** Attach to an existing load balancer > Choose from your load balancer target groups > `web-tg`.
5. **Health checks:** tick **Turn on Elastic Load Balancing health checks**. Keep the grace period of 300 seconds. Choose **Next**.
6. **Desired capacity:** 2. **Min desired capacity:** 2. **Max desired capacity:** 4. **Automatic scaling:** No scaling policies (you add one in Step 6). Choose **Next** until **Review**, then **Create Auto Scaling group**.
7. Open **Target Groups > web-tg > Targets**. After a few minutes two instances, one in each AZ, show **healthy**.

## Step 5: Test the load balancer

1. Open **Load Balancers > web-alb** and copy the **DNS name**, for example `web-alb-1234567890.ap-south-1.elb.amazonaws.com`.
2. Open it in your browser with `http://` in front. Refresh several times: the instance ID and AZ change between your two instances. (Your browser may reuse one connection; the CLI test is clearer.)

```bash
ALB=$(aws elbv2 describe-load-balancers --names web-alb --query 'LoadBalancers[0].DNSName' --output text)
for i in 1 2 3 4 5 6; do curl -s http://$ALB; echo; done
```

You see lines like `<h1>Served by i-0abc... in ap-south-1a</h1>` alternating with the other instance in `ap-south-1b`.

## Step 6: Break an instance, then add a scaling policy

1. Open **EC2 > Instances**, select one instance from the group, choose **Instance state > Terminate (delete) instance**, and confirm.
2. Open **Auto Scaling Groups > web-asg > Activity**. Within a few minutes you see an activity that launches a new instance to replace the one that stopped. **Instance management** shows two instances again; wait for the new one to be **healthy** in `web-tg`.
3. On the **Automatic scaling** tab, under **Dynamic scaling policies**, choose **Create dynamic scaling policy**.
   - **Policy type:** Target tracking scaling. **Scaling policy name:** `cpu-50`. **Metric type:** Average CPU utilization. **Target value:** `50`.
   - Choose **Create**. The group now adds instances (up to 4) when average CPU stays above 50%, and removes them (down to 2) when it falls.

## Check your work

- The ALB DNS name serves pages from two different instances in two Availability Zones.
- The **Activity** tab shows the group launched a replacement after you terminated an instance.
- `web-asg` has a target tracking policy at 50% average CPU.

## Clean up

Do this now: the load balancer is charged by the hour.

1. **Auto Scaling Groups:** select `web-asg`, choose **Actions > Delete**, type `delete` and confirm. This terminates its instances and removes the scaling policy and its alarms. Wait until **Instances** shows both as Terminated.
2. **Load Balancers:** select `web-alb`, choose **Actions > Delete load balancer**, type `confirm` and delete.
3. **Target Groups:** select `web-tg`, choose **Actions > Delete**.
4. **Launch Templates:** select `web-lt`, choose **Actions > Delete template**, type `Delete` and confirm.
5. **Security Groups:** delete `web-asg-sg` first, then `alb-sg`. If `alb-sg` refuses, wait a few minutes for the load balancer's network interfaces to be released and try again.
6. **IAM > Roles:** delete `ec2-ssm-lab-role` if you will not use it again.
7. Check that **Instances**, **Load Balancers** and **Volumes** have nothing left from this lab.
