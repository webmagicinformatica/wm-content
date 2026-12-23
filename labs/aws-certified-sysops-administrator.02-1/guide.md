# Lab: CloudWatch agent memory metrics and an alarm that emails you

**Goal:** collect memory use from an EC2 instance with the CloudWatch agent, and get an email when an alarm fires.

**Where and cost:** your own AWS account, us-east-1, in the console and AWS CloudShell. About 30 minutes. A t3.micro instance costs a few US cents per hour (it may be covered by the AWS Free Tier on newer accounts: check the current Free Tier page). Custom metrics from the agent and one alarm cost cents at this scale. Terminate the instance at the end.

**Before you start:** sign in as your admin identity and check the Region is **US East (N. Virginia)**.

## 1. Create the instance role

1. Open **IAM > Roles > Create role**.
2. **Trusted entity type:** AWS service. **Use case:** EC2. Choose **Next**.
3. Search and tick **CloudWatchAgentServerPolicy** and **AmazonSSMManagedInstanceCore**. Choose **Next**.
4. **Role name:** `lab-cwagent-role`. Choose **Create role**.

## 2. Launch the instance

1. Open **EC2 > Instances > Launch instances**.
2. **Name:** `lab-cwagent`. **AMI:** Amazon Linux 2023. **Instance type:** `t3.micro` (or `t4g.micro` with the Arm AMI).
3. **Key pair:** Proceed without a key pair (you will use Session Manager).
4. **Network settings:** default VPC, a public subnet, **Auto-assign public IP: Enable**. Create a security group with **no inbound rules** (remove the SSH rule).
5. **Advanced details > IAM instance profile:** `lab-cwagent-role`.
6. Choose **Launch instance**. Wait until **Status check** shows 2/2 checks passed.

In **Systems Manager > Fleet Manager**, the instance should appear as a managed node within a few minutes.

## 3. Store the agent configuration

In CloudShell, save a configuration that collects memory use every 60 seconds:

```bash
aws ssm put-parameter --name AmazonCloudWatch-lab --type String --overwrite --value '{
  "metrics": {
    "append_dimensions": { "InstanceId": "${aws:InstanceId}" },
    "metrics_collected": {
      "mem": { "measurement": ["mem_used_percent"], "metrics_collection_interval": 60 }
    }
  }
}'
```

## 4. Install and start the agent with Run Command

1. Open **Systems Manager > Run Command > Run command**.
2. Search for **AWS-ConfigureAWSPackage**. **Action:** Install. **Name:** `AmazonCloudWatchAgent`.
3. **Targets:** Choose instances manually, tick `lab-cwagent`. Choose **Run** and wait for **Success**.
4. Run another command: **AmazonCloudWatch-ManageAgent**. **Action:** configure. **Mode:** ec2. **Optional Configuration Source:** ssm. **Optional Configuration Location:** `AmazonCloudWatch-lab`. **Optional Restart:** yes. Same target. Choose **Run** and wait for **Success**.

## 5. Find the memory metric

1. Open **CloudWatch > Metrics > All metrics**.
2. Choose the **CWAgent** namespace, then **InstanceId**, and tick `mem_used_percent` for your instance.

It can take two or three minutes to appear. If it never does, check the Run Command output for errors and that the role is attached.

## 6. Create the SNS topic and the alarm

1. Open **Amazon SNS > Topics > Create topic**. **Type:** Standard. **Name:** `lab-alerts`. Create it.
2. **Create subscription:** **Protocol:** Email, **Endpoint:** your email address. Open the email from AWS Notifications and choose **Confirm subscription**.
3. Open **CloudWatch > Alarms > Create alarm > Select metric > EC2 > Per-Instance Metrics**, and pick `CPUUtilization` for `lab-cwagent`.
4. **Statistic:** Average. **Period:** 5 minutes. The instance uses basic monitoring, which sends EC2 metrics every 5 minutes; a 1-minute period would see empty minutes between data points. (With detailed monitoring turned on, a 1-minute period works.) **Threshold:** Greater than `50`.
5. **Additional configuration:** Datapoints to alarm `1` out of `1`. **Missing data treatment:** Treat missing data as missing.
6. **Notification:** In alarm, send to `lab-alerts`. **Alarm name:** `lab-cpu-high`. Create the alarm.

## 7. Make the alarm fire

1. Select the instance in **EC2**, choose **Connect > Session Manager > Connect**.
2. Run:

```bash
timeout 600 yes > /dev/null &
timeout 600 yes > /dev/null &
```

3. Watch **CloudWatch > Alarms**. Within about ten minutes the alarm moves to **In alarm** and an email arrives. After the commands stop, it returns to **OK**.

## Check your work

- The **CWAgent** namespace shows `mem_used_percent` for the instance.
- `lab-cpu-high` shows a transition to **ALARM** in its **History** tab, and you received the notification email.

## Clean up

1. **EC2:** terminate `lab-cwagent`, then delete its security group (`launch-wizard-N`) once the instance is gone.
2. **CloudWatch:** delete the alarm `lab-cpu-high`.
3. **SNS:** delete the topic `lab-alerts` (its subscription goes with it).
4. **IAM:** delete the role `lab-cwagent-role`.
5. **Systems Manager > Parameter Store:** delete `AmazonCloudWatch-lab`.
