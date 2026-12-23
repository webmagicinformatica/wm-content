"""The planned outline of AWS Certified Cloud Practitioner (CLF-C02) Exam Prep (wm-lms CB29-03).

Planned in a Claude session from the official CLF-C02 exam guide (generator/inputs/exam-guides/<slug>.md, version 1.3,
read 23 Dec 2026) and the current AWS documentation. The owner chose (22 Dec) to have the content written in Claude Code
sessions, not by the paid API. The course replaces the old Coming-soon course of the same slug (owner, 23 Dec: rebuild
this one, retire the short prep course aws-cloud-practitioner-clf-c02-prep). Run once to write courses/<slug>.yaml and
the lesson and lab meta files (re-running keeps keys by title; written work is never retitled):

    python3 generator/inputs/outlines/aws-certified-cloud-practitioner.py

New shared lessons are registered in generator/inputs/aws-associate-shared.md ("Planned by CB29"): aws-core.03-.14,
aws-security.07-.11, aws-iam.07, aws-compute.06, aws-db.05, aws-storage.07, aws-apps.01-.02, aws-ops.18-.19 and
aws-cost.02-.04. Everything else is reused as written (one lesson, one video, many courses).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tools.curriculum.core import validate_outline  # noqa: E402
from tools.curriculum.library import save_outline  # noqa: E402

SLUG = "aws-certified-cloud-practitioner"
SAA = "aws-certified-solutions-architect-associate"

CONSOLE = "your own AWS account: the AWS Management Console in your browser, Region US East (N. Virginia) us-east-1"


def L(title, minutes, after, covers, show, exam, *, kind="course", ref=None, analogy=""):
    item = {"ref": ref, "kind": kind, "title": title, "minutes": minutes, "after": after, "covers": covers, "show": show, "exam": exam}
    if analogy:
        item["analogy"] = analogy
    return item


def N(ref, title, minutes, after, covers, show, exam, analogy=""):
    """A new shared library lesson: written course-neutral (no course or exam framing in the script) so other AWS
    courses can reuse it; exam traps go in the reading text's "Exam tips"."""
    return L(title, minutes, after, covers, show, exam, kind="new", ref=ref, analogy=analogy)


def R(ref, title, exam=()):
    """A library lesson reused as written: its title, length and brief are the library's; only the exam tags are this
    course's. It keeps its one existing video (which names no course: wm-lms P10-41)."""
    meta = json.loads((ROOT / "lessons" / ref / "meta.json").read_text(encoding="utf-8"))
    assert meta["title"] == title, (ref, meta["title"])
    brief = meta.get("brief") or {}
    item = {"ref": ref, "kind": "reuse", "title": meta["title"], "minutes": meta["minutes"],
            **{k: brief[k] for k in ("after", "covers", "show", "analogy") if k in brief}, "exam": list(exam)}
    item.setdefault("after", meta["title"])
    if not meta.get("shared"):
        # another course's own lesson (Solutions Architect - Associate), listed by its key: one lesson, many courses
        item.update(ref=None, key=ref, kind="course")
    return item


def LAB(title, after_lesson, minutes, steps, done_when, cleanup, *, where=CONSOLE, ui="70%", env="console"):
    return {"title": title, "env": env, "where": where, "ui_share": ui, "minutes": minutes, "after_lesson": after_lesson,
            "steps": steps, "done_when": done_when, "cleanup": cleanup}


S = []

# ------------------------------------------------------------------------------------------------ 1
S.append({
    "title": "Start here: the CLF-C02 exam and a safe AWS account",
    "lessons": [
        L("The CLF-C02 exam: four domains, 65 questions, 90 minutes", 5,
          "Explain how the AWS Certified Cloud Practitioner exam is delivered, scored and weighted, what it does not test, and how the course sections map to its domains.",
          ["who the exam is for: anyone who needs overall knowledge of the AWS Cloud, technical or not, with up to six months of exposure to AWS",
           "format: 65 questions (50 scored, 15 unscored and unmarked), 90 minutes, multiple choice (one of four) and multiple response (two or more of five or more; all must be right to score)",
           "scaled score 100-1,000 with 700 to pass, compensatory scoring (no pass needed per domain), no penalty for guessing",
           "the four domains and weights: Cloud Concepts 24%, Security and Compliance 30%, Cloud Technology and Services 34%, Billing, Pricing, and Support 12%",
           "out of scope: coding, designing architectures, troubleshooting, implementation, load and performance testing; questions ask what a service is and when to use it",
           "the guide is version 1.3 (29 Oct 2026) and lists in-scope services; AWS posts changes about a month before they reach the exam",
           "fee (US$100 at the time of writing), Pearson VUE test centre or online, valid 3 years; check the official certification page",
           "how sections, labs, quizzes and the two full practice exams map to the domains"],
          "the four domains as a bar chart of weights, a 'not tested' card (coding, architecture design, troubleshooting), then the course path with each section lighting up its domain.",
          ["D1", "D2", "D3", "D4"]),
        R("core-exam.02", "Reading an exam guide: domains, weights and objectives"),
        R("core-exam.03", "A 30-day study plan that works"),
        R(f"{SAA}.02", "A safe AWS account for the labs: root MFA, an admin user, a budget and CloudShell", ["D2", "D4"]),
        R("aws-iam.01", "IAM building blocks: the root user, IAM users, groups and roles", ["D2"]),
    ],
    "labs": [
        LAB("Lab: Make your AWS account safe for learning", 4, 20,
            ["Sign in as the root user once, open Security credentials and assign an MFA device (an authenticator app or a passkey) to the root user.",
             "Open IAM Identity Center (or IAM if you prefer) and create an admin identity for daily work; sign out of root and sign back in as that identity.",
             "Open Billing and Cost Management, then Budgets, and create a monthly cost budget of a small amount (for example US$10) with email alerts at 80% of actual and 100% of forecast spend.",
             "In the console's top bar, switch the Region to US East (N. Virginia) us-east-1 and note which services in the Services menu are global (IAM, Route 53, CloudFront).",
             "Open AWS CloudShell from the top bar and run aws sts get-caller-identity; confirm the ARN is not the root user.",
             "Open the Free Tier page in Billing and Cost Management and note which plan your account is on and what it covers."],
            "The root user shows an assigned MFA device, you work as a non-root admin, a budget with two alerts exists, and get-caller-identity shows a non-root ARN.",
            "Nothing to delete: keep the budget and the admin identity for the rest of the course. These steps are free."),
    ],
    "quiz": {"focus": [
        "How many CLF-C02 questions are scored",
        "The passing scaled score",
        "Which domain carries the most weight",
        "How multiple response questions are scored",
        "What compensatory scoring means for study planning",
        "A task the guide puts out of scope",
        "Why the root user should not be used day to day",
        "Why a budget alert is not a spending cap",
        "IAM users, groups and roles: which gives temporary credentials",
        "Where to check the current exam facts",
    ]},
})

# ------------------------------------------------------------------------------------------------ 2
S.append({
    "title": "Cloud concepts: the value of AWS and the Well-Architected Framework",
    "lessons": [
        N("aws-core.03", "What cloud computing is: on-demand resources, pay-as-you-go and the six advantages of the cloud", 6,
          "Explain what cloud computing is and the value proposition of the AWS Cloud, using the six advantages of cloud computing.",
          ["cloud computing: on-demand delivery of IT resources over the internet with pay-as-you-go pricing, instead of buying and running your own data centres and servers",
           "the six advantages: trade fixed expense (capital) for variable expense; benefit from massive economies of scale; stop guessing capacity; increase speed and agility; stop spending money running and maintaining data centres; go global in minutes",
           "speed of deployment: resources in minutes instead of weeks of procurement; experiments become cheap",
           "global reach: deploy to Regions around the world close to customers",
           "what AWS manages for you and what you still own (a first look at shared responsibility)",
           "a worked example: a shop that buys servers for its peak sale day vs renting capacity for that day only"],
          "a company's server room with a purchase order and a six-week wait on one side, and an AWS console creating a server in minutes on the other; then the six advantages appearing one by one as cards.",
          ["D1"],
          analogy="Owning servers is like owning a car you drive twice a year; the cloud is like taking a taxi: you pay for the trips you take."),
        N("aws-core.04", "Cloud models: IaaS, PaaS and SaaS, and cloud, hybrid and on-premises deployments", 6,
          "Tell infrastructure, platform and software as a service apart, and identify cloud, hybrid and on-premises deployment models with AWS examples.",
          ["infrastructure as a service (IaaS): you get virtual servers, storage and networks and manage the operating system and up (Amazon EC2, Amazon VPC, Amazon EBS)",
           "platform as a service (PaaS): you bring code or data, the provider runs the platform (AWS Elastic Beanstalk, Amazon RDS, AWS Lambda as serverless)",
           "software as a service (SaaS): a finished application you use (Amazon WorkSpaces, Amazon Connect, and products sold in AWS Marketplace)",
           "how responsibility moves with the model: the more managed the service, the less you operate",
           "deployment models: cloud (all-in, cloud-native), hybrid (connected to on-premises with AWS Direct Connect or AWS VPN, or AWS Outposts in your own data centre) and on-premises (private cloud)",
           "why many companies run hybrid for years during migration, for latency to local systems or for regulation"],
          "a stack of layers (data, application, runtime, operating system, virtualisation, hardware) shaded to show who manages each layer in IaaS, PaaS and SaaS; then three buildings for cloud, hybrid and on-premises joined by a link.",
          ["D1", "D3"],
          analogy="IaaS is renting a kitchen, PaaS is ordering a meal kit, SaaS is eating at a restaurant."),
        N("aws-core.05", "High availability, scalability, elasticity and agility on AWS", 6,
          "Explain high availability, fault tolerance, scalability, elasticity and agility, and recognise which AWS features deliver each.",
          ["high availability: the system keeps serving when a component fails, usually by running in more than one Availability Zone behind a load balancer",
           "fault tolerance vs high availability: no interruption at all vs a short recovery; durability (data not lost) vs availability (data reachable)",
           "scalability: handling more load by scaling up (bigger instance) or scaling out (more instances)",
           "elasticity: scaling out and back in automatically with demand, so you pay only for what you use (Amazon EC2 Auto Scaling, AWS Lambda, Amazon DynamoDB on-demand)",
           "agility: trying ideas quickly and cheaply, failing fast, and releasing more often",
           "how exam wording maps to each: 'unpredictable traffic' means elasticity, 'survive the loss of a data centre' means multiple Availability Zones, 'experiment quickly' means agility"],
          "a traffic graph with spikes, a fixed capacity line wasting money above the curve and failing below it, then an elastic line that follows the curve; then two Availability Zones with one failing while traffic carries on.",
          ["D1", "D3"],
          analogy="Elasticity is a restaurant that can add tables when a crowd arrives and fold them away when it leaves."),
        R("aws-core.01", "AWS global infrastructure: Regions, Availability Zones and edge locations", ["D1", "D3"]),
        R("aws-core.02", "The AWS Well-Architected Framework: six pillars and the trade-offs between them", ["D1"]),
        N("aws-core.06", "Designing for the cloud: design for failure, loose coupling, automation and managed services", 6,
          "Recognise the core design principles of the AWS Cloud and match each to the Well-Architected pillar it supports.",
          ["design for failure: assume anything can fail; run in multiple Availability Zones and remove single points of failure (reliability)",
           "loose coupling: components talk through queues, topics and events so one failure does not cascade (Amazon SQS, Amazon SNS, Amazon EventBridge)",
           "automation and infrastructure as code: make changes repeatable and reversible (AWS CloudFormation) (operational excellence)",
           "use managed and serverless services to stop undifferentiated heavy lifting (performance efficiency, cost optimization)",
           "scale horizontally and think parallel; treat servers as disposable, not as pets",
           "security at every layer and least privilege (security); match supply to demand and maximise utilisation (cost optimization, sustainability)",
           "the AWS Well-Architected Tool and lenses give a structured review against these principles"],
          "a single big server with a red 'single point of failure' badge turning into small servers in two Availability Zones behind a load balancer, with a queue in the middle and a CloudFormation template building it all.",
          ["D1"],
          analogy="Treat servers like cattle, not pets: if one is ill, you replace it rather than nurse it."),
    ],
    "labs": [
        LAB("Lab: Review a workload with the AWS Well-Architected Tool", 5, 20,
            ["Open the AWS Well-Architected Tool and choose Define workload: name it clf-lab-shop, environment pre-production, Region us-east-1, and add the AWS Well-Architected Framework lens.",
             "Start reviewing and answer the first two Operational Excellence questions honestly for an imagined small web shop; read the 'helpful resources' for one choice.",
             "Answer the first Reliability question about how you manage service quotas and constraints.",
             "Open the improvement plan and note the high-risk issues the tool lists and which pillar each belongs to.",
             "Save a milestone named first-review and compare the risk counts per pillar on the workload's overview page.",
             "Note one trade-off between two pillars (for example reliability vs cost) that the review made you think about."],
            "The workload shows answered questions, an improvement plan with at least one risk listed, and a saved milestone.",
            "Delete the workload clf-lab-shop in the Well-Architected Tool. The tool is free."),
    ],
    "quiz": {"focus": [
        "The six advantages of cloud computing",
        "Trading fixed expense for variable expense",
        "Which cloud model a managed database belongs to",
        "Hybrid deployment and what connects it",
        "Elasticity vs scalability",
        "High availability with multiple Availability Zones",
        "Regions, Availability Zones and edge locations",
        "The six Well-Architected pillars",
        "Which pillar a design principle serves",
        "What the Well-Architected Tool does",
    ]},
})

# ------------------------------------------------------------------------------------------------ 3
S.append({
    "title": "Moving to AWS: cloud adoption, migration and cloud economics",
    "lessons": [
        N("aws-core.07", "The AWS Cloud Adoption Framework (AWS CAF): perspectives, capabilities and business outcomes", 6,
          "Describe the AWS Cloud Adoption Framework: its six perspectives, its transformation domains and phases, and the business outcomes it targets.",
          ["what AWS CAF is: guidance, from AWS experience, for planning a cloud transformation so it delivers business value",
           "business outcomes the guide names: reduced business risk, improved environmental, social and governance (ESG) performance, increased revenue and increased operational efficiency",
           "the six perspectives and their owners: Business, People, Governance (business capabilities) and Platform, Security, Operations (technical capabilities)",
           "examples of capabilities in each perspective: portfolio and data monetisation (Business), culture and training (People), cloud financial management and risk (Governance), architecture and engineering (Platform), identity and threat detection (Security), observability and incident management (Operations)",
           "transformation domains: technology, process, organisation and product",
           "the four phases: envision, align, launch, scale, done in small iterations"],
          "a hexagon of six perspectives, three business ones on the left and three technical ones on the right, feeding four outcome arrows (risk, ESG, revenue, efficiency), with the four phases as a loop underneath.",
          ["D1"],
          analogy="AWS CAF is a moving checklist: not just packing the boxes (technology), but also changing the address, training the family and budgeting for the new home."),
        N("aws-core.08", "Migrating to AWS: the 7 Rs and the AWS migration services", 7,
          "Pick a migration strategy for a workload from the 7 Rs and name the AWS service that helps at each step: discover, plan, move applications and move databases.",
          ["the 7 Rs: retire, retain, rehost (lift and shift), relocate (for example VMware Cloud on AWS), replatform (lift, tinker and shift), repurchase (move to SaaS) and refactor or re-architect (cloud-native)",
           "what drives the choice: speed, cost, risk, skills, licensing and the benefit you want",
           "discover and plan: AWS Application Discovery Service collects server inventory and dependencies; Migration Evaluator builds a business case; AWS Migration Hub tracks progress",
           "move servers: AWS Application Migration Service (rehost with continuous block-level replication and a short cutover)",
           "move databases: AWS Database Migration Service (AWS DMS) with ongoing replication to keep source and target in sync, and the AWS Schema Conversion Tool (AWS SCT) for heterogeneous moves such as Oracle to Amazon Aurora PostgreSQL",
           "database replication lets the old system keep working until cutover; moving large data offline or online is covered with the storage services",
           "resources: AWS Prescriptive Guidance migration patterns and AWS Partners"],
          "seven cards for the 7 Rs sorted from least to most change, then a migration timeline: Discovery Service and Migration Evaluator, then Application Migration Service and DMS arrows from a data centre to AWS, with Migration Hub tracking above.",
          ["D1", "D3"],
          analogy="Rehosting is moving house with all your furniture; refactoring is building a new house designed for how you live now."),
        N("aws-core.09", "Cloud economics: fixed vs variable costs, total cost of ownership, licensing and rightsizing", 7,
          "Explain the economics of the cloud: fixed vs variable costs, what on-premises really costs, licensing choices, rightsizing, automation and economies of scale.",
          ["fixed costs (capital expense: buying servers, buildings, cooling, years of depreciation) vs variable costs (operating expense: pay for what you use)",
           "the hidden costs of on-premises: power, cooling, space, hardware refresh, staff time, over-provisioning for peaks, and idle capacity",
           "total cost of ownership (TCO): compare everything, not only server prices; Migration Evaluator builds the case",
           "licensing: Bring Your Own License (BYOL, often needing Dedicated Hosts) vs license-included instances and services; AWS License Manager tracks licences",
           "rightsizing: match instance type and size to measured use, with AWS Compute Optimizer and AWS Cost Explorer recommendations",
           "automation saves money: stop development resources at night, scale with demand, rebuild instead of repair",
           "economies of scale: AWS's size lowers prices, passed on as price reductions over time"],
          "a balance scale: on one side a server purchase invoice, power, cooling, staff and idle racks; on the other a monthly usage bill that rises and falls with demand; then an oversized instance shrinking to fit a usage line.",
          ["D1", "D4"],
          analogy="Rightsizing is buying shoes that fit: a size too big costs the same every day and doesn't help you walk faster."),
    ],
    "quiz": {"focus": [
        "A business outcome named in AWS CAF",
        "Which AWS CAF perspective covers a given capability",
        "Rehost vs replatform vs refactor",
        "Repurchase and retire",
        "Which service moves a database with ongoing replication",
        "When the Schema Conversion Tool is needed",
        "Which service discovers on-premises servers and dependencies",
        "Fixed vs variable costs",
        "BYOL vs license-included",
        "What rightsizing means",
    ]},
})

# ------------------------------------------------------------------------------------------------ 4
S.append({
    "title": "Shared responsibility, compliance and governance",
    "lessons": [
        N("aws-security.07", "The AWS shared responsibility model: security of the cloud, security in the cloud, and how the line moves", 6,
          "Describe what AWS is responsible for, what the customer is responsible for, what is shared, and how the split changes between Amazon EC2, Amazon RDS and AWS Lambda.",
          ["AWS: security OF the cloud: the facilities, hardware, network, the virtualisation layer and the software that runs the managed services",
           "the customer: security IN the cloud: their data, identities and access, configuration, encryption choices, and on EC2 the guest operating system, patches, firewall settings and applications",
           "shared controls: patch management, configuration management, and awareness and training, each done by both sides in their own layer",
           "inherited controls: physical and environmental controls the customer gets from AWS",
           "how the line moves: Amazon EC2 (customer patches the OS), Amazon RDS (AWS patches the database engine and OS; customer manages users, network access and data), AWS Lambda (AWS runs the runtime; customer owns code, permissions and data)",
           "what never moves: the customer always owns their data, who can access it, and how it is classified"],
          "a two-layer diagram, AWS in the bottom layer and the customer on top, then three columns for EC2, RDS and Lambda where the customer's part shrinks from left to right while 'your data and access' stays in every column.",
          ["D2"],
          analogy="Renting a flat: the landlord secures the building and the front door; you lock your own door and decide who gets a key."),
        N("aws-security.08", "Compliance on AWS: AWS Artifact, compliance programs and data residency", 6,
          "Find AWS compliance reports and agreements in AWS Artifact, explain how compliance programs and Region choice support industry and geographic requirements, and recognise that compliance varies by service.",
          ["compliance programs AWS is audited against: for example ISO 27001, SOC 1, 2 and 3, PCI DSS, HIPAA eligibility, FedRAMP, GDPR support; listed on the AWS Compliance Programs page",
           "AWS Artifact: on-demand access to AWS's audit reports (Artifact Reports) and to agreements such as the Business Associate Addendum (Artifact Agreements)",
           "services in scope: not every service is covered by every program; check 'AWS Services in Scope by Compliance Program' before using a service for regulated data",
           "inheriting AWS's certified controls doesn't make the customer's workload compliant: the customer still configures and evidences their own part",
           "geographic needs: data residency and sovereignty by choosing Regions; data stays in the Region you choose unless you move it; AWS European Sovereign Cloud as an example of a sovereignty option",
           "tools that help evidence compliance: AWS Config, AWS Audit Manager and AWS Security Hub standards"],
          "a document shelf labelled AWS Artifact with report cards (SOC 2, ISO 27001, PCI DSS) and an agreements drawer; then a world map with data pinned inside one Region's border.",
          ["D2"],
          analogy="AWS Artifact is the landlord's file of building safety certificates: it proves the building passed inspection, not that your own flat is tidy."),
        N("aws-security.09", "Governance and auditing on AWS: CloudTrail, AWS Config, CloudWatch and access reports", 6,
          "Choose the AWS service that monitors, audits, records configuration or reports on access, and know where security-related logs are captured.",
          ["AWS CloudTrail: who did what, when and from where: API activity across the account; event history for 90 days by default, trails to keep logs in Amazon S3",
           "AWS Config: what a resource looked like and how its configuration changed over time, with rules that flag non-compliant resources",
           "Amazon CloudWatch: metrics, logs and alarms for performance and operational health; CloudWatch Logs collects application and service logs",
           "access reports: the IAM credential report (every user and the state of their passwords, keys and MFA), IAM last-accessed information, and IAM Access Analyzer findings",
           "other logs: VPC Flow Logs for network traffic, Amazon S3 server access logs, load balancer access logs",
           "the quick map: CloudTrail for API audit, Config for configuration compliance, CloudWatch for monitoring"],
          "three windows on one account: a CloudTrail log line 'Alice deleted bucket at 10:02', a Config timeline of a security group changing, and a CloudWatch graph with an alarm line; then an IAM credential report table.",
          ["D2"],
          analogy="CloudTrail is the visitor book, AWS Config is the before-and-after photos of every room, CloudWatch is the thermostat display."),
        R(f"{SAA}.06", "Encryption at rest and in transit across AWS services: ACM, TLS and key rotation", ["D2"]),
        R("aws-security.05", "AWS Secrets Manager and Parameter Store: keeping credentials out of code", ["D2"]),
    ],
    "labs": [
        LAB("Lab: Find compliance reports, audit events and an access report", 3, 20,
            ["Open AWS Artifact, choose Reports, search for SOC and open the details of the SOC 2 report (accept the terms only if you want to download it); note what the report covers.",
             "In AWS Artifact, open Agreements and read what the Business Associate Addendum is for (do not accept it).",
             "Open CloudTrail, then Event history; filter by Event name ConsoleLogin and open one event to see the user, time, source IP and Region.",
             "Filter Event history by Event source s3.amazonaws.com and note which API calls your earlier work made.",
             "Open IAM, then Credential report, and download it; open the CSV and find the root user row and its mfa_active column.",
             "Open AWS Config's landing page and read which resource types it would record, without turning on recording (recording is charged)."],
            "You have viewed a SOC report's details in Artifact, opened a ConsoleLogin event in CloudTrail, and the credential report shows mfa_active true for the root user.",
            "Nothing to delete: viewing Artifact, CloudTrail event history and the credential report is free. Delete the downloaded files if you like."),
    ],
    "quiz": {"focus": [
        "What AWS is responsible for in the shared responsibility model",
        "Who patches the guest operating system on Amazon EC2",
        "How responsibility changes on Amazon RDS or AWS Lambda",
        "A shared control",
        "Where to get AWS SOC and ISO reports",
        "Why a service's compliance scope matters",
        "Data residency and Region choice",
        "CloudTrail vs AWS Config vs CloudWatch",
        "What the IAM credential report shows",
        "Encryption in transit vs at rest, and where Secrets Manager fits",
    ]},
})

# ------------------------------------------------------------------------------------------------ 5
S.append({
    "title": "Identity and access management",
    "lessons": [
        N("aws-iam.07", "Protecting the root user and credentials: root-only tasks, MFA, access keys and password policies", 6,
          "Protect the root user, name tasks that only the root user can do, and manage access keys, passwords and MFA in line with least privilege.",
          ["the root user: the email address that created the account, with unrestricted access that policies cannot limit inside the account",
           "tasks only the root user can do, for example: change account settings such as the root email and password, close the account, restore IAM permissions, change or cancel an AWS Support plan, register as a seller in the Reserved Instance Marketplace, configure an S3 bucket for MFA delete",
           "protect root: a strong password, MFA (passkeys, authenticator apps or hardware keys; more than one device can be registered), no root access keys, and don't use it for everyday tasks; in AWS Organizations, centralised root access lets the management account remove member root credentials",
           "access keys: long-term credentials for programmatic access; prefer roles and IAM Identity Center for temporary credentials; rotate and never put keys in code",
           "password policies: minimum length, complexity, expiry and reuse rules for IAM users",
           "least privilege: start with no access, grant what a job needs, review with last-accessed data",
           "credential storage: AWS Secrets Manager and AWS Systems Manager Parameter Store keep secrets out of code"],
          "a gold master key in a safe with an MFA lock, a short list of 'root-only' tasks beside it; then a person carrying a temporary badge (a role) instead of a permanent key.",
          ["D2"],
          analogy="The root user is the deed to the house: keep it in the safe, and use a house key for daily life."),
        R("aws-iam.03", "IAM policies: identity-based and resource-based policies, actions, resources and conditions", ["D2"]),
        R("aws-iam.02", "AWS IAM Identity Center: workforce sign-in, permission sets and identity providers", ["D2"]),
        R("aws-iam.06", "AWS Organizations: accounts, OUs and service control policies", ["D2", "D4"]),
    ],
    "labs": [
        LAB("Lab: Give a user least-privilege access with a group and a policy", 2, 25,
            ["In IAM, open Account settings and set a password policy: minimum length 14, require at least one number and one symbol, and prevent reuse of the last 5 passwords.",
             "Create a group clf-lab-readers and attach the AWS managed policy ReadOnlyAccess; read the policy JSON and note its Action list.",
             "Create a customer managed policy clf-lab-s3-one-bucket that allows only s3:ListBucket and s3:GetObject on one example bucket ARN; use the visual editor, then look at the JSON.",
             "Create an IAM user clf-lab-alice with console access and a temporary password, and add her to clf-lab-readers.",
             "Open the user's Security credentials tab: note that there are no access keys, and assign an MFA device if you have a spare authenticator.",
             "Sign in as clf-lab-alice in a private browser window and try to create an S3 bucket; read the access denied message, then sign out."],
            "The password policy is saved, clf-lab-alice can view resources but gets access denied when creating a bucket, and the custom policy JSON allows only two S3 actions on one bucket.",
            "Delete the user clf-lab-alice, the group clf-lab-readers and the policy clf-lab-s3-one-bucket. IAM is free."),
    ],
    "quiz": {"focus": [
        "A task only the root user can perform",
        "Ways to protect the root user",
        "Why roles are preferred over long-term access keys",
        "What a password policy controls",
        "The principle of least privilege",
        "AWS managed vs customer managed policies",
        "Identity-based vs resource-based policies",
        "What IAM Identity Center provides",
        "Federation with an external identity provider",
        "What a service control policy can and can't do",
    ]},
})

# ------------------------------------------------------------------------------------------------ 6
S.append({
    "title": "Security services and where to get security help",
    "lessons": [
        N("aws-security.10", "AWS security services at a glance: GuardDuty, Inspector, Macie, Detective and Security Hub", 6,
          "Match a security need to Amazon GuardDuty, Amazon Inspector, Amazon Macie, Amazon Detective or AWS Security Hub.",
          ["Amazon GuardDuty: threat detection from CloudTrail events, VPC Flow Logs and DNS logs and more, using threat intelligence and machine learning (for example crypto-mining or calls from known bad IP addresses)",
           "Amazon Inspector: automated vulnerability scanning of EC2 instances, container images in Amazon ECR and Lambda functions for software vulnerabilities (CVEs) and unintended network exposure",
           "Amazon Macie: discovers and protects sensitive data such as personal data in Amazon S3",
           "Amazon Detective: investigates the root cause of findings by linking events into a graph",
           "AWS Security Hub: one place for findings and security posture, with checks against standards such as AWS Foundational Security Best Practices and CIS",
           "security groups and network ACLs protect the network inside a VPC; Inspector checks reachability",
           "how they fit: detect (GuardDuty, Inspector, Macie), investigate (Detective), see it all (Security Hub)"],
          "five tiles in a row: GuardDuty as a guard dog watching logs, Inspector as a magnifier over servers, Macie finding personal data in a bucket, Detective drawing links between events, and Security Hub as a dashboard collecting all findings.",
          ["D2", "D3"],
          analogy="GuardDuty is the burglar alarm, Inspector is the building inspector, Macie finds the valuables left lying around, Detective works out how the burglar got in, Security Hub is the security office screen."),
        N("aws-security.11", "Security help on AWS: Trusted Advisor checks, AWS Marketplace products, security resources and abuse reports", 5,
          "Find AWS security guidance and third-party products, use Trusted Advisor's security checks, and know how to report abuse of AWS resources.",
          ["AWS Trusted Advisor security checks: for example S3 bucket permissions, security groups open to the world, MFA on the root user, exposed access keys; the core checks are available to every account",
           "AWS Marketplace: third-party security products (firewalls, endpoint protection, SIEM) you can buy and deploy on AWS, billed through your AWS bill",
           "AWS security information: the AWS Security Center (aws.amazon.com/security), the AWS Security Blog, AWS Knowledge Center articles, security bulletins, and the security pillar whitepaper",
           "the AWS Trust and Safety team: report abuse of AWS resources (spam, port scanning, denial of service from AWS IP addresses, malware hosting) through the abuse report form",
           "AWS re:Post for community questions; security documentation for each service has its own Security chapter"],
          "a Trusted Advisor checklist with red, yellow and green security items; then a Marketplace shelf of security products; then a 'Report abuse' form going to a Trust and Safety badge.",
          ["D2", "D4"]),
        R(f"{SAA}.07", "DDoS protection and threat vectors: AWS Shield, AWS WAF and Firewall Manager", ["D2"]),
        R("aws-security.06", "Amazon Cognito: sign-in for web and mobile app users", ["D2"]),
    ],
    "labs": [
        LAB("Lab: See threat findings and security checks", 3, 20,
            ["Open Amazon GuardDuty and choose Get started to enable it (new accounts get a 30-day free trial; check the trial page for your account).",
             "In GuardDuty, open Settings and choose Generate sample findings; open the Findings list and read one high-severity sample finding: its type, the resource and the recommended action.",
             "Open AWS Trusted Advisor, choose Security, and read the results of the core checks such as MFA on root account and security groups with unrestricted access.",
             "Open AWS Marketplace from the console, search for a web application firewall product, and note who sells it and how it is priced.",
             "Open the AWS Shield console and read what AWS Shield Standard already protects in your account at no extra cost.",
             "Open the AWS Security Blog in a new tab and find one recent post about a service from this section."],
            "GuardDuty lists sample findings, Trusted Advisor shows the core security check results, and you can say what Shield Standard protects.",
            "In GuardDuty, open Settings and choose Disable (or Suspend) so it doesn't keep running after the trial; sample findings are deleted with it. The trial and Trusted Advisor core checks are free."),
    ],
    "quiz": {"focus": [
        "Which service detects threats from account and network logs",
        "Which service scans EC2 instances and container images for vulnerabilities",
        "Which service finds personal data in Amazon S3",
        "Which service investigates the root cause of a finding",
        "What AWS Security Hub brings together",
        "AWS Shield Standard vs Shield Advanced",
        "What AWS WAF filters",
        "What AWS Firewall Manager manages",
        "Where to buy third-party security products",
        "How to report abuse of AWS resources",
    ]},
})

# ------------------------------------------------------------------------------------------------ 7
S.append({
    "title": "Deploying and operating on AWS, across Availability Zones and Regions",
    "lessons": [
        N("aws-core.10", "Ways to work with AWS: the console, the CLI, SDKs, APIs and infrastructure as code", 6,
          "Choose between the AWS Management Console, the AWS CLI, the SDKs and APIs, and infrastructure as code, and decide between a one-time operation and a repeatable process.",
          ["every action is an API call: the console, the CLI and the SDKs all call the same AWS APIs, signed with your credentials",
           "the AWS Management Console: a web interface, good for learning, exploring and one-time tasks; the AWS Console Mobile Application for checking on the go",
           "the AWS CLI and AWS CloudShell: commands and scripts for repeatable tasks",
           "the AWS SDKs: AWS from application code in languages such as Python, JavaScript and Java",
           "infrastructure as code: AWS CloudFormation templates (and the AWS CDK, which generates them) to create whole environments the same way every time, reviewed like code",
           "one-time vs repeatable: a quick look or a single change by hand; anything done twice, in several environments or needing an audit trail goes into code",
           "managed provisioning options such as AWS Elastic Beanstalk and AWS Service Catalog"],
          "four doors into the same room labelled AWS APIs: the console, the CLI, an SDK in code, and a CloudFormation template; then a 'once' vs 'again and again' decision fork.",
          ["D3"],
          analogy="The console is ordering at the counter; infrastructure as code is a recipe you can cook again tomorrow and get the same dish."),
        R("aws-ops.04", "AWS CloudFormation: infrastructure as code with templates and stacks", ["D3"]),
        N("aws-core.11", "Using multiple Availability Zones and Regions: resilience, disaster recovery, latency and data sovereignty", 6,
          "Explain how multiple Availability Zones give high availability, and when to use more than one Region: disaster recovery, business continuity, low latency for users and data sovereignty.",
          ["Availability Zones in a Region are physically separate with independent power, cooling and networking, so they don't share single points of failure; low-latency links let systems replicate between them",
           "high availability across AZs: instances in two or more AZs behind Elastic Load Balancing, Amazon RDS Multi-AZ, and services such as Amazon S3 and DynamoDB that span AZs for you",
           "when to use multiple Regions: disaster recovery and business continuity if a whole Region has trouble, low latency for users far away, and data sovereignty laws that require copies or processing in a country",
           "multi-Region costs: data transfer between Regions, more to run and keep in sync",
           "helpers: Amazon S3 cross-Region replication, DynamoDB global tables, Amazon Route 53 failover routing, AWS Elastic Disaster Recovery for servers",
           "edge locations: Amazon CloudFront caches content and AWS Global Accelerator routes users onto the AWS global network at the nearest edge, both cutting latency without running a full copy in every Region"],
          "one Region with three AZ boxes and a load balancer spreading traffic; one AZ goes dark and traffic carries on; then a world map with a second Region lit up for disaster recovery and users routed to the nearest edge location.",
          ["D3"],
          analogy="Two AZs are two kitchens in the same restaurant; a second Region is a second restaurant in another city."),
    ],
    "labs": [
        LAB("Lab: Create, change and delete a stack with AWS CloudFormation", 2, 20,
            ["In CloudShell, create a file bucket.yaml with a CloudFormation template that has one AWS::S3::Bucket resource with versioning enabled and a tag project=clf-lab, and an Output of the bucket name.",
             "Open CloudFormation, Create stack with new resources, upload bucket.yaml, name the stack clf-lab-stack and create it; watch the Events tab until CREATE_COMPLETE.",
             "Open the Resources and Outputs tabs and follow the link to the new bucket in Amazon S3; check that versioning is on.",
             "Edit the template to add a second tag owner=<your name>, then update the stack with a change set; read the change set before executing it.",
             "Run aws cloudformation describe-stacks --stack-name clf-lab-stack in CloudShell and find the same output from the command line.",
             "Note which tasks were one-time console steps and which could be repeated from the template."],
            "The stack shows UPDATE_COMPLETE, the bucket has versioning and both tags, and describe-stacks shows the bucket name output.",
            "Delete the stack clf-lab-stack; CloudFormation deletes the empty bucket with it. Delete bucket.yaml if you like. Cost: none (an empty bucket)."),
    ],
    "quiz": {"focus": [
        "What every console, CLI and SDK action has in common",
        "When to use the console vs infrastructure as code",
        "What AWS CloudFormation creates from a template",
        "One-time vs repeatable operations",
        "Why Availability Zones don't share single points of failure",
        "How to make an application highly available in one Region",
        "A reason to use multiple Regions",
        "Data sovereignty and Region choice",
        "What edge locations do for latency",
        "Global Accelerator vs CloudFront at a high level",
    ]},
})

# ------------------------------------------------------------------------------------------------ 8
S.append({
    "title": "Compute: Amazon EC2, scaling, load balancing, serverless and containers",
    "lessons": [
        R("aws-compute.01", "Amazon EC2 instances: families, AMIs, storage and user data", ["D3"]),
        R("aws-compute.03", "Amazon EC2 Auto Scaling: launch templates, scaling policies and health checks", ["D3", "D1"]),
        R("aws-net.07", "Elastic Load Balancing: Application, Network and Gateway Load Balancers", ["D3"]),
        R("aws-compute.04", "AWS Lambda: functions, triggers, scaling and limits", ["D3"]),
        R("aws-compute.05", "Containers on AWS: Amazon ECR, Amazon ECS, Amazon EKS and AWS Fargate", ["D3"]),
        N("aws-compute.06", "Simpler ways to run applications: Amazon Lightsail, AWS Elastic Beanstalk and AWS Batch", 6,
          "Recognise when Amazon Lightsail, AWS Elastic Beanstalk, AWS Batch or AWS Outposts is the simplest fit instead of building on Amazon EC2 directly.",
          ["Amazon Lightsail: virtual private servers, databases and load balancers with simple monthly bundles; good for small websites, blogs and test environments",
           "AWS Elastic Beanstalk: upload application code (Java, .NET, Node.js, Python, PHP, Ruby, Go or Docker) and it provisions EC2, Auto Scaling, load balancing and monitoring for you; you keep control of the resources and pay only for them",
           "AWS Batch: runs large numbers of batch computing jobs, queuing them and choosing EC2, Spot or Fargate capacity",
           "AWS Outposts: AWS infrastructure and services delivered to your own data centre for low latency or local data processing",
           "how to choose: Lightsail for simple and predictable, Elastic Beanstalk for 'just run my web app', Batch for queued jobs, Lambda for event-driven code, containers for portable services, EC2 for full control",
           "a quick decision table of the compute options"],
          "a ladder of compute choices from 'most control' (Amazon EC2) to 'least to manage' (Lambda), with Lightsail, Elastic Beanstalk and Batch on the rungs and an example workload next to each.",
          ["D3"],
          analogy="Lightsail is a furnished flat with one monthly rent; Elastic Beanstalk is a serviced apartment where you just bring your suitcase."),
    ],
    "labs": [
        LAB("Lab: Launch, connect to and terminate an Amazon EC2 instance", 1, 25,
            ["Open Amazon EC2 in us-east-1 and choose Launch instance: name clf-lab-web, the Amazon Linux AMI, a Free Tier eligible instance type (check the label), no key pair.",
             "Under Network settings, create a security group that allows HTTP (port 80) from anywhere and no SSH.",
             "Under Advanced details, paste user data that installs and starts a web server with a one-line index.html saying Hello from EC2.",
             "Launch, wait for the instance to pass its status checks, then open its public IPv4 address with http:// in a browser and see the page.",
             "Open the instance's Monitoring tab and find the CPU utilization graph; note the instance type, Availability Zone and AMI on the Details tab.",
             "Connect with EC2 Instance Connect only if you add an SSH rule for your own IP; otherwise read the Connect page's options (Session Manager, EC2 Instance Connect)."],
            "The browser shows Hello from EC2 from the instance's public address, and you can name the instance's type, AZ and AMI.",
            "Terminate the instance clf-lab-web, then delete the security group. Cost: a few cents at most if your account isn't covered by the Free Tier."),
        LAB("Lab: Create and test an AWS Lambda function", 4, 15,
            ["Open AWS Lambda and create a function from scratch: name clf-lab-hello, the latest Python runtime, a new execution role with basic Lambda permissions.",
             "Replace the code with a handler that returns a greeting using a name from the event, and choose Deploy.",
             "Create a test event with {\"name\": \"Asha\"} and run it; read the response, the duration and the billed duration.",
             "Open Monitor, then View CloudWatch logs, and find the log stream for your test run.",
             "Change the memory setting to 256 MB, run the test again and compare the duration.",
             "Open Configuration, then Triggers, and read which services could invoke the function (for example Amazon S3 or Amazon EventBridge)."],
            "The test returns your greeting, and the function's log stream is visible in CloudWatch Logs.",
            "Delete the function clf-lab-hello, its log group /aws/lambda/clf-lab-hello and its execution role. Cost: free within the Lambda free usage."),
    ],
    "quiz": {"focus": [
        "Which EC2 instance family suits a workload",
        "What an AMI is",
        "How Auto Scaling provides elasticity",
        "What a load balancer does",
        "Application vs Network Load Balancer at a high level",
        "When AWS Lambda fits",
        "Amazon ECS vs Amazon EKS",
        "What AWS Fargate removes",
        "When Elastic Beanstalk or Lightsail is the simplest choice",
        "What AWS Batch or AWS Outposts is for",
    ]},
})

# ------------------------------------------------------------------------------------------------ 9
S.append({
    "title": "Databases: relational, NoSQL, in-memory and migration",
    "lessons": [
        N("aws-db.05", "Choosing a database on AWS: self-managed or managed, relational, NoSQL, graph and in-memory", 7,
          "Decide between running a database on Amazon EC2 and using a managed AWS database, and match a data need to Amazon RDS, Amazon Aurora, DynamoDB, DocumentDB, Neptune or ElastiCache.",
          ["self-managed on Amazon EC2: full control of the engine and OS (needed for unsupported engines or special settings), but you patch, back up and scale it yourself",
           "managed databases: AWS handles provisioning, patching, backups, high availability and scaling; you manage data, users and access",
           "relational (SQL, tables, joins, transactions): Amazon RDS (MySQL, PostgreSQL, MariaDB, Oracle, SQL Server, Db2) and Amazon Aurora (MySQL- and PostgreSQL-compatible, built for the cloud)",
           "NoSQL key-value and document: Amazon DynamoDB (serverless, single-digit millisecond at any scale) and Amazon DocumentDB (MongoDB-compatible documents)",
           "graph: Amazon Neptune for highly connected data such as social networks, fraud rings and recommendations",
           "in-memory: Amazon ElastiCache (Valkey, Redis OSS, Memcached) for microsecond caching and sessions",
           "data warehouse for analytics: Amazon Redshift (covered with analytics)",
           "moving databases: AWS DMS and AWS SCT"],
          "a sorting table with data shapes on the left (rows and joins, key lookups, JSON documents, connected nodes, hot cache) each sliding to its AWS database on the right; then an EC2 box with a long 'you manage' list beside an RDS box with a short one.",
          ["D3"],
          analogy="Choosing a database is choosing a container: a filing cabinet for forms, a locker wall for quick key lookups, a pinboard with strings for connections."),
        R("aws-db.01", "Amazon RDS: Multi-AZ, read replicas, backups and RDS Proxy", ["D3"]),
        R("aws-db.03", "Amazon DynamoDB: keys, capacity modes, indexes and global tables", ["D3"]),
        R("aws-db.04", "Amazon ElastiCache: caching with Valkey, Redis OSS and Memcached", ["D3"]),
    ],
    "labs": [
        LAB("Lab: Store and query items in an Amazon DynamoDB table", 3, 15,
            ["Open Amazon DynamoDB and create a table clf-lab-orders with partition key customerId (String) and sort key orderDate (String); keep the on-demand capacity mode.",
             "Use Explore table items to create three items for two customers, adding an attribute total (Number) and status (String).",
             "Run a Query for one customerId and see only that customer's orders, sorted by orderDate.",
             "Run a Scan and note that it reads every item in the table.",
             "Open the table's Backups tab and read the point-in-time recovery option; open Monitor and find the read and write metrics.",
             "Compare the table with an Amazon RDS database: note what you didn't have to set up (servers, engine version, storage size)."],
            "The query returns only one customer's orders and the scan returns all three items.",
            "Delete the table clf-lab-orders. Cost: free within the DynamoDB free usage."),
    ],
    "quiz": {"focus": [
        "When to run a database on EC2 instead of a managed service",
        "What AWS manages in Amazon RDS",
        "Amazon Aurora vs Amazon RDS",
        "Which service fits key-value access at any scale",
        "Which service fits highly connected graph data",
        "Which service is MongoDB-compatible",
        "What ElastiCache is used for",
        "RDS Multi-AZ vs read replicas",
        "DynamoDB global tables",
        "Which tools migrate and convert databases",
    ]},
})

# ------------------------------------------------------------------------------------------------ 10
S.append({
    "title": "Networking: Amazon VPC, security, DNS, hybrid links and content delivery",
    "lessons": [
        R("aws-net.02", "Amazon VPC basics: CIDR blocks, subnets, route tables and internet gateways", ["D3"]),
        R("aws-net.01", "Security groups and network ACLs: stateful vs stateless filtering", ["D3", "D2"]),
        R("aws-net.08", "Amazon Route 53: records, alias records, routing policies and health checks", ["D3"]),
        R("aws-net.06", "Hybrid connectivity: AWS Site-to-Site VPN, Client VPN and AWS Direct Connect", ["D3"]),
        R("aws-net.09", "Amazon CloudFront: caching, origins and securing content at the edge", ["D3"]),
    ],
    "quiz": {"focus": [
        "What a subnet is and public vs private subnets",
        "What an internet gateway does",
        "What a route table decides",
        "Security groups vs network ACLs",
        "Stateful vs stateless filtering",
        "What Amazon Route 53 does",
        "A Route 53 routing policy",
        "AWS Site-to-Site VPN vs AWS Direct Connect",
        "What Amazon CloudFront does",
        "Edge locations and caching",
    ]},
})

# ------------------------------------------------------------------------------------------------ 11
S.append({
    "title": "Storage: object, block, file, hybrid and backup",
    "lessons": [
        R("aws-storage.01", "Amazon S3 fundamentals: buckets, objects and storage classes", ["D3", "D4"]),
        R("aws-storage.03", "Amazon S3 versioning, lifecycle rules and replication", ["D3"]),
        R("aws-storage.04", "Amazon EBS: volume types, snapshots and performance", ["D3"]),
        R("aws-storage.05", "Shared file storage: Amazon EFS and Amazon FSx", ["D3"]),
        N("aws-storage.07", "Hybrid storage and instance store: AWS Storage Gateway, EC2 instance store and AWS Elastic Disaster Recovery", 6,
          "Recognise EC2 instance store as temporary block storage, AWS Storage Gateway as a cached bridge from on-premises to AWS storage, and AWS Elastic Disaster Recovery for server recovery.",
          ["instance store: block storage physically attached to the host; very fast, but data is lost when the instance stops, hibernates or terminates, or the disk fails; for caches, buffers and scratch data",
           "Amazon EBS vs instance store: persistent network volumes with snapshots vs temporary local disks",
           "AWS Storage Gateway: on-premises applications use files, volumes or tapes, backed by AWS storage with a local cache for low-latency access; Amazon S3 File Gateway (files to S3), Amazon FSx File Gateway, Tape Gateway (virtual tapes for backup software) and Volume Gateway (iSCSI volumes backed up as snapshots)",
           "AWS Elastic Disaster Recovery: continuously replicates servers to a low-cost staging area in AWS and launches them within minutes when needed",
           "AWS Backup ties these together with central backup plans (next lesson)",
           "choosing: temporary and fast, persistent block, shared file, cached hybrid, or recovery"],
          "an EC2 host with an attached instance store disk that empties when the instance stops, beside an EBS volume that survives; then an office server with a cache box labelled Storage Gateway sending data to Amazon S3.",
          ["D3"],
          analogy="Instance store is a whiteboard in a hired meeting room: fast to use, wiped when you leave."),
        R("aws-storage.06", "AWS Backup: central backup plans, vaults and cross-Region copies", ["D3"]),
    ],
    "labs": [
        LAB("Lab: Store objects in Amazon S3 with versioning and a lifecycle rule", 2, 20,
            ["Open Amazon S3 and create a bucket named clf-lab-<your initials>-<random digits> in us-east-1; keep Block Public Access on and default encryption (SSE-S3).",
             "Upload a small text file notes.txt; open the object and read its storage class, encryption and object URL (try the URL in a private window and see access denied).",
             "Turn on Bucket Versioning, edit notes.txt locally and upload it again; choose Show versions and see both versions.",
             "Delete notes.txt and see the delete marker with versions shown; delete the marker to bring the object back.",
             "Create a lifecycle rule that moves current objects to S3 Standard-IA after 30 days and to S3 Glacier Flexible Retrieval after 90 days, and expires noncurrent versions after 30 days.",
             "Open the Management tab and read the rule summary; open Metrics and note the storage graphs."],
            "The bucket has versioning on, notes.txt shows two versions, the object URL is denied publicly, and the lifecycle rule lists both transitions.",
            "Empty the bucket (all versions) and delete it. Cost: a fraction of a cent."),
    ],
    "quiz": {"focus": [
        "Uses for object storage",
        "Which S3 storage class fits a pattern",
        "What S3 lifecycle rules do",
        "What versioning protects against",
        "Amazon EBS vs instance store",
        "Amazon EFS vs Amazon FSx",
        "What AWS Storage Gateway provides",
        "What AWS Elastic Disaster Recovery does",
        "What AWS Backup centralises",
        "Block vs file vs object storage",
    ]},
})

# ------------------------------------------------------------------------------------------------ 12
S.append({
    "title": "Analytics and AI/ML services",
    "lessons": [
        R(f"{SAA}.18", "Streaming data: Kinesis Data Streams, Amazon Data Firehose and Amazon MSK", ["D3"]),
        R(f"{SAA}.19", "Building a data lake: Amazon S3, AWS Glue, AWS Lake Formation and Amazon Athena", ["D3"]),
        R(f"{SAA}.20", "Processing and visualizing data: Amazon EMR, Amazon Redshift, OpenSearch Service and Amazon Quick", ["D3"]),
        R("aws-ai.01", "AWS AI services for language and speech: Comprehend, Translate, Transcribe, Polly and Lex", ["D3"]),
        R("aws-ai.02", "AWS AI services for images, documents and recommendations: Rekognition, Textract and Personalize", ["D3"]),
        R("aws-ai.03", "Amazon SageMaker AI: one place for the ML lifecycle", ["D3"]),
        R("aws-ai.05", "The AWS generative AI stack: SageMaker JumpStart, Amazon Quick, Kiro, Strands Agents and AgentCore", ["D3"]),
    ],
    "labs": [
        LAB("Lab: Try AWS AI services in the console", 5, 15,
            ["Open Amazon Comprehend, choose Real-time analysis, paste a short product review and read the detected language, sentiment, entities and key phrases.",
             "Open Amazon Translate, choose Real-time translation, and translate the same review into Hindi or French.",
             "Open Amazon Polly, paste the review, pick a voice and listen; try a second voice.",
             "Open Amazon Rekognition, choose Label detection or Demo, and run the sample image; read the labels and confidence scores.",
             "Open Amazon Textract, choose Analyze document, and run the sample document; read the extracted text and a table.",
             "Write down which service you would use for: a chatbot (Amazon Lex), speech to text (Amazon Transcribe), building your own model (Amazon SageMaker AI)."],
            "You have read sentiment from Comprehend, heard the text in Polly, and seen labels from Rekognition and text from Textract.",
            "Nothing to delete: console demos create no resources. Cost: free within the services' free usage, or a fraction of a cent."),
    ],
    "quiz": {"focus": [
        "Which service collects real-time streaming data",
        "Which service queries data in S3 with SQL",
        "What AWS Glue does",
        "Amazon Redshift vs Amazon RDS",
        "What Amazon Quick is for",
        "Which service converts text to speech",
        "Which service builds chatbots",
        "Which service extracts text and tables from documents",
        "What Amazon SageMaker AI is for",
        "Amazon Comprehend vs Amazon Translate",
    ]},
})

# ------------------------------------------------------------------------------------------------ 13
S.append({
    "title": "More AWS services: integration, business apps, end-user computing, developer tools, IoT and governance",
    "lessons": [
        R("aws-int.01", "Amazon SQS: queues, visibility timeout and dead-letter queues", ["D3"]),
        R("aws-int.02", "Amazon SNS and Amazon EventBridge: pub/sub messaging and event routing", ["D3"]),
        N("aws-apps.01", "Business applications and end-user computing: Amazon Connect, Amazon SES, WorkSpaces and AppStream 2.0", 6,
          "Choose Amazon Connect, Amazon SES, Amazon WorkSpaces, Amazon AppStream 2.0 or Amazon WorkSpaces Secure Browser for a business or end-user need.",
          ["Amazon Connect: a cloud contact centre: phone and chat queues, routing, agent desktop and analytics, paid per use",
           "Amazon Simple Email Service (Amazon SES): send transactional and marketing email from applications at scale, and receive email",
           "choosing a messaging service: SES for email to customers, SNS for alerts and notifications (including SMS and email to subscribers), SQS for work queues between systems",
           "Amazon WorkSpaces: managed virtual desktops (Windows or Linux) that users reach from their own devices",
           "Amazon AppStream 2.0: streams individual desktop applications to a browser, without a full desktop",
           "Amazon WorkSpaces Secure Browser: a managed, isolated browser for reaching internal websites and SaaS apps safely",
           "the common idea: the virtual machine runs in AWS and only the screen output reaches the user's device"],
          "a customer phoning a contact centre that is a cloud icon (Connect), an app sending a receipt email (SES), then a laptop showing a full desktop (WorkSpaces), a single app window (AppStream 2.0) and a locked browser (Secure Browser), each streamed from AWS.",
          ["D3"],
          analogy="Virtual desktops are like streaming a film: the projector is in AWS, only the picture comes to your screen."),
        N("aws-apps.02", "Developer tools, frontend and IoT: CodeBuild, CodePipeline, X-Ray, AWS Amplify and AWS IoT Core", 6,
          "Identify the AWS tools to build, release and trace applications, to create web and mobile frontends, and to connect and manage IoT devices.",
          ["AWS CodeBuild: compiles code, runs tests and produces packages, paying per build minute",
           "AWS CodePipeline: automates release steps from source to build, test and deploy (continuous delivery)",
           "AWS X-Ray: traces requests through distributed applications to find slow or failing parts (OpenTelemetry is the recommended way to instrument code)",
           "the AWS CLI and SDKs, and AI coding help from Kiro (the path from the Amazon Q Developer IDE plugins, which reach end of support on 30 Apr 2027)",
           "AWS Amplify: build, host and deploy full-stack web and mobile apps with hosting, authentication and data backends",
           "AWS IoT Core: connect devices securely and route their messages (MQTT) to AWS services",
           "choosing: build and test, release, trace, frontend, devices"],
          "a pipeline belt from a code commit through CodeBuild and a deploy stage (CodePipeline), with X-Ray drawing a trace line across services; then a phone app hosted by Amplify; then sensors sending messages to IoT Core.",
          ["D3"]),
        N("aws-ops.18", "Managing and governing AWS at scale: Systems Manager, Control Tower, Service Catalog, License Manager and Service Quotas", 6,
          "Recognise the AWS management and governance services and pick the one that fits a need: operating servers, setting up governed accounts, approved products, licences, limits or rightsizing.",
          ["AWS Systems Manager: operate EC2 and on-premises servers: patching, running commands, Session Manager instead of SSH, and Parameter Store",
           "AWS Control Tower: sets up and governs a multi-account environment (a landing zone) on AWS Organizations, with controls (guardrails) and account factory",
           "AWS Service Catalog: approved products (CloudFormation templates) that users can launch themselves within rules",
           "AWS License Manager: tracks software licences (for example Microsoft, Oracle, SAP) and enforces limits across accounts",
           "Service Quotas: view and request increases to the limits on AWS resources",
           "AWS Compute Optimizer: rightsizing recommendations from usage data; AWS Auto Scaling: scaling plans across services",
           "AWS Health Dashboard and AWS Trusted Advisor (covered with support) and the AWS Management Console as the home of them all"],
          "a control room: Systems Manager pressing 'patch all', Control Tower building a set of accounts with guardrail fences, a Service Catalog shelf of approved templates, a License Manager counter and a Service Quotas gauge.",
          ["D3", "D2"]),
    ],
    "labs": [
        LAB("Lab: Send notifications and queue messages with Amazon SNS and Amazon SQS", 2, 20,
            ["Open Amazon SNS and create a Standard topic clf-lab-alerts.",
             "Create an Email subscription to your own address and confirm it from the email you receive.",
             "Open Amazon SQS and create a Standard queue clf-lab-orders; from the queue's actions, subscribe it to the SNS topic clf-lab-alerts.",
             "Back in SNS, publish a message 'Order 1001 placed' to the topic.",
             "Check your email for the notification, then in SQS choose Send and receive messages, Poll for messages, and open the message body.",
             "Delete the message from the queue and note how a queue holds work until a consumer is ready, while email notifies a person straight away."],
            "Your email inbox has the SNS message and the SQS queue received the same message.",
            "Delete the subscription, the topic clf-lab-alerts and the queue clf-lab-orders. Cost: free within the SNS and SQS free usage."),
    ],
    "quiz": {"focus": [
        "Amazon SQS vs Amazon SNS",
        "What Amazon EventBridge routes",
        "Which service sends email from an application",
        "What Amazon Connect provides",
        "Amazon WorkSpaces vs AppStream 2.0",
        "Which services build and release code",
        "What AWS X-Ray does",
        "What AWS Amplify is for",
        "Which service connects IoT devices",
        "Systems Manager, Control Tower, Service Catalog, License Manager or Service Quotas: which fits",
    ]},
})

# ------------------------------------------------------------------------------------------------ 14
S.append({
    "title": "Pricing, billing and cost management",
    "lessons": [
        R("aws-compute.02", "EC2 purchasing options: On-Demand, Savings Plans, Reserved Instances and Spot", ["D4"]),
        N("aws-cost.02", "Beyond On-Demand: Dedicated Hosts, Dedicated Instances, Capacity Reservations and Reserved Instance flexibility", 6,
          "Explain Dedicated Hosts, Dedicated Instances and On-Demand Capacity Reservations, and how Reserved Instance flexibility and sharing in AWS Organizations work.",
          ["Dedicated Instances: run on hardware dedicated to one customer, billed per instance",
           "Dedicated Hosts: a whole physical server for your use with visibility of sockets and cores, for per-socket or per-core software licences (BYOL) and some compliance needs; the most expensive option",
           "On-Demand Capacity Reservations: reserve capacity in one Availability Zone for any duration, paid at On-Demand rates whether used or not; combine with Savings Plans or Regional RIs for a discount",
           "Reserved Instance types and terms: Standard vs Convertible, 1 or 3 years, All, Partial or No Upfront; zonal RIs reserve capacity, Regional RIs don't",
           "Reserved Instance flexibility: Regional Linux RIs apply across sizes in the same instance family (size flexibility) and across AZs in the Region",
           "RIs and Savings Plans in AWS Organizations: with consolidated billing, discounts are shared across accounts by default; the management account can turn sharing off",
           "choosing: steady baseline (Savings Plans or RIs), licence or compliance (Dedicated Hosts), guaranteed capacity for an event (Capacity Reservation), interruptible (Spot)"],
          "a pricing ladder from On-Demand to Spot, then a building with one tenant (Dedicated Host) vs a floor of private rooms (Dedicated Instances); then an RI coupon applying to two small instances instead of one large one, and passing between accounts in an organization.",
          ["D4"],
          analogy="A Capacity Reservation is booking a table: you pay for it whether you turn up or not."),
        N("aws-cost.03", "Data transfer and storage pricing: what is free, what is charged, and storage tiers", 6,
          "Predict which data transfers cost money and choose a cost-effective storage option and tier.",
          ["data in to AWS from the internet is free; data out to the internet is charged per GB (with a monthly free allowance)",
           "inside AWS: transfer between Regions is charged; transfer between Availability Zones in a Region is usually charged in each direction; transfer within one AZ using private IPs is usually free; check each service's pricing page",
           "Amazon CloudFront can lower the cost of delivering content and data from AWS origins to CloudFront is not charged",
           "storage pricing factors: GB-month stored, requests, retrieval fees, minimum storage duration and data transfer",
           "Amazon S3 tiers from S3 Standard to S3 Standard-IA, One Zone-IA, the S3 Glacier classes and S3 Intelligent-Tiering, and when lifecycle rules save money",
           "Amazon EBS pricing (provisioned GB and performance, snapshots) vs Amazon EFS (pay for what you store, with Infrequent Access and Archive classes)",
           "the AWS pricing pages and AWS Pricing Calculator are the source of truth"],
          "a world map with arrows: green 'free' arrows into AWS, amber arrows out to users and between Regions, and a small arrow between two AZs; then an S3 staircase of storage classes with price per GB going down and retrieval cost going up.",
          ["D4"],
          analogy="Data transfer is like a toll road: getting into town is free, but there is a toll to leave or to drive to another city."),
        N("aws-cost.04", "Estimating and paying for AWS: Pricing Calculator, the Free Tier, the Billing console and consolidated billing", 6,
          "Estimate costs with AWS Pricing Calculator, explain the AWS Free Tier, find billing information in the Billing and Cost Management console, and describe consolidated billing in AWS Organizations.",
          ["AWS Pricing Calculator: estimate the monthly cost of a planned architecture, group services, share the estimate; no account needed",
           "the AWS Free Tier: since 15 Jul 2025 new accounts choose a free plan (up to six months, with credits) or a paid plan; some services have always-free offers; check the Free Tier page",
           "the AWS Billing and Cost Management console: bills, payments, invoices, credits, the Free Tier usage page, and AWS Billing support cases (account and billing help is free for every account)",
           "AWS Organizations consolidated billing: one bill for many accounts, the management account pays, combined usage reaches volume pricing tiers sooner, and RI and Savings Plans discounts can be shared",
           "allocating costs: cost allocation tags (user-defined and AWS-generated), cost categories, and the AWS Cost and Usage Report",
           "where to find prices: each service's pricing page and the AWS Price List API"],
          "a Pricing Calculator estimate being built line by line, then an organization tree of accounts whose usage bars stack into one bill with a volume discount step; then tags colouring the bill by team.",
          ["D4"]),
        R("aws-cost.01", "AWS cost management tools: Cost Explorer, Budgets, Cost and Usage Report and tags", ["D4"]),
    ],
    "labs": [
        LAB("Lab: Estimate a workload and watch your spending", 4, 20,
            ["Open AWS Pricing Calculator (calculator.aws), create an estimate, and add Amazon EC2: two Linux instances of a small general purpose type in us-east-1, On-Demand, running all month.",
             "Duplicate the EC2 line and change the pricing model to a 1-year Compute Savings Plan; compare the monthly costs.",
             "Add Amazon S3 Standard with 100 GB stored and 10 GB of data transfer out to the internet; note the transfer line.",
             "Save the estimate and copy its shareable link.",
             "In the console, open Billing and Cost Management: look at the current month's bill by service, then open Cost Explorer and group last month's costs by service.",
             "Open Cost allocation tags and read which user-defined tags (for example project from earlier labs) can be activated; open Budgets and check the budget from the first lab."],
            "You have a saved estimate with an On-Demand vs Savings Plan comparison and a link, and you've seen your costs grouped by service in Cost Explorer.",
            "Nothing to delete: estimates in Pricing Calculator and viewing billing data are free. Keep the budget."),
    ],
    "quiz": {"focus": [
        "When to use Spot Instances",
        "Savings Plans vs Reserved Instances",
        "When Dedicated Hosts are needed",
        "What a Capacity Reservation guarantees",
        "Reserved Instance size flexibility",
        "How RI discounts behave in AWS Organizations",
        "Which data transfer is free",
        "What AWS Pricing Calculator is for",
        "Consolidated billing benefits",
        "AWS Budgets vs AWS Cost Explorer",
    ]},
})

# ------------------------------------------------------------------------------------------------ 15
S.append({
    "title": "Support, technical resources and AWS Partners",
    "lessons": [
        N("aws-core.12", "AWS Support plans: Basic, Business Support+, Enterprise and Unified Operations", 6,
          "Compare the current AWS Support plans and choose the right one for a business's needs, and know where to open a support case.",
          ["Basic Support: included for every account: account and billing help, documentation, whitepapers, AWS re:Post, the AWS Health Dashboard and the core Trusted Advisor checks",
           "AWS Business Support+: 24/7 access to AWS experts by phone, chat and email, AI-powered help, the full set of Trusted Advisor checks, fast response for production systems down (30 minutes for business-critical system down at the time of writing)",
           "AWS Enterprise Support: a designated technical account manager (TAM), faster response for business-critical system down (15 minutes), proactive guidance, Trusted Advisor Priority",
           "AWS Unified Operations: the highest tier, with 24/7 workload monitoring and incident management engineers responding within minutes",
           "the change: Developer Support, Business Support and Enterprise On-Ramp closed to new customers on 2 Dec 2025 and end on 1 Jan 2027",
           "the AWS Support Center in the console: open technical cases (paid plans) and account or billing cases (all plans); severity levels; check the current plan page for prices and response times"],
          "a staircase of four plans from Basic to Unified Operations, each step adding a feature card (experts 24/7, TAM, incident engineers) and a shorter response clock; then the Support Center 'Create case' button.",
          ["D4"],
          analogy="Support plans are like hospital cover: everyone gets the emergency room; higher plans add a personal doctor and faster appointments."),
        N("aws-ops.19", "AWS Trusted Advisor and AWS Health: best-practice checks, events and the Health API", 6,
          "Use AWS Trusted Advisor's checks and the AWS Health Dashboard and AWS Health API to keep an environment cost-effective, secure and informed about AWS events.",
          ["AWS Trusted Advisor: checks your account against best practices in five categories: cost optimization, performance, security, fault tolerance and service limits (plus operational excellence checks)",
           "examples: idle or underused EC2 instances and load balancers, unassociated Elastic IP addresses, open security groups, root MFA, service quota usage",
           "who gets what: core checks for every account; the full set with Business Support+ and higher; Trusted Advisor Priority for Enterprise and Unified Operations",
           "AWS Health Dashboard: the service health view (status of AWS services in every Region) and your account health (events that affect your resources, such as scheduled maintenance or retirements)",
           "the AWS Health API and Amazon EventBridge: act on health events automatically (available with Business Support+ and higher)",
           "Trusted Advisor for cost: a quick list of savings, alongside AWS Cost Explorer and AWS Compute Optimizer"],
          "a Trusted Advisor dashboard with five category tiles showing red, yellow and green counts; then the Health Dashboard with a scheduled maintenance event on one instance, flowing to an EventBridge rule and an email.",
          ["D4", "D2"]),
        N("aws-core.13", "Finding answers on AWS: documentation, whitepapers, Prescriptive Guidance, Knowledge Center and re:Post", 5,
          "Locate the right official AWS resource for a question: documentation, whitepapers and blogs, AWS Prescriptive Guidance, AWS Knowledge Center, AWS re:Post, and training.",
          ["AWS documentation (docs.aws.amazon.com): user guides, API references and each service's FAQ",
           "AWS whitepapers and guides: for example the Well-Architected Framework, Overview of Amazon Web Services and the security pillar",
           "AWS blogs: the AWS News Blog for launches, plus service and security blogs",
           "AWS Prescriptive Guidance: tested strategies, guides and patterns, including migration patterns",
           "AWS Knowledge Center: answers to the most frequent questions to AWS Support",
           "AWS re:Post: community question-and-answer site, with answers from AWS experts and the community",
           "AWS Skill Builder and AWS Solutions Library (vetted reference solutions), and the AWS Trust and Safety team for abuse reports"],
          "a signpost with arrows labelled 'How does it work?' (documentation), 'What is best practice?' (whitepapers, Prescriptive Guidance), 'Common problem?' (Knowledge Center), 'Ask people' (re:Post), 'What's new?' (News Blog).",
          ["D4"]),
        N("aws-core.14", "AWS Partners and AWS Marketplace: ISVs, system integrators and AWS Professional Services", 5,
          "Explain the AWS Partner Network, the role of independent software vendors and system integrators, what AWS Marketplace offers, and AWS's own technical help options.",
          ["the AWS Partner Network (APN): companies that build on or sell AWS: independent software vendors (ISVs) make software; system integrators and consulting partners design, build and migrate",
           "benefits of being an AWS Partner: partner training and certification, partner events, funding and go-to-market support, and volume-related discounts",
           "AWS Marketplace: a digital catalogue of third-party software, data and services; buy with flexible pricing (free trials, pay-as-you-go, annual, private offers), billed through the AWS bill",
           "Marketplace capabilities for buyers: cost management, governance and entitlement (control who can buy and use which products), private marketplaces",
           "AWS Professional Services: AWS's own consultants for large projects; AWS solutions architects help customers design; AWS Training and Certification",
           "choosing help: a product (Marketplace), a partner to do the work (system integrator), AWS experts (Professional Services), or Support for technical issues"],
          "a marketplace stall of software boxes with price tags and an 'added to your AWS bill' receipt; then a partner badge and an AWS Professional Services team beside a customer.",
          ["D4"]),
    ],
    "quiz": {"focus": [
        "What Basic Support includes",
        "Which plan gives a designated technical account manager",
        "Which plan is the replacement for Business Support",
        "Where to open a support case",
        "What Trusted Advisor checks",
        "AWS Health Dashboard vs service health",
        "Where to find tested migration patterns",
        "AWS Knowledge Center vs AWS re:Post",
        "ISVs vs system integrators",
        "What AWS Marketplace offers buyers",
    ]},
})

# ------------------------------------------------------------------------------------------------ 16
S.append({
    "title": "Final review and exam strategy",
    "lessons": [
        L("Service-matching drill: the CLF-C02 'which service' questions", 7,
          "Answer 'which AWS service' questions quickly by spotting the deciding requirement and ruling out look-alike services.",
          ["the method: find the one requirement that decides (audit vs configuration, threat vs vulnerability, email vs notification, cache vs database)",
           "look-alike pairs: CloudTrail vs AWS Config vs CloudWatch; GuardDuty vs Inspector vs Macie vs Detective; Shield vs WAF vs Firewall Manager; SNS vs SQS vs SES vs EventBridge",
           "more pairs: Amazon RDS vs DynamoDB vs Redshift vs ElastiCache; EBS vs instance store vs EFS vs S3; Direct Connect vs Site-to-Site VPN; CloudFront vs Global Accelerator",
           "management pairs: Trusted Advisor vs Compute Optimizer vs Cost Explorer vs Budgets; Organizations vs Control Tower; AWS Artifact vs Audit Manager",
           "AI and analytics pairs: Comprehend vs Textract vs Rekognition; Athena vs Glue vs Redshift vs Amazon Quick",
           "ten rapid-fire scenarios with the answer and the trap"],
          "a two-column flash-card wall of look-alike services, each card flipping to show the one deciding word; then a scenario with the key phrase highlighted.",
          ["D2", "D3", "D4"]),
        L("Final review: cloud concepts and security and compliance (Domains 1 and 2)", 7,
          "Recall the most tested facts and traps in Cloud Concepts and Security and Compliance before the exam.",
          ["Domain 1: the six advantages, IaaS, PaaS and SaaS, high availability vs elasticity vs agility, the six Well-Architected pillars, AWS CAF perspectives and outcomes, the 7 Rs, fixed vs variable cost, BYOL and rightsizing",
           "Domain 2: shared responsibility by service, AWS Artifact, CloudTrail, Config and CloudWatch, encryption at rest and in transit with KMS and ACM, root user tasks and protection, IAM users, groups, roles and policies, least privilege, Identity Center and federation",
           "security services: GuardDuty, Inspector, Macie, Detective, Security Hub, Shield, WAF, Firewall Manager, Trusted Advisor checks, Marketplace security products",
           "common traps: AWS compliance doesn't make your workload compliant; security groups are stateful; root can't be limited by IAM policies inside the account",
           "a last checklist for Domains 1 and 2"],
          "a two-page cheat sheet building up: a Domain 1 page with the six advantages and pillars, a Domain 2 page with the shared responsibility split and the security service map.",
          ["D1", "D2"]),
        L("Final review: technology and services, and billing, pricing and support (Domains 3 and 4)", 7,
          "Recall the most tested facts and traps in Cloud Technology and Services and in Billing, Pricing, and Support before the exam.",
          ["Domain 3: ways to work with AWS and IaC, Regions, AZs and edge locations, multi-Region reasons, compute choices, databases, VPC parts and security, Route 53, VPN vs Direct Connect, storage types and S3 classes, analytics and AI services, integration, business apps, end-user computing, developer tools, Amplify and IoT Core",
           "Domain 4: On-Demand, Savings Plans, Reserved Instances, Spot, Dedicated Hosts and Instances, Capacity Reservations, RI flexibility and sharing, data transfer costs, Pricing Calculator, Budgets, Cost Explorer, Cost and Usage Report, tags, consolidated billing",
           "support: Basic, Business Support+, Enterprise and Unified Operations; Trusted Advisor and AWS Health; documentation, Prescriptive Guidance, Knowledge Center, re:Post; Partners, Marketplace and Professional Services",
           "common traps: data in is free; Spot can be interrupted; Developer and Business Support are being retired; Cost Explorer doesn't alert, Budgets does",
           "a last checklist for Domains 3 and 4"],
          "a two-page cheat sheet: a Domain 3 page with a service map by category, and a Domain 4 page with the pricing ladder and the support staircase.",
          ["D3", "D4"]),
        R("core-exam.04", "Answering scenario questions: keywords and elimination"),
        R("core-exam.06", "Using mock tests well: review, gap list and retake"),
        R("core-exam.07", "Exam day: online proctoring checklist and time management"),
        R("core-exam.08", "After you pass: badge, LinkedIn, resume and renewals"),
    ],
    "quiz": {"focus": [
        "CloudTrail vs AWS Config",
        "GuardDuty vs Inspector",
        "SNS vs SES",
        "RDS vs DynamoDB vs Redshift",
        "Direct Connect vs Site-to-Site VPN",
        "Trusted Advisor vs Compute Optimizer",
        "Organizations vs Control Tower",
        "Which support plan for a need",
        "A shared responsibility trap",
        "A pricing model trap",
    ]},
})


OUTLINE = {
    "slug": SLUG,
    "title": "AWS Certified Cloud Practitioner (CLF-C02) Exam Prep",
    "subtitle": "Learn the AWS Cloud from the ground up, its value, security, core services, pricing and support, and pass the AWS Certified Cloud Practitioner (CLF-C02) exam",
    "level": "beginner",
    "project": "A safe AWS account you understand end to end: root MFA and a budget, a Well-Architected review, an audit trail and a "
               "least-privilege user, sample threat findings, a CloudFormation stack, a web server on EC2, a Lambda function, a "
               "DynamoDB table, a versioned S3 bucket with lifecycle rules, AI services tried in the console, SNS-to-SQS messaging "
               "and a cost estimate, all cleaned up",
    "prerequisites": [],
    "exam": {"code": "CLF-C02", "domains": [
        {"tag": "D1", "name": "Cloud Concepts", "weight": "24%"},
        {"tag": "D2", "name": "Security and Compliance", "weight": "30%"},
        {"tag": "D3", "name": "Cloud Technology and Services", "weight": "34%"},
        {"tag": "D4", "name": "Billing, Pricing, and Support", "weight": "12%"},
    ]},
    "page": {
        "description": (
            "<p>Prepare for the <strong>AWS Certified Cloud Practitioner (CLF-C02)</strong> exam with short video lessons "
            "that explain, in plain English, what the AWS Cloud is and why companies use it: the benefits of the cloud and "
            "the Well-Architected Framework, migration and cloud economics, the shared responsibility model, compliance and "
            "IAM, AWS security services, the global infrastructure, compute, databases, networking, storage, analytics and "
            "AI services, and how AWS pricing, billing and support work.</p>"
            "<p>Every section follows a domain of the official CLF-C02 exam guide (version 1.3), with each lesson tagged by "
            "domain, a 10-question quiz with explained answers and short guided labs in your own AWS account, each with a "
            "cost note and clean-up steps. It covers what is current: the new AWS Support plans, the AWS Free Tier credits, "
            "Amazon Quick and Amazon Q. It ends with a service-matching drill, a domain-by-domain review and exam-day "
            "strategy, and two full practice exams are available as a mock-test pack.</p>"
        ),
        "highlights": [
            "Follows the four domains and weights of the official CLF-C02 exam guide",
            "Short video lessons for beginners, each tagged with its exam domain",
            "A 10-question quiz with explained answers after every section",
            "13 hands-on labs in your own AWS account, with cost notes and clean-up steps",
            "Current AWS Support plans, Free Tier and pricing models explained",
            "A service-matching drill and a final review of every domain",
        ],
        "who_this_is_for": [
            "Anyone preparing for the AWS Certified Cloud Practitioner (CLF-C02) exam",
            "Beginners starting a cloud career, and people in sales, finance, project or management roles who work with AWS teams",
            "Developers and IT staff who want a solid AWS foundation before an Associate certification",
        ],
        "prerequisites": [
            "No AWS experience needed; basic IT knowledge (what a server, a database and a network are) helps",
            "An AWS account for the labs (most stay in the free usage or cost cents; every lab has clean-up steps)",
        ],
        "learning_outcomes": [
            "Explain the value of the AWS Cloud, cloud models and the six Well-Architected pillars",
            "Describe cloud adoption with AWS CAF, migration strategies and cloud economics",
            "Explain the shared responsibility model, compliance on AWS and how to protect accounts with IAM",
            "Match AWS security services to threats, vulnerabilities, data protection and edge attacks",
            "Describe the global infrastructure and choose compute, database, network and storage services",
            "Identify analytics, AI/ML, integration, business, end-user, developer and IoT services",
            "Compare pricing models and use Pricing Calculator, Budgets, Cost Explorer and consolidated billing",
            "Choose an AWS Support plan and find AWS technical resources, Partners and Marketplace products",
        ],
        "seo_title": "AWS Certified Cloud Practitioner (CLF-C02) Exam Prep",
        "seo_description": "Prepare for AWS CLF-C02: cloud concepts, shared responsibility, IAM, security services, EC2, S3, VPC, databases, pricing and support, with quizzes and labs.",
        "tools": ["Amazon EC2", "Amazon S3", "AWS IAM", "Amazon VPC", "AWS Lambda", "AWS Budgets"],
    },
    "sections": S,
    "notes": [
        "Built from the official exam guide (generator/inputs/exam-guides/aws-certified-cloud-practitioner.md, version 1.3 of 29 Oct 2026, read 23 Dec 2026): four domains 24/30/34/12%, 65 questions (50 scored), 90 minutes, pass 700, and the in-scope services list. Use the guide's product names and say 'check the current AWS documentation' for prices, quotas, Region availability and console paths.",
        "Teach the current state (checked 23 Dec 2026): AWS Support plans are Basic, Business Support+, Enterprise Support and Unified Operations; Developer Support, Business Support and Enterprise On-Ramp closed to new customers on 2 Dec 2025 and end on 1 Jan 2027. The AWS Free Tier since 15 Jul 2025 offers new accounts a free plan with credits or a paid plan, plus always-free offers. Amazon Quick is the current name for the business intelligence and AI workspace that grew out of Amazon QuickSight; Amazon Q Business closed to new customers on 31 Jul 2026; Amazon Q Developer IDE plugins reach end of support on 30 Apr 2027 (Kiro is the path). State a status in one plain sentence; never present a preview as available.",
        "The exam is foundational: questions ask what a service is, what it is for and which fits a simple scenario, plus concepts (shared responsibility, pricing models, support plans). It does not test coding, architecture design, troubleshooting or implementation. Lessons explain in plain language for beginners, with everyday analogies, and put exam traps in the reading text's Exam tips.",
        "Labs run in the learner's own AWS account in us-east-1, in the AWS Management Console (and AWS CloudShell where noted). Every lab states its cost and ends with clean-up. Never use NAT gateways, RDS instances, ElastiCache clusters, EKS clusters, OpenSearch domains, Direct Connect or paid support plans in a lab (cost). Never accept agreements in AWS Artifact or change the account's support plan in a lab.",
        "New shared lessons (registered in generator/inputs/aws-associate-shared.md, 'Planned by CB29'): write them course-neutral, with no 'in this course', no exam code and no exam framing in the video script; the reading text may end with Exam tips. Reused as written: core-exam.02, .03, .04, .06, .07, .08, aws-core.01, .02, aws-iam.01, .02, .03, .06, aws-security.05, .06, aws-ops.04, aws-compute.01-.05, aws-net.01, .02, .06, .07, .08, .09, aws-storage.01, .03-.06, aws-db.01, .03, .04, aws-int.01, .02, aws-cost.01, aws-ai.01, .02, .03, .05, and the Solutions Architect - Associate lessons .02, .06, .07, .18, .19 and .20 (each placed so its spoken 'next' topic follows it).",
    ],
    "source": "planned in a Claude session from the official exam guide; content written in Claude Code sessions (owner, 22 Dec)",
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
