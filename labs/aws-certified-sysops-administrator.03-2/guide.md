# Lab: Auto-restart a stopped instance with EventBridge and Systems Manager Automation

**Goal:** when one particular EC2 instance stops, an EventBridge rule emails you which instance it was and starts it again with the AWS-owned runbook `AWS-StartEC2Instance`.

**Where and cost:** your own AWS account, us-east-1, in the console. About 25 minutes. A t3.micro instance costs a few US cents per hour (it may be covered by the AWS Free Tier on newer accounts: check the current Free Tier page). EventBridge rules for AWS service events, a few Automation steps and a few SNS emails cost nothing or cents. Terminate the instance at the end.

**Before you start:** sign in as your admin identity and check the Region is **US East (N. Virginia)**.

## 1. Create the topic

1. Open **SNS > Topics > Create topic**. **Type:** Standard. **Name:** `lab-remediation`. Create it.
2. Choose **Create subscription**. **Protocol:** Email. **Endpoint:** your email address. Create it.
3. Open the confirmation email and choose **Confirm subscription**.

## 2. Launch the test instance

1. Open **EC2 > Instances > Launch instances**.
2. **Name:** `lab-autostart`. **AMI:** Amazon Linux 2023. **Instance type:** `t3.micro`. **Key pair:** Proceed without a key pair. Use the default VPC and a security group with no inbound rules.
3. Choose **Launch instance**, then copy the **instance ID** (it starts with `i-`).

You will match only this instance, so the rule can't restart anything else in the account.

## 3. Create the role the rule uses

The rule starts the runbook with this role, and because you won't pass a separate automation role, the runbook's steps run with the same permissions.

1. Open **IAM > Policies > Create policy**, choose **JSON**, and paste:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "ssm:StartAutomationExecution",
      "Resource": "arn:aws:ssm:us-east-1:*:automation-definition/AWS-StartEC2Instance:*"
    },
    {
      "Effect": "Allow",
      "Action": ["ec2:StartInstances", "ec2:DescribeInstances", "ec2:DescribeInstanceStatus"],
      "Resource": "*"
    }
  ]
}
```

2. **Policy name:** `lab-autostart-policy`. Create it.
3. Open **IAM > Roles > Create role**. **Trusted entity type:** Custom trust policy, and paste:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": { "Service": "events.amazonaws.com" },
      "Action": "sts:AssumeRole"
    }
  ]
}
```

4. Choose **Next**, tick `lab-autostart-policy`, and name the role `lab-autostart-role`. Create it.

In production you would usually pass a dedicated automation role in the runbook's `AutomationAssumeRole` parameter instead; that also needs `iam:PassRole` on the rule's role.

## 4. Create the rule

1. Open **Amazon EventBridge > Rules > Create rule**.
2. **Name:** `lab-restart-stopped`. **Event bus:** default. **Rule type:** Rule with an event pattern. Choose **Next**.
3. **Event source:** AWS events or EventBridge partner events. Under **Event pattern**, choose **Custom pattern (JSON editor)** and paste, with your instance ID:

```json
{
  "source": ["aws.ec2"],
  "detail-type": ["EC2 Instance State-change Notification"],
  "detail": {
    "state": ["stopped"],
    "instance-id": ["i-0123456789abcdef0"]
  }
}
```

4. Choose **Next**.

## 5. Add the two targets

**Target 1: the email**

1. **Target types:** AWS service. **Select a target:** SNS topic. **Topic:** `lab-remediation`.
2. Expand **Additional settings > Configure target input** and choose **Input transformer**, then **Configure input transformer**.
3. **Target input transformer**, input path:

```json
{ "instance": "$.detail.instance-id", "state": "$.detail.state" }
```

4. Template:

```text
"Instance <instance> is now <state>. Systems Manager Automation will start it again."
```

5. Choose **Confirm**. **Execution role:** leave the default (SNS targets don't need one).

**Target 2: the runbook**

1. Choose **Add another target**. **Select a target:** Systems Manager Automation. **Document:** `AWS-StartEC2Instance`.
2. **Configure automation parameter(s):** Input transformer. Input path:

```json
{ "instance": "$.detail.instance-id" }
```

3. Template:

```json
{ "InstanceId": ["<instance>"] }
```

4. **Execution role:** Use existing role, `lab-autostart-role`.
5. Choose **Next**, **Next**, and **Create rule**.

## 6. Test it

1. In **EC2**, select `lab-autostart` and choose **Instance state > Stop instance**.
2. When it reaches **Stopped**, an email arrives naming the instance.
3. Open **Systems Manager > Automation**. An execution of `AWS-StartEC2Instance` appears; open it to see its steps.
4. Back in **EC2**, the instance moves to **Pending** and then **Running**.

If nothing happens, check the rule's **Monitoring** tab: **Invocations** with **FailedInvocations** points to the role; no invocations points to the event pattern (a wrong instance ID is the usual cause).

## Check your work

- Stopping the instance produced an email that names it and says it was stopped.
- An `AWS-StartEC2Instance` execution shows **Success**, and the instance is running again.

## Clean up

Do the rule first, or terminating and stopping can trigger it again.

1. **EventBridge:** select `lab-restart-stopped`, choose **Disable**, then **Delete**.
2. **EC2:** terminate `lab-autostart`, then delete its security group (`launch-wizard-N`) once the instance is gone.
3. **SNS:** delete the topic `lab-remediation` (its subscription goes with it).
4. **IAM:** delete the role `lab-autostart-role` and the policy `lab-autostart-policy`.
