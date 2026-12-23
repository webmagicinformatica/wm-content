# Managing and governing AWS at scale: Systems Manager, Control Tower, Service Catalog, License Manager and Service Quotas

A company starts with one AWS account and five servers. Two years later it has forty accounts, hundreds of servers, a few expensive software licences, and teams who keep launching things in slightly different ways. Someone has to patch every server, set up new accounts safely, give teams approved building blocks, keep licences within limits, and make sure nobody hits an AWS limit on launch day. AWS has a management and governance service for each of those jobs.

## AWS Systems Manager: operate your servers

**AWS Systems Manager** helps you operate Amazon EC2 instances and on-premises servers at scale.

- **Patch Manager**: patch groups of servers on a schedule.
- **Run Command**: run the same command on many servers at once.
- **Session Manager**: open a shell on a server through the console or CLI, without opening SSH ports or managing SSH keys, with sessions logged.
- **Parameter Store**: store configuration values and secrets.

## AWS Control Tower: governed accounts

**AWS Control Tower** sets up and governs a secure **multi-account environment**, called a **landing zone**, built on **AWS Organizations**.

- **Controls** (also called guardrails) are rules for your accounts. **Preventive** controls stop actions, **detective** controls find resources that break a rule, and **proactive** controls check resources before they are created.
- **Account Factory** creates new accounts that follow your standards automatically.
- A dashboard shows which accounts and controls are compliant.

## AWS Service Catalog: approved products

**AWS Service Catalog** lets administrators publish **approved products**, usually AWS CloudFormation templates, in portfolios. Users can launch them themselves, within rules the administrators set, without needing broad permissions. A developer gets a pre-approved web server stack in a few clicks, and the company knows it meets its standards.

## AWS License Manager: software licences

**AWS License Manager** tracks software licences from vendors such as Microsoft, Oracle and SAP, across accounts and on premises. You define licensing rules (for example the number of cores allowed), and License Manager can **stop launches** that would break them and report on usage.

## Service Quotas: limits on resources

Every AWS account has **quotas** (limits), such as the number of instances of a type you can run in a Region. **Service Quotas** shows your quotas in one place, how close you are to them, and lets you **request increases**. You can set CloudWatch alarms for when usage approaches a quota.

## Rightsizing and scaling

- **AWS Compute Optimizer** analyses usage data and recommends better-sized EC2 instances, EBS volumes, Lambda functions and more.
- **AWS Auto Scaling** builds scaling plans for several services together, so capacity follows demand.

## The rest of the control room

The **AWS Management Console** is the home of all of these. **AWS Trusted Advisor** (best-practice checks) and the **AWS Health Dashboard** (events affecting AWS and your resources) also belong to management and governance; they are covered with AWS Support.

| Need | Service |
|---|---|
| Patch or run commands on many servers | AWS Systems Manager |
| Set up and govern many accounts | AWS Control Tower |
| Let teams launch approved stacks | AWS Service Catalog |
| Stay within software licence terms | AWS License Manager |
| See and raise AWS limits | Service Quotas |
| Right-size instances | AWS Compute Optimizer |

## Worked example

1. The platform team sets up **Control Tower**. New team accounts come from **Account Factory** with controls that, for example, keep logging turned on.
2. In each account, developers launch the approved web stack from **Service Catalog**.
3. **Systems Manager** patches every server each week, and engineers use **Session Manager** instead of SSH.
4. **License Manager** blocks a launch that would exceed the database licence cores.
5. Before a product launch, the team checks **Service Quotas** and requests an increase for the instance type it needs.

## Try it

1. In the AWS Management Console, open **Service Quotas** and choose **Amazon Elastic Compute Cloud (Amazon EC2)**. Find a quota and look at its applied value.
2. Open **Systems Manager** and look at the list of capabilities in the menu.
3. Don't request an increase or set up Control Tower; nothing was created, so there is nothing to clean up.

## Exam tips

- Patching, running commands or Session Manager on many instances points to **AWS Systems Manager**.
- Setting up a governed multi-account landing zone points to **AWS Control Tower**.
- Letting users launch only approved CloudFormation templates points to **AWS Service Catalog**.
- Tracking licences from vendors such as Microsoft or Oracle points to **AWS License Manager**; viewing and raising limits points to **Service Quotas**.

## Key terms

- **Landing zone**: a pre-configured, secure multi-account environment.
- **Control (guardrail)**: a governance rule applied to accounts in Control Tower.
- **Portfolio**: a collection of approved products in Service Catalog.
- **Quota**: a limit on how much of a resource an account can use.
- **Rightsizing**: matching resource size to actual need.
