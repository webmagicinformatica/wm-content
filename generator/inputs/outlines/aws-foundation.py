"""The planned outline of AWS Foundation (wm-lms TRACKER OC4, old-course rebuild, 24 Dec 2026).

An old course that played YouTube videos, rebuilt the new way (owner, 24 Dec 2026: "Yeah, do it as quickly as
possible"). It keeps the old course's topic, audience (beginners heading for associate level) and section order:
cloud and account basics, IAM, VPC networking, EC2 and its storage, load balancing and Auto Scaling, S3 and
CloudFront, databases, Route 53 and global delivery, containers and serverless, messaging and events, monitoring and
auditing, security services, infrastructure as code, and costs and resilience. The page promise stays: one small app
deployed three ways (EC2, Amazon ECS on AWS Fargate, and serverless with AWS Lambda).

Every lesson is a shared AWS library lesson reused as written (each already has its rendered video, whose job names
no course and no exam: wm-lms P10-41). Only the labs (full written guides) and the quizzes are new, written in a
Claude session (no API key, owner 22 Dec) against the generator's dry-run prompts and saved with
tools/ingest_answers.py. Run once to write courses/<slug>.yaml and the lab meta files (re-running keeps keys by title):

    python3 generator/inputs/outlines/aws-foundation.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tools.curriculum.core import validate_outline  # noqa: E402
from tools.curriculum.library import save_outline  # noqa: E402

SLUG = "aws-foundation"

AWS = "your own AWS account (the Free plan works), in the AWS Management Console and AWS CloudShell in your browser"
WEB = "any web browser; no AWS account needed (the public AWS Pricing Calculator)"


def R(ref):
    """A shared library lesson reused as written: title, length and brief are the library's. It keeps its one video
    (whose job must name no course: wm-lms P10-41)."""
    meta = json.loads((ROOT / "lessons" / ref / "meta.json").read_text(encoding="utf-8"))
    brief = meta.get("brief") or {}
    item = {"ref": ref, "kind": "reuse", "title": meta["title"], "minutes": meta["minutes"],
            **{k: brief[k] for k in ("after", "covers", "show", "analogy") if k in brief}, "exam": []}
    item.setdefault("after", meta["title"])
    if not meta.get("shared"):
        # another course's own lesson, listed by its key: one lesson, many courses
        item.update(ref=None, key=ref, kind="course")
    return item


def LAB(title, after_lesson, minutes, steps, done_when, cleanup, *, where=AWS, env="console", ui="80%"):
    return {"title": title, "env": env, "where": where, "ui_share": ui, "minutes": minutes, "after_lesson": after_lesson,
            "steps": steps, "done_when": done_when, "cleanup": cleanup}


S = []

# ------------------------------------------------------------------------------------------------ 1
S.append({
    "title": "Cloud and AWS foundations",
    "lessons": [R("aws-core.03"), R("aws-core.04"), R("aws-core.01"), R("aws-security.07"), R("aws-iam.07")],
    "labs": [
        LAB("Lab: Secure a new AWS account with root MFA, an admin sign-in and a budget alert", 5, 30,
            ["Sign in as the root user, add an MFA device (a passkey or an authenticator app) under Security credentials, and confirm there are no root access keys.",
             "Open AWS Budgets and create a monthly cost budget of a small amount (for example US$5) with email alerts at 80% actual and 100% forecasted spend.",
             "Turn on IAM Identity Center in your home Region, create a user for yourself and give it the AdministratorAccess permission set on your account.",
             "Sign out of the root user, sign in through your Identity Center access portal URL, and open AWS CloudShell.",
             "In CloudShell run aws sts get-caller-identity and read which role and account you are using."],
            "Root has MFA and no access keys, a budget with two alerts exists, and you work day to day as an Identity Center user whose identity CloudShell shows as an assumed role.",
            "Keep the MFA, budget and Identity Center user: later labs use them. Nothing here costs money (the first two budgets are free)."),
    ],
    "quiz": {"focus": [
        "What makes cloud computing different from buying servers",
        "The six advantages of cloud computing",
        "Matching a scenario to IaaS, PaaS or SaaS",
        "Cloud, hybrid and on-premises deployments",
        "Regions, Availability Zones and edge locations",
        "How to choose a Region",
        "What AWS secures under the shared responsibility model",
        "What the customer secures and how the line moves with managed services",
        "Tasks that only the root user can do",
        "Why to use MFA and avoid long-term access keys",
    ]},
})

# ------------------------------------------------------------------------------------------------ 2
S.append({
    "title": "Identity and access with IAM",
    "lessons": [R("aws-iam.01"), R("aws-iam.03"), R("aws-iam.04"),
                R("aws-certified-security-specialty-exam-prep.08"), R("aws-iam.02"), R("aws-iam.06")],
    "labs": [
        LAB("Lab: Write a least-privilege IAM policy and test it with the policy simulator", 3, 30,
            ["Create an S3 bucket with a unique name and upload one small text file.",
             "Create a customer managed IAM policy that allows only s3:ListBucket on that bucket and s3:GetObject on its objects, using the visual editor, then read the JSON it made.",
             "Create an IAM role that your own account can assume and attach the policy to it.",
             "Open the IAM policy simulator, pick the role, and test s3:GetObject, s3:PutObject and s3:DeleteBucket on the bucket; read which are allowed and which are implicitly denied.",
             "Add an explicit Deny for s3:GetObject on one object prefix and test again to see that an explicit deny wins."],
            "The simulator shows GetObject allowed, PutObject and DeleteBucket implicitly denied, and GetObject on the denied prefix explicitly denied.",
            "Delete the object and the bucket, then the role and the policy."),
        LAB("Lab: Create a role and switch to it from the console and from AWS CloudShell", 4, 25,
            ["Create an IAM role named ReadOnlyLab with a trust policy for your own account and the AWS managed ReadOnlyAccess policy.",
             "Read the role's trust policy and its permissions policy and say in one sentence what each controls.",
             "Use Switch role in the console to become ReadOnlyLab; try to create an S3 bucket and read the access-denied message.",
             "Switch back. In CloudShell run aws sts assume-role for the role and export the three temporary credentials it returns.",
             "Run aws sts get-caller-identity and aws s3 ls with those credentials, and note when the credentials expire."],
            "You have used the same role from the console and from the CLI, seen a read-only action work and a write fail, and seen the temporary credentials' expiry time.",
            "Unset the exported variables (or close CloudShell), then delete the ReadOnlyLab role."),
    ],
    "quiz": {"focus": [
        "IAM users, groups and roles: which to use when",
        "Why roles and temporary credentials beat access keys",
        "Reading the parts of a policy: Effect, Action, Resource, Condition",
        "Identity-based versus resource-based policies",
        "How AWS evaluates a request: explicit deny, allow and implicit deny",
        "What a service control policy or permissions boundary does to permissions",
        "Role trust policies versus permissions policies",
        "Cross-account access and the confused deputy",
        "IAM Identity Center and permission sets for people",
        "AWS Organizations: accounts, OUs and SCPs",
    ]},
})

# ------------------------------------------------------------------------------------------------ 3
S.append({
    "title": "Networking with Amazon VPC",
    "lessons": [R("aws-net.02"), R("aws-net.03"), R("aws-net.01"), R("aws-net.04"), R("aws-net.05"), R("aws-net.06")],
    "labs": [
        LAB("Lab: Build a VPC with public and private subnets in two Availability Zones", 2, 30,
            ["Plan a 10.20.0.0/16 VPC with two public /24 subnets and two private /24 subnets, one of each per Availability Zone, and write the plan down.",
             "Use the VPC console's 'VPC and more' option with 2 Availability Zones, 2 public and 2 private subnets, NAT gateways set to None and an S3 gateway endpoint.",
             "Open the resource map and follow which route table each subnet uses.",
             "Read the public route table (0.0.0.0/0 to the internet gateway) and the private one (no internet route, an S3 prefix list route to the gateway endpoint).",
             "Explain in a note what would change if you added a NAT gateway, and why this lab leaves it out (it is charged by the hour)."],
            "Your VPC has four subnets in two Availability Zones, the public route table sends 0.0.0.0/0 to an internet gateway, and the private subnets reach S3 only through the gateway endpoint.",
            "Keep the VPC for the next lab, or delete it from the VPC console (Delete VPC removes its subnets, route tables, gateway and endpoint). A VPC with no NAT gateway costs nothing."),
        LAB("Lab: Control traffic with security groups and a network ACL", 3, 25,
            ["In the lab VPC create a security group web-sg that allows HTTP (80) from anywhere and no SSH.",
             "Create a second security group app-sg that allows port 8080 only from web-sg (a security group reference, not an IP range).",
             "Read the outbound rules of both groups and explain why return traffic needs no inbound rule (stateful).",
             "Create a network ACL for one public subnet that allows inbound 80 and ephemeral ports 1024-65535 and denies everything else, and associate it.",
             "Compare the two: which is stateful, which has numbered rules and denies, and which applies to a subnet rather than a network interface."],
            "web-sg and app-sg exist with a security-group reference between them, and a custom network ACL with numbered allow and deny rules is associated with one subnet.",
            "Associate the subnet back to the default network ACL, delete the custom ACL and both security groups, then delete the VPC if you are done with it."),
    ],
    "quiz": {"focus": [
        "CIDR blocks and how many addresses a /24 gives",
        "What makes a subnet public",
        "Route tables and the internet gateway",
        "Why a NAT gateway lives in a public subnet",
        "Security groups: stateful, allow-only, on network interfaces",
        "Network ACLs: stateless, numbered rules, on subnets",
        "Gateway endpoints versus interface endpoints",
        "VPC peering versus Transit Gateway",
        "Site-to-Site VPN versus Direct Connect",
        "Choosing connectivity for a hybrid network",
    ]},
})

# ------------------------------------------------------------------------------------------------ 4
S.append({
    "title": "Compute: EC2, storage for servers, load balancing and Auto Scaling",
    "lessons": [R("aws-compute.01"), R("aws-storage.04"), R("aws-storage.05"), R("aws-net.07"), R("aws-compute.03")],
    "labs": [
        LAB("Lab: Launch a web server on EC2 with user data and connect with Session Manager", 1, 30,
            ["Create an IAM role for EC2 with the AmazonSSMManagedInstanceCore policy.",
             "Launch a t3.micro or t4g.micro Amazon Linux 2023 instance in a public subnet with the role, no key pair, a security group allowing HTTP only, and user data that installs and starts a web server with a one-line page.",
             "Open the instance's public IPv4 address over http:// and see your page (allow a minute or two for user data to finish).",
             "Connect with Systems Manager Session Manager (no SSH port open) and run curl http://169.254.169.254 using IMDSv2 to read the instance ID from instance metadata.",
             "Find the root EBS volume, note its type and size, and take a snapshot of it."],
            "A page served by the instance opens in your browser, you have a Session Manager shell without SSH, and a snapshot of the root volume exists.",
            "Terminate the instance, delete the snapshot, and delete the security group and the role if you will not use them again. Check that no EBS volumes are left in the Volumes list."),
        LAB("Lab: Put a web app behind an Application Load Balancer with an Auto Scaling group", 5, 45,
            ["Create a launch template with Amazon Linux 2023, a small instance type, the SSM role, a security group allowing HTTP only from the load balancer's security group, and user data that serves a page showing the instance ID.",
             "Create an Application Load Balancer in two public subnets with a security group allowing HTTP from anywhere, and an empty target group with a health check on /.",
             "Create an Auto Scaling group from the launch template across two Availability Zones (desired 2, minimum 2, maximum 4) attached to the target group, with ELB health checks.",
             "Open the load balancer's DNS name and refresh to see responses from two different instances.",
             "Terminate one instance by hand and watch the group replace it; then add a target tracking policy at 50% average CPU."],
            "The load balancer's DNS name serves pages from two instances in two Availability Zones, and the group replaced an instance you terminated.",
            "Delete the Auto Scaling group (it terminates its instances), then the load balancer, the target group, the launch template and the security groups. A load balancer is charged by the hour, so do not leave it running."),
    ],
    "quiz": {"focus": [
        "Choosing an EC2 instance family for a workload",
        "AMIs and user data",
        "EBS volume types and snapshots",
        "EBS versus instance store",
        "EFS versus EBS: shared versus single-instance storage",
        "Application versus Network Load Balancer",
        "Target groups and health checks",
        "Launch templates and Auto Scaling groups",
        "Scaling policies: target tracking, step and scheduled",
        "Spreading across Availability Zones for high availability",
    ]},
})

# ------------------------------------------------------------------------------------------------ 5
S.append({
    "title": "Amazon S3 and CloudFront",
    "lessons": [R("aws-storage.01"), R("aws-storage.02"), R("aws-storage.03"), R("aws-net.09")],
    "labs": [
        LAB("Lab: Turn on S3 versioning and a lifecycle rule, and restore a deleted object", 3, 25,
            ["Create a bucket with Block Public Access on and default encryption (SSE-S3), and turn on versioning.",
             "Upload notes.txt, change it locally and upload it again, then list its versions.",
             "Delete notes.txt, turn on 'Show versions', find the delete marker and delete the marker to restore the file.",
             "Add a lifecycle rule that moves current versions to S3 Standard-IA after 30 days and expires noncurrent versions after 60 days.",
             "From CloudShell run aws s3api list-object-versions for the bucket and match the output to what the console shows."],
            "Versioning is on, you restored a deleted object by removing its delete marker, and a lifecycle rule with a transition and a noncurrent expiration exists.",
            "Empty the bucket (this deletes all versions and markers) and delete it. Storage for a few small files costs almost nothing."),
        LAB("Lab: Host a static website in a private S3 bucket behind CloudFront", 4, 35,
            ["Create a bucket with Block Public Access left on and upload index.html and a small error.html.",
             "Create a CloudFront distribution with the bucket as origin, origin access control (OAC) and the default root object index.html.",
             "Apply the bucket policy CloudFront offers, so only this distribution can read the objects.",
             "Open the distribution's domain name over HTTPS and see the page; try the S3 object URL directly and see Access Denied.",
             "Change index.html, upload it, and create an invalidation for /index.html; refresh to see the new version."],
            "The site loads over HTTPS from the CloudFront domain while the bucket itself stays private, and an invalidation showed your change.",
            "Disable the distribution, wait until it is deployed, delete it, then empty and delete the bucket."),
    ],
    "quiz": {"focus": [
        "Buckets, objects, keys and Regions",
        "Choosing an S3 storage class",
        "Block Public Access",
        "Bucket policies versus IAM policies",
        "S3 encryption options",
        "Versioning and delete markers",
        "Lifecycle rules: transitions and expirations",
        "Replication across Regions",
        "CloudFront origins, caching and invalidations",
        "Keeping an S3 origin private with origin access control",
    ]},
})

# ------------------------------------------------------------------------------------------------ 6
S.append({
    "title": "Databases",
    "lessons": [R("aws-db.01"), R("aws-db.02"), R("aws-db.03"), R("aws-db.04"), R("aws-db.05")],
    "labs": [
        LAB("Lab: Create a small Amazon RDS database, take a snapshot and restore it", 1, 40,
            ["Create an RDS for PostgreSQL database with the free-tier template (a micro instance, Single-AZ, 20 GiB), no public access, and let RDS manage the master password in Secrets Manager.",
             "Read the Connectivity tab: endpoint, port, VPC, subnet group and security group; note why the database is not public.",
             "Read the Maintenance and backups tab: automated backup retention, backup window and maintenance window.",
             "Take a manual snapshot and restore it to a new instance; compare the new endpoint with the old one.",
             "Note what Multi-AZ and a read replica would add, and what each would cost, without creating them."],
            "A private PostgreSQL database exists, you took a manual snapshot, and a restored copy came up with its own endpoint.",
            "Delete both database instances (skip the final snapshot), delete the manual snapshot, and check that the managed secret was removed. A database left running is charged by the hour."),
        LAB("Lab: Create a DynamoDB table and query it from AWS CloudShell", 3, 25,
            ["Create a table Orders in on-demand capacity mode with partition key customerId (string) and sort key orderDate (string).",
             "In CloudShell add five items with aws dynamodb put-item for two customers, with an extra status attribute.",
             "Run a Query for one customer's orders in a date range, then a Scan with a filter on status, and compare the consumed capacity of each (--return-consumed-capacity TOTAL).",
             "Add a global secondary index on status and query it.",
             "Turn on point-in-time recovery and read what it protects against."],
            "You have queried by partition and sort key, seen that a Scan reads more than a Query, and queried a global secondary index.",
            "Delete the table (its indexes go with it). On-demand tables with a few items cost almost nothing."),
    ],
    "quiz": {"focus": [
        "What RDS manages for you",
        "Multi-AZ versus read replicas",
        "Automated backups and point-in-time restore",
        "What makes Aurora different from RDS",
        "Aurora Serverless v2",
        "DynamoDB partition and sort keys",
        "On-demand versus provisioned capacity",
        "Global secondary indexes and global tables",
        "When to add ElastiCache",
        "Choosing a database for a workload",
    ]},
})

# ------------------------------------------------------------------------------------------------ 7
S.append({
    "title": "DNS and global delivery",
    "lessons": [R("aws-net.08"), R("aws-certified-solutions-architect-associate.14")],
    "labs": [
        LAB("Lab: Create a hosted zone and test routing policies in Route 53", 1, 25,
            ["Create a public hosted zone for a practice name such as lab.example.com (you do not need to own a domain for this lab) and read its NS and SOA records.",
             "Add an A record www with a simple routing policy to a documentation IP address (192.0.2.10).",
             "Add two weighted A records for app (weights 80 and 20) pointing to 192.0.2.20 and 192.0.2.21.",
             "Use the hosted zone's 'Test record' tool to query www and app several times and see the answers.",
             "Write down when you would use an alias record instead (for a load balancer or CloudFront distribution) and why aliases at the zone apex work where CNAMEs do not."],
            "The hosted zone answers for www with one address and for app with weighted answers in the Test record tool.",
            "Delete the records you added, then the hosted zone. A hosted zone deleted within 12 hours of creation is not charged."),
    ],
    "quiz": {"focus": [
        "Hosted zones: public and private",
        "Common record types: A, AAAA, CNAME, MX, TXT",
        "Alias records versus CNAME",
        "Simple and weighted routing",
        "Latency-based and geolocation routing",
        "Failover routing with health checks",
        "What CloudFront speeds up",
        "What Global Accelerator speeds up",
        "Choosing CloudFront or Global Accelerator",
        "Designing an application for users worldwide",
    ]},
})

# ------------------------------------------------------------------------------------------------ 8
S.append({
    "title": "Containers and serverless",
    "lessons": [R("aws-compute.05"), R("aws-compute.04"), R("aws-int.04")],
    "labs": [
        LAB("Lab: Run a container on Amazon ECS with AWS Fargate", 1, 35,
            ["Create an ECS cluster (Fargate only).",
             "Create a task definition for the public image public.ecr.aws/nginx/nginx:stable with 0.25 vCPU and 0.5 GB memory, port 80, and logs to CloudWatch Logs.",
             "Create a service with one task in public subnets with a public IP and a security group allowing HTTP.",
             "Open the task's public IP and see the nginx page; open the task's logs in CloudWatch.",
             "Update the service to two tasks and watch the second start; explain what Fargate manages for you compared with EC2."],
            "nginx answers from a Fargate task's public IP, the service ran two tasks, and the container logs appear in CloudWatch Logs.",
            "Update the service to 0 tasks, delete the service, then the cluster, deregister the task definition and delete the log group. Fargate tasks are charged by the second while they run."),
        LAB("Lab: Build a serverless API with AWS Lambda and an Amazon API Gateway HTTP API", 3, 30,
            ["Create a Lambda function in Python (the latest runtime offered) that returns a JSON greeting with the time and the request path.",
             "Test it in the console with a test event and read the log output and the duration billed.",
             "Create an HTTP API in API Gateway with a GET /hello route integrated with the function.",
             "Call the invoke URL with curl from CloudShell and in your browser.",
             "Change the function's code, deploy, and call the API again; then open the function's logs in CloudWatch Logs."],
            "curl to the HTTP API's /hello route returns your function's JSON, and the call appears in the function's logs.",
            "Delete the HTTP API, the function, its execution role and its log group. Within the free allowances this lab costs nothing."),
    ],
    "quiz": {"focus": [
        "What a container image and a registry are",
        "Amazon ECS versus Amazon EKS",
        "Fargate versus EC2 capacity for containers",
        "Task definitions and services",
        "How Lambda runs and is billed",
        "Lambda triggers and scaling",
        "Lambda limits and when serverless is the wrong choice",
        "REST versus HTTP APIs in API Gateway",
        "WebSocket APIs",
        "Choosing EC2, containers or Lambda for an app",
    ]},
})

# ------------------------------------------------------------------------------------------------ 9
S.append({
    "title": "Messaging and events",
    "lessons": [R("aws-int.01"), R("aws-int.02"), R("aws-int.03"), R("aws-certified-solutions-architect-associate.18")],
    "labs": [
        LAB("Lab: Fan out messages with an SNS topic, two SQS queues and a dead-letter queue", 2, 30,
            ["Create two standard SQS queues, orders-email and orders-billing, and a third queue orders-dlq.",
             "Set orders-dlq as the dead-letter queue of orders-billing with a maximum receive count of 2.",
             "Create an SNS topic orders and subscribe both queues to it (the console adds the queue access policies).",
             "Publish a message to the topic and receive it from each queue in the console; then receive the same message from orders-billing three times without deleting it and find it in orders-dlq.",
             "Add a subscription filter policy so orders-email only gets messages with the attribute type = confirmation, and test it."],
            "One published message arrived in both queues, a message that was received too many times moved to the dead-letter queue, and the filter policy kept other messages out of orders-email.",
            "Delete the subscriptions, the topic and the three queues."),
    ],
    "quiz": {"focus": [
        "Why decouple with queues",
        "Visibility timeout",
        "Dead-letter queues",
        "Standard versus FIFO queues",
        "SNS fan-out to many subscribers",
        "EventBridge rules and event patterns",
        "SNS versus EventBridge",
        "Step Functions for multi-step workflows",
        "Kinesis Data Streams versus Amazon Data Firehose",
        "Choosing queues, topics, events or streams",
    ]},
})

# ------------------------------------------------------------------------------------------------ 10
S.append({
    "title": "Monitoring, auditing and operations",
    "lessons": [R("aws-ops.03"), R("aws-security.09"), R("aws-ops.01"), R("aws-ops.12")],
    "labs": [
        LAB("Lab: Create a CloudWatch alarm with an email alert and find the change in CloudTrail", 2, 30,
            ["Create an SNS topic with an email subscription to yourself and confirm the subscription.",
             "Create a CloudWatch alarm on your account's EstimatedCharges billing metric (in US East (N. Virginia), after turning on billing alerts) or on a Lambda function's Errors metric, with the topic as its action.",
             "Use 'Set alarm state' from CloudShell (aws cloudwatch set-alarm-state) to force the alarm into ALARM and receive the email.",
             "Open CloudTrail Event history and find the SetAlarmState and PutMetricAlarm events; read who made them, from where and when.",
             "Open CloudWatch Logs Insights on a log group from an earlier lab and run a query for the latest 20 lines."],
            "You received the alarm email, found the matching API calls in CloudTrail Event history, and ran a Logs Insights query.",
            "Delete the alarm, the SNS subscription and topic. Event history is kept by CloudTrail at no charge."),
    ],
    "quiz": {"focus": [
        "CloudWatch metrics and dimensions",
        "Alarms and their actions",
        "CloudWatch Logs and Logs Insights",
        "What CloudTrail records",
        "Event history versus a trail",
        "What AWS Config records and its rules",
        "CloudTrail versus AWS Config versus CloudWatch",
        "Session Manager instead of SSH",
        "Run Command and Parameter Store",
        "Patching a fleet with Systems Manager",
    ]},
})

# ------------------------------------------------------------------------------------------------ 11
S.append({
    "title": "Security services",
    "lessons": [R("aws-security.04"), R("aws-security.05"), R("aws-certified-solutions-architect-associate.07"),
                R("aws-security.10")],
    "labs": [
        LAB("Lab: Encrypt with an AWS KMS key and keep a password in Secrets Manager", 2, 30,
            ["Create a symmetric customer managed key in AWS KMS with an alias, and read its key policy.",
             "Create an S3 bucket whose default encryption is SSE-KMS with your key, upload a file and read the object's encryption details.",
             "Store a database-style secret (username and password) in Secrets Manager encrypted with your key.",
             "From CloudShell read it with aws secretsmanager get-secret-value and parse the password with jq.",
             "Find the Decrypt and GetSecretValue events in CloudTrail Event history."],
            "An object is encrypted with your KMS key, CloudShell read the secret, and CloudTrail shows the KMS and Secrets Manager calls.",
            "Delete the secret (choose the shortest recovery window, 7 days), empty and delete the bucket, and schedule the KMS key for deletion (7 days). A key costs a small monthly fee until it is deleted."),
    ],
    "quiz": {"focus": [
        "Customer managed versus AWS managed KMS keys",
        "Key policies",
        "Envelope encryption",
        "Secrets Manager versus Parameter Store",
        "Rotating secrets",
        "DDoS protection with Shield Standard and Shield Advanced",
        "What AWS WAF filters",
        "Firewall Manager across accounts",
        "GuardDuty, Inspector and Macie: what each finds",
        "Security Hub and Detective",
    ]},
})

# ------------------------------------------------------------------------------------------------ 12
S.append({
    "title": "Infrastructure as code",
    "lessons": [R("aws-ops.04"), R("aws-dev.34"), R("cloud-fund.26")],
    "labs": [
        LAB("Lab: Deploy and update a CloudFormation stack with a change set", 1, 30,
            ["Write a small YAML template with a parameter for an environment name, an S3 bucket with versioning and tags, and an output of the bucket name.",
             "Create the stack in the CloudFormation console and read the Events, Resources and Outputs tabs.",
             "Change the template to add a lifecycle rule, create a change set, and read whether the bucket is modified or replaced before you execute it.",
             "Change the bucket's tag by hand in the S3 console, then run drift detection on the stack and read the result.",
             "Delete the stack and see the bucket go with it."],
            "You created a stack, previewed and executed a change set, detected drift from a manual change, and deleted the stack and its bucket.",
            "Delete the stack (empty the bucket first if you uploaded anything). Check that no bucket from the lab is left."),
    ],
    "quiz": {"focus": [
        "Why infrastructure as code",
        "Templates, stacks and parameters",
        "Change sets before updates",
        "Rollback and drift",
        "AWS CDK constructs and synth",
        "When to choose the CDK over raw templates",
        "Declarative versus imperative",
        "What Terraform and OpenTofu add",
        "State files and why they matter",
        "Choosing CloudFormation, the CDK or Terraform for a team",
    ]},
})

# ------------------------------------------------------------------------------------------------ 13
S.append({
    "title": "Costs, resilience and good architecture",
    "lessons": [R("aws-compute.02"), R("aws-cost.03"), R("aws-cost.01"), R("aws-core.02"), R("aws-devops.22")],
    "labs": [
        LAB("Lab: Estimate a small web app's monthly cost in the AWS Pricing Calculator", 2, 30,
            ["Open the AWS Pricing Calculator and create an estimate in a Region near you.",
             "Add two small EC2 instances On-Demand running all month, an Application Load Balancer, a small RDS for PostgreSQL database Single-AZ, 50 GB of S3 Standard and 100 GB of data transfer out.",
             "Change the EC2 instances to a 1-year Compute Savings Plan and note the difference; then make the database Multi-AZ and note that difference.",
             "Group the services into 'web' and 'data', and read which line costs the most.",
             "Export or share the estimate and write two ways to bring the total down."],
            "You have an estimate with a monthly total, the effect of a Savings Plan and of Multi-AZ, and two cost ideas written down.",
            "None: the calculator creates nothing in an account.",
            where=WEB, env="web", ui="90%"),
    ],
    "quiz": {"focus": [
        "On-Demand, Savings Plans, Reserved Instances and Spot",
        "Choosing a purchasing option for a workload",
        "What data transfer is free and what is charged",
        "Cost Explorer versus Budgets",
        "Cost allocation tags",
        "The six pillars of the Well-Architected Framework",
        "Trade-offs between pillars",
        "RTO and RPO",
        "Backup and restore, pilot light, warm standby and multi-site",
        "Choosing a disaster recovery strategy",
    ]},
})


OUTLINE = {
    "slug": SLUG,
    "title": "AWS Foundation",
    "subtitle": "AWS from your first account to associate level: identity, networking, compute, storage, databases, serverless, security and costs, with real console labs",
    "level": "beginner",
    "project": ("One small web app deployed three ways in the learner's own AWS account: on EC2 behind an Application "
                "Load Balancer with Auto Scaling, as a container on Amazon ECS with AWS Fargate, and serverless with AWS "
                "Lambda and an API Gateway HTTP API, on a secured account with MFA, a budget and least-privilege access, "
                "each cleaned up."),
    "prerequisites": [],
    "page": {
        "description": (
            "<p>Learn Amazon Web Services from your very first account to associate level. Short animated lessons explain "
            "how the cloud and AWS work, then the core services every AWS role uses: <strong>IAM</strong> users, roles "
            "and policies, <strong>Amazon VPC</strong> networking, <strong>Amazon EC2</strong> with EBS and EFS, load "
            "balancing and Auto Scaling, <strong>Amazon S3</strong> and CloudFront, Amazon RDS, Aurora, DynamoDB and "
            "ElastiCache, Route 53, containers on Amazon ECS and EKS, <strong>AWS Lambda</strong> and API Gateway, and "
            "SQS, SNS, EventBridge and Step Functions.</p><p>You then learn to run it well: CloudWatch, CloudTrail, "
            "AWS Config and Systems Manager; KMS, Secrets Manager, WAF, Shield and GuardDuty; infrastructure as code "
            "with CloudFormation, the AWS CDK and Terraform; and pricing, cost control, the Well-Architected Framework "
            "and disaster recovery. Each section ends with a 10-question quiz with explained answers, and 19 guided "
            "console labs, each with a cost note and clean-up steps, take one small app from EC2 to containers on "
            "Fargate to serverless.</p>"
        ),
        "highlights": [
            "From your first AWS account to associate-level skills, in plain English",
            "Short animated video lessons with reading notes",
            "19 guided console labs, each with a cost note and clean-up steps",
            "One small app deployed three ways: EC2, Amazon ECS on Fargate, and serverless",
            "A 10-question quiz with explained answers after every section",
            "Current AWS service names and features as of December 2026",
        ],
        "who_this_is_for": [
            "Beginners starting their cloud journey with AWS",
            "Developers, testers and IT or support staff moving to AWS",
            "Career changers aiming for cloud, DevOps or solutions architect roles",
            "Anyone preparing for an AWS associate-level certification who wants the foundations first",
        ],
        "prerequisites": [
            "Basic computer and internet skills; no cloud experience needed",
            "Helpful but not required: a little Linux command line and networking (IP addresses, ports)",
            "For the labs: your own AWS account (the Free plan works); it needs a phone number and a card for identity checks",
        ],
        "learning_outcomes": [
            "Set up and secure an AWS account with MFA, IAM Identity Center and a budget",
            "Grant least-privilege access with IAM users, roles and policies",
            "Design a VPC with public and private subnets, routes, security groups and private connectivity",
            "Run applications on EC2 with load balancing and Auto Scaling, in containers on Fargate, and on Lambda",
            "Store and serve data with S3, CloudFront, RDS, Aurora, DynamoDB and ElastiCache",
            "Connect services with SQS, SNS, EventBridge and Step Functions",
            "Monitor, audit and secure workloads with CloudWatch, CloudTrail, Config, KMS and the AWS security services",
            "Automate with infrastructure as code, estimate and control costs, and design for failure",
        ],
        "seo_title": "AWS Foundation: AWS Course for Beginners",
        "seo_description": "AWS course from your first account to associate level: IAM, VPC, EC2, S3, databases, containers, Lambda, security and costs, with 19 console labs and quizzes.",
        "tools": ["Amazon Web Services", "AWS IAM", "Amazon VPC", "Amazon EC2", "Amazon S3", "Amazon RDS",
                  "Amazon DynamoDB", "AWS Lambda", "Amazon ECS", "AWS CloudFormation"],
    },
    "sections": S,
    "notes": [
        "Old-course rebuild (wm-lms OC4, owner 24 Dec 2026). Keeps the old course's topic, audience and section order; keeps the current price.",
        "Every lesson is a shared AWS library lesson reused as written, each with its rendered video (job course_title \"\", no exam or course wording, checked 24 Dec). aws-ops.02 and aws-certified-sysops-administrator.19 were left out because their narration mentions an exam guide.",
        "Labs run in the learner's own AWS account (the Free plan, for accounts created since 15 July 2025, gives credits for up to 6 months); each has a cost note and clean-up. Charged-by-the-hour resources (NAT gateway, load balancer, RDS, KMS key) are called out.",
        "No dabeer.ai, subscribe, YouTube or free-course wording anywhere (owner rule for the old courses).",
    ],
    "source": "planned in a Claude session from the shared AWS library; labs and quizzes written in Claude sessions (no API)",
}


def main() -> int:
    errs = validate_outline(OUTLINE)
    if errs:
        print("problems:\n  " + "\n  ".join(errs))
        return 1
    save_outline(OUTLINE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
