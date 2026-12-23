# AWS Trusted Advisor and AWS Health: best-practice checks, events and the Health API

A team's monthly bill keeps creeping up. Nobody remembers the three test servers left running, or the Elastic IP address no longer attached to anything. Then one morning an instance stops: AWS had scheduled it for retirement weeks earlier, and nobody saw the notice. Two AWS services would have caught both problems: **AWS Trusted Advisor**, which checks your account against best practices, and **AWS Health**, which tells you about events that affect your resources.

## AWS Trusted Advisor

**AWS Trusted Advisor** inspects your AWS environment and recommends actions in these categories:

| Category | Example checks |
|---|---|
| **Cost optimization** | Idle or low-utilisation EC2 instances, idle load balancers, unassociated Elastic IP addresses |
| **Performance** | Over-used instances, configurations that limit throughput |
| **Security** | Security groups open to the world, root user without MFA, public S3 bucket permissions, exposed access keys |
| **Fault tolerance** | Missing backups or snapshots, resources in only one Availability Zone |
| **Service limits** | Usage close to a service quota |
| **Operational excellence** | Operational best practices, such as logging and monitoring settings |

Each check shows **red** (action recommended), **yellow** (investigation recommended) or **green** (no problem detected).

### Who gets what

- **Every account** (Basic Support) gets the **core checks**, including key security and service limit checks.
- **AWS Business Support+** and higher plans get the **full set** of checks, plus programmatic access.
- **Trusted Advisor Priority**, with **AWS Enterprise Support** and **AWS Unified Operations**, gives prioritised recommendations from your AWS account team.

### Trusted Advisor for cost

Trusted Advisor gives a quick list of possible savings. For a deeper view, use it alongside **AWS Cost Explorer** (analyse spending over time) and **AWS Compute Optimizer** (rightsizing recommendations from usage data).

## AWS Health Dashboard

The **AWS Health Dashboard** has two views:

- **Service health**: the public status of AWS services in every Region. Anyone can see it, without signing in.
- **Your account health**: events that affect **your** resources, such as scheduled maintenance, an EC2 instance scheduled for retirement, or an issue in a service you use in a particular Region. It also lists past events and upcoming changes.

## The AWS Health API and Amazon EventBridge

- The **AWS Health API** lets programs read health events. It is available with **AWS Business Support+** and higher plans.
- AWS Health also sends events to **Amazon EventBridge**. An EventBridge rule can match a health event and send it to a target, for example an Amazon SNS topic that emails the team, or a Lambda function that takes action automatically.

## Trusted Advisor vs AWS Health

| | AWS Trusted Advisor | AWS Health |
|---|---|---|
| Question it answers | Is my account set up well? | Is something happening at AWS that affects me? |
| Source | Checks of your configuration and usage | Events from AWS |
| Example | Idle instance costing money | Instance scheduled for retirement |

## Worked example

1. The team opens **Trusted Advisor** and finds red cost checks: three idle test instances and an unassociated Elastic IP address. They stop the instances and release the address.
2. A security check shows a security group open to the world on a database port. They restrict it.
3. In **your account health** they see a scheduled retirement event for an instance. They stop and start it before the date so it moves to healthy hardware.
4. To avoid missing the next one, they create an **EventBridge** rule for AWS Health events that sends an email through Amazon SNS.

## Try it

1. Open **Trusted Advisor** in the AWS Management Console and choose **Recommendations**. Note how many checks are red, yellow and green in each category you can see.
2. Open the **AWS Health Dashboard** and look at **Your account health**, then the **Service health** view.
3. Nothing was created, so there is nothing to clean up.

## Exam tips

- Recommendations for cost, performance, security, fault tolerance and service limits point to **AWS Trusted Advisor**.
- Core checks are free for every account; the full set needs **Business Support+** or higher.
- Events that affect your own resources, such as scheduled maintenance, appear in **your account health** on the **AWS Health Dashboard**.
- Automating responses to health events uses **Amazon EventBridge**.

## Key terms

- **Check**: one Trusted Advisor test of your account against a best practice.
- **Unassociated Elastic IP address**: a reserved public IPv4 address not attached to a running resource. It is still charged by the hour (as all public IPv4 addresses are) while doing nothing.
- **Health event**: a notice from AWS about something affecting services or your resources.
- **Scheduled retirement**: AWS plans to stop an instance on failing hardware.
- **EventBridge rule**: a rule that matches events and sends them to a target.
