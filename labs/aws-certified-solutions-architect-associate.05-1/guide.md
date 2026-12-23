# Lab: Put an Auto Scaling group behind an Application Load Balancer

**Goal:** build a small elastic web tier: a launch template whose instances report their own ID and Availability Zone, an internet-facing Application Load Balancer, and an Auto Scaling group across two AZs that uses ELB health checks and replaces failed instances.

**Where and cost:** your own AWS account, in the EC2 console and AWS CloudShell, Region us-east-1, using the default VPC. About 30 minutes. Cost: well under US$1 if you finish within an hour. The load balancer is charged by the hour, and the instances are charged unless they are covered by your account's free tier, so do the **Clean up** section as soon as you finish.

**Before you start:** sign in as your admin identity, switch the console to **US East (N. Virginia) us-east-1**, open the **EC2** console, and open AWS CloudShell from the toolbar. Make sure the default VPC still exists (**VPC console > Your VPCs**, **Default VPC: Yes**).

## Part 1: Security groups

1. In the EC2 console choose **Network & Security > Security Groups > Create security group**. **Name:** `saa-lab-alb-sg`, **Description:** `ALB from internet`, **VPC:** the default VPC. **Inbound rules > Add rule:** **Type** HTTP, **Source** Anywhere-IPv4 (`0.0.0.0/0`). Choose **Create security group**.
2. Create a second group. **Name:** `saa-lab-web-sg`, **Description:** `Web from ALB only`, **VPC:** default. **Inbound rule:** **Type** HTTP, **Source** Custom, then choose `saa-lab-alb-sg`. Create it. The instances accept web traffic only from the load balancer.

## Part 2: Launch template

3. Choose **Instances > Launch Templates > Create launch template**. **Name:** `saa-lab-lt`. Tick **Provide guidance to help me set up a template that I can use with EC2 Auto Scaling**.
4. **Application and OS Images:** **Quick Start**, **Amazon Linux**, **Amazon Linux 2023 AMI** (64-bit x86).
5. **Instance type:** `t3.micro`. (If you choose `t4g.micro`, pick the 64-bit Arm AMI in step 4 instead.)
6. **Key pair:** **Don't include in launch template**. **Network settings > Subnet:** **Don't include in launch template**. **Security groups:** `saa-lab-web-sg`.
7. Expand **Advanced details**. **Metadata version:** **V2 only (token required)**. In **User data**, paste:

```bash
#!/bin/bash
dnf install -y httpd
TOKEN=$(curl -s -X PUT "http://169.254.169.254/latest/api/token" -H "X-aws-ec2-metadata-token-ttl-seconds: 300")
ID=$(curl -s -H "X-aws-ec2-metadata-token: $TOKEN" http://169.254.169.254/latest/meta-data/instance-id)
AZ=$(curl -s -H "X-aws-ec2-metadata-token: $TOKEN" http://169.254.169.254/latest/meta-data/placement/availability-zone)
echo "<h1>Hello from $ID in $AZ</h1>" > /var/www/html/index.html
systemctl enable --now httpd
```

8. Choose **Create launch template**.

## Part 3: Target group and load balancer

9. Choose **Load Balancing > Target Groups > Create target group**. **Target type:** **Instances**. **Name:** `saa-lab-tg`. **Protocol:** HTTP, **Port:** `80`, **VPC:** default. **Health check protocol:** HTTP, **Health check path:** `/`. Choose **Next**, register no targets, and choose **Create target group**.
10. Choose **Load Balancers > Create load balancer**, then **Application Load Balancer > Create**.
11. **Name:** `saa-lab-alb`. **Scheme:** **Internet-facing**. **Load balancer IP address type:** **IPv4**.
12. **Network mapping:** VPC default; tick **us-east-1a** and **us-east-1b** and keep their default (public) subnets.
13. **Security groups:** remove `default` and choose `saa-lab-alb-sg`.
14. **Listeners and routing:** **HTTP : 80**, **Default action:** forward to `saa-lab-tg`. Choose **Create load balancer**. Copy its **DNS name**; the **State** changes from **Provisioning** to **Active** in a few minutes.

## Part 4: Auto Scaling group

15. Choose **Auto Scaling > Auto Scaling Groups > Create Auto Scaling group**. **Name:** `saa-lab-asg`. **Launch template:** `saa-lab-lt`, **Version:** Default. Choose **Next**.
16. **VPC:** default. **Availability Zones and subnets:** the same two subnets in `us-east-1a` and `us-east-1b`. Choose **Next**.
17. **Load balancing:** **Attach to an existing load balancer**, **Choose from your load balancer target groups**, then `saa-lab-tg`.
18. **Health checks:** tick **Turn on Elastic Load Balancing health checks**. **Health check grace period:** `300` seconds. Choose **Next**.
19. **Desired capacity:** `2`. **Min desired capacity:** `2`, **Max desired capacity:** `4`. **Automatic scaling:** **No scaling policies** for now. Choose **Next** until **Review**, then **Create Auto Scaling group**.

CLI fallback for steps 15 to 19 (replace the subnet IDs and the target group ARN with yours):

```bash
aws autoscaling create-auto-scaling-group --auto-scaling-group-name saa-lab-asg \
  --launch-template LaunchTemplateName=saa-lab-lt,Version='$Default' \
  --min-size 2 --max-size 4 --desired-capacity 2 \
  --vpc-zone-identifier "subnet-aaaa1111,subnet-bbbb2222" \
  --target-group-arns arn:aws:elasticloadbalancing:us-east-1:111122223333:targetgroup/saa-lab-tg/abc123 \
  --health-check-type ELB --health-check-grace-period 300
```

## Part 5: Test, scale and heal

20. Wait until **Target Groups > saa-lab-tg > Targets** shows two targets with **Health status** **healthy** (about three minutes).
21. In CloudShell, call the load balancer several times:

```bash
ALB=saa-lab-alb-1234567890.us-east-1.elb.amazonaws.com   # your DNS name
for i in 1 2 3 4 5 6; do curl -s http://$ALB; echo; done
```

The responses alternate between two instance IDs, one in `us-east-1a` and one in `us-east-1b`. A browser on the DNS name shows the same.

22. Open `saa-lab-asg`, choose the **Automatic scaling** tab and **Create dynamic scaling policy**. **Policy type:** **Target tracking scaling**, **Metric type:** **Average CPU utilization**, **Target value:** `50`. Choose **Create**.
23. Choose **Instances**, select one of the two lab instances and choose **Instance state > Terminate instance**, then confirm.
24. In `saa-lab-asg`, open the **Activity** tab. Within a minute or two you see an entry for the terminated instance and another for **Launching a new EC2 instance**. Run the `curl` loop again after the new target is healthy: a new instance ID appears.

## Check your work

- The load balancer answers from two different instances in two AZs.
- A terminated instance is replaced automatically, as shown in the **Activity** tab.

## Clean up

Nothing here is needed by later labs, so delete it all, in this order:

1. **Auto Scaling Groups:** select `saa-lab-asg`, **Actions > Delete**, type `delete`. This terminates its instances; wait until the group disappears.
2. **Load Balancers:** select `saa-lab-alb`, **Actions > Delete load balancer**, confirm.
3. **Target Groups:** select `saa-lab-tg`, **Actions > Delete**.
4. **Launch Templates:** select `saa-lab-lt`, **Actions > Delete template**.
5. **Security Groups:** delete `saa-lab-web-sg`, then `saa-lab-alb-sg` (they are free, but tidy up).

Check **Instances** to confirm no `saa-lab` instances are still running.
