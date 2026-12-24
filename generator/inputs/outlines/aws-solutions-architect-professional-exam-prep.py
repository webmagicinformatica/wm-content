"""The planned outline of AWS Certified Solutions Architect - Professional (SAP-C03) Exam Prep (wm-lms BLUEPRINT, CB24).

Planned in a Claude session from the official exam guide (generator/inputs/exam-guides/<slug>.md, read 23 Dec 2026).
SAP-C03 replaced SAP-C02 on 17 November 2026, so the course teaches SAP-C03. The owner chose (22 Dec) to have the
content written in Claude Code sessions, not by the paid API. Run once to write courses/<slug>.yaml and the lesson and
lab meta files (re-running keeps keys by title; written work is never retitled):

    python3 generator/inputs/outlines/aws-solutions-architect-professional-exam-prep.py

Shared lessons: most of the course reuses the AWS library (aws-*, the Associate courses' decision lessons and the
Security Specialty lessons). The professional-depth lessons that are missing are a new shared module, aws-arch.01-.27,
written course-neutral and registered in generator/inputs/aws-associate-shared.md so CB25 (DOP-C02) and later AWS
courses reuse them.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tools.curriculum.core import validate_outline  # noqa: E402
from tools.curriculum.library import save_outline  # noqa: E402

SLUG = "aws-solutions-architect-professional-exam-prep"
SAA = "aws-certified-solutions-architect-associate"
SCS = "aws-certified-security-specialty-exam-prep"

SHELL = "your own AWS account: the AWS console and AWS CloudShell in your browser"


def L(title, minutes, after, covers, show, exam, *, kind="course", ref=None, analogy=""):
    item = {"ref": ref, "kind": kind, "title": title, "minutes": minutes, "after": after, "covers": covers, "show": show, "exam": exam}
    if analogy:
        item["analogy"] = analogy
    return item


def N(ref, title, minutes, after, covers, show, exam, analogy=""):
    """A new shared library lesson: written course-neutral so other AWS courses can reuse it."""
    return L(title, minutes, after, covers, show, exam, kind="new", ref=ref, analogy=analogy)


def R(ref, exam=()):
    """A library lesson reused as written: its title, length and brief are the library's; only the exam tags are this
    course's. It keeps its one video (which must name no course: wm-lms P10-41)."""
    meta = json.loads((ROOT / "lessons" / ref / "meta.json").read_text(encoding="utf-8"))
    brief = meta.get("brief") or {}
    item = {"ref": ref, "kind": "reuse", "title": meta["title"], "minutes": meta["minutes"],
            **{k: brief[k] for k in ("after", "covers", "show", "analogy") if k in brief}, "exam": list(exam)}
    item.setdefault("after", meta["title"])
    if not meta.get("shared"):
        # another course's own lesson (SAA-C03, Security Specialty), listed by its key: one lesson, many courses (P10-12)
        item.update(ref=None, key=ref, kind="course")
    return item


def DV(ref, exam=()):
    """A shared lesson planned by a sibling session (CB25 registered aws-devops.* in
    generator/inputs/aws-associate-shared.md). It is listed once its meta.json is on main; until then it is left out
    and the outline says so (re-run the outline when it lands)."""
    if not (ROOT / "lessons" / ref / "meta.json").exists():
        PENDING.append(ref)
        return None
    return R(ref, exam)


PENDING: list[str] = []


def LAB(title, after_lesson, minutes, steps, done_when, cleanup, *, where=SHELL, ui="70%", env="console"):
    return {"title": title, "env": env, "where": where, "ui_share": ui, "minutes": minutes, "after_lesson": after_lesson,
            "steps": steps, "done_when": done_when, "cleanup": cleanup}


S = []

# ------------------------------------------------------------------------------------------------ 1
S.append({
    "title": "Start here: the SAP-C03 exam and a safe lab account",
    "lessons": [
        L("The SAP-C03 exam: five domains, 75 questions, 180 minutes", 7,
          "Explain how the AWS Certified Solutions Architect - Professional exam is delivered, scored and weighted, what changed from SAP-C02, and how to study for it.",
          ["who the exam is for: a solutions architect with 2 or more years designing on AWS, guiding designs across many applications and accounts",
           "format: 75 questions (65 scored, 10 unscored and unmarked), multiple choice and multiple response, 180 minutes: about 2 minutes 20 seconds a question",
           "scaled score 100-1,000 with 750 to pass, compensatory scoring, no penalty for guessing; US$300; valid 3 years; check the official certification page",
           "SAP-C03 replaced SAP-C02 on 17 November 2026: five domains instead of four, organized around the Well-Architected pillars",
           "the five domains and weights: Architecture Design and Implementation Built for the Cloud 25%, Security, Compliance, and Governance 25%, Cost-Optimized Architecture Design 15%, Resilience, Migration, and Business Continuity 15%, Operational Excellence and Automation 20%",
           "what is new: AI and ML integration (Amazon Bedrock, AgentCore, SageMaker AI endpoints), responsible AI controls, VPC Lattice, IPv6, lakehouses, post-quantum cryptography, data residency, chaos engineering, policy as code and SLOs",
           "out of scope: deep operating-system knowledge, model training and data science, forensics, writing and debugging application code",
           "professional questions are long scenarios with several valid-looking designs: read the constraint words first (LEAST operational overhead, MOST cost-effective, fewest changes)",
           "how the sections, labs, quizzes and the two full practice exams map to the five domains"],
          "the five domains as a bar chart of weights, a SAP-C02 to SAP-C03 arrow, then the course path with each section lighting up its domain.", []),
        R("core-exam.02"),
        R("core-exam.04"),
        R("aws-core.02", exam=["D1", "D3", "D5"]),
        R(f"{SAA}.02"),
    ],
    "labs": [
        LAB("Lab: Prepare your lab account: MFA, a budget, an anomaly monitor and CloudShell", 5, 15,
            ["Confirm the root user has MFA and that you sign in as an admin user (IAM Identity Center or IAM), not root.",
             "Create a monthly cost budget of a small amount (for example US$15) with email alerts at 50%, 80% and 100% of actual spend.",
             "Open Billing and Cost Management > Cost Anomaly Detection and confirm the default AWS services monitor exists (create one if not) with a daily email summary.",
             "Switch the console Region to US East (N. Virginia) us-east-1 and open AWS CloudShell.",
             "Run aws sts get-caller-identity and aws organizations describe-organization (an error just means the account is not in an organization yet) and note the result."],
            "The root user shows an MFA device, the budget lists three alerts, an anomaly monitor exists, and get-caller-identity shows your admin identity.",
            "Nothing to delete: keep the budget, the anomaly monitor and MFA for the rest of the course; they cost nothing.",
            ui="80%"),
    ],
    "quiz": {"focus": [
        "How many questions on SAP-C03 are scored and how many are unscored",
        "The passing scaled score of SAP-C03",
        "The two domains with the largest weight",
        "What compensatory scoring means for a weak domain",
        "When SAP-C03 replaced SAP-C02",
        "A topic that is out of scope for the exam",
        "Reading LEAST operational overhead vs MOST cost-effective in a scenario",
        "Eliminating answers that break a stated constraint",
        "Which Well-Architected pillar a requirement points to",
        "Why a budget alert is not a spending cap",
    ]},
})

# ------------------------------------------------------------------------------------------------ 2
S.append({
    "title": "Multi-account identity and access at scale",
    "lessons": [
        R("aws-iam.06", exam=["D2"]),
        R(f"{SCS}.13", exam=["D2"]),
        R("aws-iam.02", exam=["D2"]),
        R("aws-iam.04", exam=["D2"]),
        R(f"{SCS}.08", exam=["D2"]),
        R(f"{SCS}.09", exam=["D2"]),
        R(f"{SCS}.10", exam=["D2"]),
        R(f"{SCS}.12", exam=["D2"]),
        N("aws-arch.01", "Data perimeters on AWS: trusted identities, trusted resources and expected networks", 8,
          "Design a data perimeter for an organization with SCPs, RCPs and VPC endpoint policies, and validate it with IAM Access Analyzer.",
          ["the three perimeter questions: only trusted identities, only trusted resources, only from expected networks",
           "the condition keys that make it work: aws:PrincipalOrgID, aws:ResourceOrgID, aws:SourceVpce, aws:SourceVpc, aws:PrincipalIsAWSService, aws:ViaAWSService",
           "where each control lives: SCPs limit your principals, resource control policies (RCPs) limit access to your resources, VPC endpoint policies limit what crosses an endpoint",
           "exceptions you must allow: AWS service principals acting for you, and service-linked roles",
           "IAM Access Analyzer external access and unused access findings to find what breaks the perimeter, before and after",
           "AWS Verified Access for application access without a VPN, based on identity and device posture",
           "rolling out safely: test in a sandbox OU, then widen; deny statements with conditions, not long allow lists"],
          "three concentric rings (identities, resources, networks) around an organization, with SCP, RCP and endpoint-policy badges on each ring.", ["D2"],
          analogy="A data perimeter is a building with a guest list (identities), locked cupboards that only staff keys open (resources) and only one front door (networks)."),
    ],
    "labs": [
        LAB("Lab: Attribute-based access control with session tags and IAM Access Analyzer", 6, 25,
            ["In CloudShell create two S3 buckets with the tag project=blue and project=green (unique names with your account ID).",
             "Create an IAM role sap-abac-role that your account can assume, allowing s3:ListBucket and s3:GetObject only when aws:ResourceTag/project equals aws:PrincipalTag/project.",
             "Allow sts:TagSession in the trust policy and assume the role with --tags Key=project,Value=blue.",
             "With the temporary credentials, list both buckets' objects: the blue bucket works and the green bucket is denied.",
             "Run IAM Access Analyzer policy validation (aws accessanalyzer validate-policy) on your role policy and read any findings."],
            "The session tagged project=blue can read only the blue bucket, the green bucket returns AccessDenied, and validate-policy returns no errors.",
            "Delete the two buckets (empty them first) and the role sap-abac-role with its inline policy."),
    ],
    "quiz": {"focus": [
        "SCPs vs RCPs: whose permissions each one limits",
        "Using aws:PrincipalOrgID in a resource policy",
        "Federating a workforce with IAM Identity Center, SAML 2.0 and SCIM",
        "The external ID and the confused deputy problem",
        "Permissions boundaries vs session policies",
        "ABAC with principal tags and resource tags",
        "IAM Roles Anywhere for on-premises workloads",
        "Control Tower Account Factory and guardrails",
        "What a VPC endpoint policy can restrict",
        "Using IAM Access Analyzer to validate external access",
    ]},
})

# ------------------------------------------------------------------------------------------------ 3
S.append({
    "title": "Governance, central logging and compliance",
    "lessons": [
        R("aws-ops.02", exam=["D2"]),
        R("aws-ops.01", exam=["D2", "D5"]),
        R(f"{SCS}.14", exam=["D2"]),
        R("aws-security.01", exam=["D2"]),
        R("aws-security.02", exam=["D2"]),
        R(f"{SCS}.23", exam=["D2"]),
        R(f"{SCS}.45", exam=["D2"]),
        R(f"{SCS}.46", exam=["D2"]),
        N("aws-arch.02", "Compliance by design: data residency, sovereignty, audit trails and evidence", 8,
          "Design an architecture that keeps data in approved Regions, proves who did what, and produces audit evidence, using threat modeling to find the risks first.",
          ["data residency: deploy only to approved Regions and enforce it with an SCP on aws:RequestedRegion (with exceptions for global services) and Control Tower Region deny",
           "sovereignty controls: customer managed KMS keys (and external key stores) so you control access to the data, plus replication rules that never cross a border",
           "audit trails for regulated workloads: an organization CloudTrail trail to a locked log archive account, S3 Object Lock, CloudTrail Lake for queries, log file integrity validation",
           "audit trails for AI services: Amazon Bedrock model invocation logging to CloudWatch Logs or S3, and CloudTrail for control-plane calls",
           "evidence: AWS Artifact for AWS's own compliance reports and agreements, AWS Audit Manager to collect evidence against a framework, Config conformance packs",
           "risk assessment: threat modeling with STRIDE on a data-flow diagram, then mitigations mapped to controls",
           "the exam pattern: the answer that enforces with a preventive control and proves with a detective control"],
          "a map with approved Regions highlighted, an arrow blocked at a border by an SCP, then a log archive vault fed by CloudTrail and Bedrock logs.", ["D2"]),
    ],
    "labs": [
        LAB("Lab: Detect non-compliant resources with AWS Config rules", 2, 30,
            ["Turn on AWS Config recording for S3 buckets only (custom recording, one resource type) in us-east-1, delivering to a new S3 bucket.",
             "Add the managed rules s3-bucket-versioning-enabled and s3-bucket-server-side-encryption-enabled.",
             "Create one bucket with versioning on and one without, and wait for the evaluation (or re-evaluate the rule).",
             "Read the compliance results and the configuration timeline of the non-compliant bucket.",
             "Turn on versioning for that bucket and re-evaluate until both are compliant."],
            "Both rules show the non-compliant bucket first and COMPLIANT after you turn on versioning, and the timeline shows the change.",
            "Delete the two rules, stop and delete the configuration recorder and delivery channel, and delete the buckets (Config charges per item recorded and per rule evaluation; this lab costs a few cents)."),
    ],
    "quiz": {"focus": [
        "An organization trail and a log archive account",
        "AWS Config aggregators across accounts and Regions",
        "Delegated administrator accounts for security services",
        "Amazon Security Lake and OCSF",
        "What Security Hub CSPM adds to GuardDuty and Inspector findings",
        "Automated patching with Patch Manager",
        "Enforcing data residency with aws:RequestedRegion",
        "Logging Amazon Bedrock model invocations for audit",
        "AWS Artifact vs AWS Audit Manager",
        "Threat modeling before choosing controls",
    ]},
})

# ------------------------------------------------------------------------------------------------ 4
S.append({
    "title": "Encryption and key management",
    "lessons": [
        R("aws-security.04", exam=["D2"]),
        R(f"{SCS}.53", exam=["D2"]),
        R(f"{SCS}.54", exam=["D2"]),
        R(f"{SCS}.50", exam=["D2"]),
        R(f"{SCS}.57", exam=["D2"]),
        N("aws-arch.03", "Post-quantum cryptography on AWS: ML-KEM in TLS and ML-DSA keys in AWS KMS", 6,
          "Explain the quantum threat to today's public-key cryptography and plan a migration with hybrid ML-KEM TLS and ML-DSA signing keys in AWS KMS.",
          ["why it matters now: harvest now, decrypt later; symmetric AES-256 stays strong, RSA and elliptic-curve key exchange and signatures do not",
           "the NIST standards: ML-KEM (FIPS 203) for key establishment, ML-DSA (FIPS 204) for digital signatures",
           "hybrid post-quantum TLS: X25519 combined with ML-KEM-768; AWS KMS, ACM and Secrets Manager endpoints prefer it when the client supports it (for example the AWS Common Runtime HTTP client)",
           "ML-DSA keys in AWS KMS (ML_DSA_44, ML_DSA_65, ML_DSA_87) used through CreateKey, Sign and Verify for long-lived signatures such as firmware and documents",
           "a migration plan: inventory where public-key crypto is used, prioritise long-lived secrets and signatures, keep crypto agility, test handshake size and latency",
           "the cost: a slightly larger handshake (about 1,600 bytes more) and a little CPU, with negligible throughput impact in AWS's tests"],
          "a padlock labelled RSA cracking under a quantum symbol, then a hybrid padlock X25519 + ML-KEM, and a signing stamp labelled ML-DSA in AWS KMS.", ["D2"]),
    ],
    "labs": [
        LAB("Lab: Customer managed keys, automatic rotation and SSE-KMS", 3, 25,
            ["Create a symmetric customer managed key sap-data-key with a key policy that lets your admin role administer it and use it.",
             "Turn on automatic key rotation and set the rotation period to 365 days; read the next rotation date.",
             "Create an S3 bucket with default encryption SSE-KMS using sap-data-key and S3 Bucket Keys on.",
             "Upload a file from CloudShell and run aws s3api head-object to see the key ID used.",
             "Find the GenerateDataKey or Decrypt event for your upload in CloudTrail Event history."],
            "head-object shows SSEKMSKeyId of sap-data-key, rotation is enabled with a 365-day period, and CloudTrail shows the KMS call.",
            "Empty and delete the bucket, then schedule deletion of sap-data-key with the 7-day minimum waiting period (a key costs about US$1 a month, prorated)."),
    ],
    "quiz": {"focus": [
        "Key policies vs IAM policies for AWS KMS",
        "Automatic rotation of customer managed keys",
        "Multi-Region keys and when to use them",
        "External key stores and custom key stores",
        "When AWS CloudHSM is required instead of AWS KMS",
        "Enforcing TLS with aws:SecureTransport",
        "AWS Private CA for internal certificates",
        "Secrets Manager rotation across accounts",
        "Hybrid post-quantum TLS with ML-KEM",
        "ML-DSA signing keys in AWS KMS",
    ]},
})

# ------------------------------------------------------------------------------------------------ 5
S.append({
    "title": "Network architecture at scale: hybrid, multi-VPC and global",
    "lessons": [
        R("aws-net.12", exam=["D1"]),
        N("aws-arch.04", "Resilient hybrid connectivity: Direct Connect resiliency models, VPN backup and AWS Cloud WAN", 8,
          "Design hybrid and multi-Region connectivity that survives a device, location or Region failure, and choose between Transit Gateway and AWS Cloud WAN.",
          ["Direct Connect building blocks: dedicated and hosted connections, LAGs, private, public and transit virtual interfaces, Direct Connect gateways",
           "resiliency models: development (one connection), high resiliency (two locations), maximum resiliency (two connections at each of two locations), and the Resiliency Toolkit",
           "Site-to-Site VPN as a backup path over the internet, BGP route preference (AS path, longest prefix) and accelerated VPN",
           "Transit Gateway as the regional hub: route tables for segmentation, inter-Region peering, appliance mode",
           "AWS Cloud WAN: a global network defined by a core network policy, segments and attachments, for many Regions and sites",
           "encryption on private links: MACsec on dedicated connections, or IPsec VPN over Direct Connect",
           "choosing: one or two Regions with a few VPCs, Transit Gateway; a global network with segments and central policy, Cloud WAN"],
          "an on-premises data centre with two Direct Connect locations and a dashed VPN backup, joining a Transit Gateway, then zooming out to a Cloud WAN globe with segments.", ["D1", "D4"]),
        R("aws-net.14", exam=["D1"]),
        R("aws-net.11", exam=["D1", "D3"]),
        N("aws-arch.05", "IP planning at scale: Amazon VPC IPAM, subnet strategy and IPv6 dual stack", 7,
          "Plan non-overlapping address space for many accounts with VPC IPAM, design subnet tiers, and move workloads to dual stack and IPv6.",
          ["why overlapping CIDRs hurt: peering, Transit Gateway and hybrid routing need unique ranges",
           "Amazon VPC IP Address Manager: pools per Region and environment, allocation rules, sharing pools with AWS RAM, compliance and usage monitoring",
           "subnet strategy: public, private and isolated tiers in every AZ, sized for growth (EKS pods and Lambda ENIs use many addresses)",
           "IPv6 on AWS: Amazon-provided /56 per VPC and /64 per subnet, IPv6 is global unicast so there is no NAT; the egress-only internet gateway for outbound-only",
           "dual stack migration: add IPv6 CIDRs, update route tables, security groups and NACLs, enable dual-stack load balancers and endpoints, then IPv6-only subnets where supported, with DNS64 and NAT64 for IPv4-only destinations",
           "the cost angle: public IPv4 addresses are charged per hour, IPv6 addresses are not"],
          "an IPAM pool tree splitting a top-level range into Regions and environments, then a dual-stack subnet with an egress-only gateway.", ["D1", "D3"]),
        R(f"{SCS}.39", exam=["D1", "D2"]),
        R(f"{SCS}.40", exam=["D1"]),
        R(f"{SAA}.14", exam=["D1"]),
        R("aws-net.13", exam=["D1", "D4"]),
    ],
    "labs": [
        LAB("Lab: A dual-stack VPC with an egress-only internet gateway", 5, 30,
            ["Create a VPC sap-dual with IPv4 CIDR 10.20.0.0/16 and an Amazon-provided IPv6 CIDR block.",
             "Create one public and one private subnet in different AZs, each with an IPv4 /24 and an IPv6 /64.",
             "Attach an internet gateway with routes 0.0.0.0/0 and ::/0 for the public subnet; create an egress-only internet gateway and route ::/0 to it from the private subnet.",
             "Create a VPC Reachability Analyzer path from the private subnet's network interface (launch a t3.micro or use an ENI) to the internet gateway and read why it is or isn't reachable.",
             "Compare the two route tables and explain which traffic can start from the internet."],
            "The VPC has an IPv6 /56, both subnets have /64s, the private route table sends ::/0 to the egress-only gateway, and the Reachability Analyzer result explains the path.",
            "Terminate any instance, delete the analysis and path, detach and delete both gateways, then delete the subnets and the VPC (each analysis costs US$0.10; a t3.micro for a few minutes costs cents)."),
    ],
    "quiz": {"focus": [
        "Direct Connect maximum resiliency",
        "A VPN as backup for Direct Connect and BGP route preference",
        "Transit Gateway route tables for segmentation",
        "When AWS Cloud WAN fits better than Transit Gateway",
        "Hybrid DNS with Route 53 Resolver endpoints and forwarding rules",
        "PrivateLink vs VPC peering for sharing a service",
        "VPC IPAM pools to avoid overlapping CIDRs",
        "The egress-only internet gateway",
        "Centralized inspection with AWS Network Firewall",
        "Global Accelerator vs CloudFront for a multi-Region app",
    ]},
})

# ------------------------------------------------------------------------------------------------ 6
S.append({
    "title": "Containers, microservices and multi-tenant design",
    "lessons": [
        R(f"{SAA}.10", exam=["D1"]),
        R("aws-compute.05", exam=["D1"]),
        N("aws-arch.06", "Ingress and image hygiene for containers: ALB, NLB, API Gateway, the AWS Load Balancer Controller and Amazon ECR", 7,
          "Design ingress for container and serverless workloads, and keep container images safe and tidy in Amazon ECR, across accounts and Regions.",
          ["the ingress question: what sits between clients and the containers or functions, and which features it must give (routing, TLS, auth, static IPs, throttling)",
           "ingress choices: Application Load Balancer for HTTP routing, Network Load Balancer for TCP, UDP and static IPs, API Gateway for API features; the AWS Load Balancer Controller creates them from Kubernetes Ingress and Service objects",
           "Amazon ECR: scan on push and enhanced scanning with Amazon Inspector, immutable tags, lifecycle policies that expire old images, cross-Region and cross-account replication",
           "internal vs internet-facing load balancers, one ALB shared by many services with IngressGroups, and VPC Lattice or Service Connect for east-west traffic instead",
           "optimizing for the usage pattern: NLB for millions of connections and long-lived TCP, ALB for path and host routing, HTTP APIs for cheap simple APIs, REST APIs for usage plans, caching and request validation",
           "the exam pattern: match the ingress to the protocol and the features asked for, and avoid an extra hop that adds cost and latency"],
          "clients on the left, ALB, NLB and API Gateway as three doors, Kubernetes Ingress objects turning into load balancers through the controller, and an ECR repository with a scan badge.", ["D1"]),
        DV("aws-devops.21", exam=["D1", "D5"]),
        N("aws-arch.07", "Service-to-service networking: Amazon VPC Lattice and Amazon ECS Service Connect", 7,
          "Choose between Amazon VPC Lattice and ECS Service Connect to connect, secure and observe microservices across VPCs and accounts.",
          ["the problem: many services in many VPCs and accounts need discovery, routing, auth and metrics without a mesh of peering",
           "VPC Lattice: service networks, services, target groups (instances, IPs, Lambda, ALB, ECS, EKS), listeners and rules",
           "VPC Lattice auth policies with IAM (SigV4) for zero-trust service-to-service calls, shared across accounts with AWS RAM",
           "ECS Service Connect: a namespace in AWS Cloud Map, a managed proxy in each task, short names, retries and per-service metrics in CloudWatch",
           "how they differ: Lattice works across VPCs, accounts and compute types; Service Connect is for ECS services in one namespace",
           "where App Mesh went: AWS App Mesh is discontinued (end of support 30 September 2026); migrate to Service Connect or VPC Lattice"],
          "services in three VPCs joined to one VPC Lattice service network, then a side panel of ECS tasks with Service Connect proxies.", ["D1"]),
        N("aws-arch.08", "Multi-tenant SaaS architectures: silo, pool and bridge isolation", 8,
          "Design tenant isolation for a SaaS application, and choose silo, pool or bridge models per tier.",
          ["the three models: silo (resources per tenant), pool (shared resources with tenant context), bridge (a mix per tier)",
           "carrying tenant context: tenant ID as a custom claim in Amazon Cognito tokens, validated at API Gateway or the service",
           "enforcing isolation in pooled data: DynamoDB partition keys with IAM conditions (dynamodb:LeadingKeys), PostgreSQL row-level security, S3 prefixes per tenant",
           "tenant-specific encryption: a KMS key per tenant or encryption context with the tenant ID",
           "account-per-tenant silos for strict isolation, managed with Organizations and automated onboarding",
           "noisy neighbours: per-tenant throttling with usage plans, and per-tenant cost tracking with tags or metrics"],
          "three side-by-side stacks labelled silo, pool and bridge, then a token carrying tenant_id flowing through API Gateway to a pooled table.", ["D1", "D2"]),
        R(f"{SAA}.23", exam=["D1"]),
    ],
    "labs": [
        LAB("Lab: Amazon ECR scanning and lifecycle policies", "aws-arch.06", 25,
            ["Create a private ECR repository sap-images with scan on push and tag immutability turned on.",
             "In CloudShell build a tiny image (FROM public.ecr.aws/docker/library/alpine:3 with one RUN echo) and push two tags, v1 and v2.",
             "Read the scan findings for both images.",
             "Add a lifecycle policy that keeps only the 1 most recent tagged image, and preview it with a lifecycle policy dry run.",
             "Try to push v2 again with different content and see the immutable-tag error."],
            "The repository shows scan results, the lifecycle preview marks v1 for expiry, and re-pushing v2 fails because tags are immutable.",
            "Delete the repository with --force (storage of a few MB costs a fraction of a cent)."),
    ],
    "quiz": {"focus": [
        "Choosing ECS, EKS or Lambda for a workload",
        "Fargate vs EC2 capacity for containers",
        "Horizontal Pod Autoscaler vs Cluster Autoscaler or Karpenter",
        "Scaling a worker service on queue depth",
        "ALB vs NLB vs API Gateway as ingress",
        "ECR enhanced scanning and lifecycle policies",
        "VPC Lattice service networks across accounts",
        "ECS Service Connect vs VPC Lattice",
        "Silo vs pool tenant isolation",
        "Carrying tenant context in Cognito tokens",
    ]},
})

# ------------------------------------------------------------------------------------------------ 7
S.append({
    "title": "Event-driven, serverless and real-time architectures",
    "lessons": [
        R(f"{SAA}.11", exam=["D1"]),
        N("aws-arch.09", "Messaging guarantees: delivery, ordering and idempotency with SQS, SNS, EventBridge and Kinesis", 8,
          "Design event-driven systems that handle duplicates and ordering correctly, and pick the service whose guarantees match the requirement.",
          ["at-least-once delivery is the norm: SQS standard, SNS, EventBridge and Lambda retries can all deliver twice",
           "ordering: SQS FIFO orders within a message group ID; Kinesis Data Streams orders within a shard by partition key; SNS FIFO topics fan out to FIFO queues",
           "deduplication: SQS FIFO deduplication ID within a 5-minute window, versus true idempotency in the consumer",
           "idempotent consumers: an idempotency key stored with a DynamoDB conditional write, or Powertools for AWS Lambda idempotency",
           "throughput trade-offs: FIFO throughput limits and high-throughput mode, more message groups or shards for parallelism",
           "choosing: commands to one worker (SQS), fan-out (SNS), routing by content and SaaS events (EventBridge), ordered replayable streams (Kinesis)"],
          "two lanes of envelopes: one arriving twice and caught by an idempotency table, one ordered by message group, with service badges for each pattern.", ["D1"],
          analogy="Idempotency is a cloakroom ticket: hand in the same ticket twice and you still get one coat."),
        N("aws-arch.10", "Durable workflows: AWS Step Functions and Lambda durable functions", 7,
          "Choose between Step Functions Standard, Express and Lambda durable functions for multi-step workflows that must survive failures and long waits.",
          ["durable execution: a workflow that remembers completed steps and resumes after a failure or a wait",
           "Step Functions Standard: exactly-once workflow execution, up to one year, visual history; Express: at-least-once, up to 5 minutes, high volume, cheaper",
           "Step Functions patterns: retries with backoff, catch, the saga pattern for compensation, wait for a task token (callback), Distributed Map for large datasets",
           "Lambda durable functions: write the workflow as code with steps and waits; checkpoint and replay; total execution up to one year while each invocation is up to 15 minutes; code must be deterministic",
           "choosing: Step Functions for visual orchestration across many services and many teams; durable functions when developers want the workflow in one function's code",
           "cost: Standard is priced per state transition, Express per request and duration, durable functions per Lambda invocation and duration"],
          "a workflow diagram with a failure in step 3, then a replay that skips completed steps 1 and 2 from checkpoints.", ["D1", "D3"]),
        N("aws-arch.11", "Cross-account and cross-Region event routing with Amazon EventBridge", 7,
          "Route events between accounts and Regions with EventBridge event buses, resource policies and rules, for central processing and multi-Region designs.",
          ["custom event buses, rules and targets; an event bus in another account or Region as a target",
           "resource-based policies on the receiving bus, often with aws:PrincipalOrgID",
           "IAM roles for cross-account and cross-Region targets",
           "patterns: a central event bus in a shared services account, fan-in of security events, forwarding to a DR Region",
           "global endpoints for EventBridge: automatic failover of event ingestion between two Regions with a Route 53 health check, and replication",
           "archives and replay, schema registry, and dead-letter queues on targets"],
          "events flowing from three workload accounts into a central bus, then onward to a second Region through a global endpoint.", ["D1", "D4"]),
        N("aws-arch.12", "Edge and real-time patterns: CloudFront Functions, Lambda@Edge and WebSocket APIs", 7,
          "Pick the right edge compute for a latency requirement and design real-time push with API Gateway WebSocket APIs and publish-subscribe.",
          ["CloudFront Functions: lightweight JavaScript at edge locations for viewer request and response, sub-millisecond, header rewrites, redirects, simple auth tokens, key value store",
           "Lambda@Edge: Node.js or Python at regional edge caches for all four event types, network calls and larger packages, deployed from us-east-1",
           "choosing between them, and when the origin should do the work instead",
           "API Gateway WebSocket APIs: $connect, $disconnect and route keys, storing connection IDs in DynamoDB, pushing with the @connections API",
           "fan-out for real time: publish once (SNS or EventBridge), push to many connections; AWS AppSync for GraphQL subscriptions and Events",
           "scaling and cost notes: connection minutes and message counts, idle timeouts"],
          "a globe with edge locations running small functions, then a chat app where messages fan out through a WebSocket API to many browsers.", ["D1"]),
    ],
    "labs": [
        LAB("Lab: Ordered, de-duplicated events with EventBridge and an SQS FIFO queue", 2, 25,
            ["Create an SQS FIFO queue sap-orders.fifo with content-based deduplication turned on.",
             "From CloudShell send four messages with aws sqs send-message: two customers (message group IDs customer-1 and customer-2), two orders each, then send one of them again with the same body.",
             "Receive the messages and check that each customer's orders arrive in order and the repeated message was not delivered twice.",
             "Create a custom event bus sap-bus and a rule matching source orders.app that targets the FIFO queue with the static message group ID orders and an input transformer that sends only $.detail (every event has a unique id, so the whole event would never de-duplicate); let the console add the queue policy.",
             "Put the same order event twice with aws events put-events and confirm that only one message arrives."],
            "Per customer, the four direct messages arrive in order with no duplicate, and the two identical events produce one message.",
            "Delete the rule, the event bus and the queue (a few hundred requests cost a fraction of a cent)."),
    ],
    "quiz": {"focus": [
        "Ordering with SQS FIFO message groups",
        "Ordering with Kinesis partition keys",
        "Why consumers must be idempotent",
        "Step Functions Standard vs Express",
        "When to use Lambda durable functions",
        "The saga pattern for compensation",
        "Cross-account EventBridge with a bus resource policy",
        "EventBridge global endpoints",
        "CloudFront Functions vs Lambda@Edge",
        "Pushing to clients with API Gateway WebSocket APIs",
    ]},
})

# ------------------------------------------------------------------------------------------------ 8
S.append({
    "title": "Data, storage, databases and analytics",
    "lessons": [
        R(f"{SAA}.13", exam=["D1"]),
        R("aws-db.02", exam=["D1", "D4"]),
        R("aws-db.03", exam=["D1", "D4"]),
        R("aws-storage.05", exam=["D1"]),
        R(f"{SAA}.18", exam=["D1"]),
        R(f"{SAA}.19", exam=["D1"]),
        N("aws-arch.13", "Lakehouses and data sharing: Apache Iceberg, AWS Lake Formation, Redshift Spectrum and AWS Clean Rooms", 8,
          "Design a lakehouse on Amazon S3 with open table formats and fine-grained access, and share data across accounts and partners without copying it.",
          ["data lake vs warehouse vs lakehouse: open files in S3 with table features (transactions, schema evolution, time travel)",
           "Apache Iceberg tables on S3 and Amazon S3 Tables (managed Iceberg tables with automatic compaction), cataloged in the AWS Glue Data Catalog",
           "querying in place: Amazon Athena, Amazon Redshift Spectrum, Amazon EMR and AWS Glue jobs on the same tables",
           "AWS Lake Formation: column, row and cell-level permissions, LF-Tags for tag-based access, cross-account sharing through AWS RAM",
           "Amazon Redshift data sharing for live, read-only sharing between warehouses",
           "AWS Clean Rooms: analyse combined data with a partner without either side seeing the other's raw rows, with analysis rules and differential privacy",
           "choosing: share inside the organization with Lake Formation; collaborate with another company in Clean Rooms"],
          "an S3 lake with Iceberg tables, a Glue catalog above, Athena, Redshift and EMR querying it, Lake Formation as a gate, and a Clean Rooms bridge to a partner.", ["D1", "D2"]),
        R(f"{SAA}.20", exam=["D1"]),
    ],
    "labs": [
        LAB("Lab: An Apache Iceberg table with Amazon Athena", 7, 30,
            ["Create an S3 bucket for data and one for Athena query results; set the results location in the Athena workgroup.",
             "Create a Glue database sap_lake and an Iceberg table orders (order_id string, customer string, amount double, ts timestamp) with LOCATION on your bucket and TBLPROPERTIES ('table_type'='ICEBERG').",
             "INSERT a few rows, then UPDATE one amount and DELETE one row.",
             "Query the table history with SELECT * FROM \"orders$history\" and run a time-travel query FOR TIMESTAMP AS OF before your update.",
             "Look at the S3 prefix to see the data and metadata files Iceberg wrote."],
            "The current query shows the updated rows, the time-travel query shows the original values, and the history lists several snapshots.",
            "DROP TABLE orders, DROP DATABASE sap_lake, then empty and delete both buckets (Athena charges per data scanned: this lab scans kilobytes, well under a cent)."),
    ],
    "quiz": {"focus": [
        "Choosing a database by access pattern",
        "Aurora Global Database for cross-Region reads and DR",
        "DynamoDB global tables and conflict handling",
        "EFS vs FSx for a shared file workload",
        "Kinesis Data Streams vs Amazon MSK",
        "What Apache Iceberg adds to a data lake",
        "Lake Formation fine-grained permissions",
        "Redshift Spectrum vs loading into Redshift",
        "Sharing data across accounts without copies",
        "When AWS Clean Rooms fits",
    ]},
})

# ------------------------------------------------------------------------------------------------ 9
S.append({
    "title": "AI and ML in the architecture",
    "lessons": [
        R("aws-ai.04", exam=["D1"]),
        N("aws-arch.14", "Architecting generative AI on AWS: multi-account Amazon Bedrock, RAG and agents", 8,
          "Design how generative AI fits into an enterprise architecture: where Amazon Bedrock runs, how accounts reach it, and when to use RAG or agents.",
          ["integration patterns: direct calls to Bedrock from an application, a central AI gateway account behind API Gateway, or per-team access",
           "multi-account deployment: a shared AI platform account, cross-account roles, application inference profiles for cost and quota per team, SCPs that allow only approved models and Regions",
           "private access with VPC interface endpoints for Bedrock, and data that never leaves the Region (or cross-Region inference within a geography)",
           "RAG architecture: ingestion (parse, chunk, embed), a vector store (OpenSearch Serverless, Aurora PostgreSQL pgvector, S3 Vectors), retrieval and grounding",
           "agent architecture: Amazon Bedrock AgentCore Runtime, Gateway for tools, Memory, Identity, with Knowledge Bases as a tool",
           "choosing: prompt only, RAG for private knowledge that changes, agents when the model must take actions, fine-tuning rarely"],
          "a multi-account diagram: workload accounts calling an AI platform account through endpoints, with a RAG pipeline and an agent runtime inside.", ["D1", "D2"]),
        R("aws-ai.06", exam=["D1"]),
        R("aws-ai.14", exam=["D1", "D2"]),
        N("aws-arch.15", "ML inference on Amazon SageMaker AI: real-time, serverless, asynchronous and batch", 7,
          "Pick the SageMaker AI inference option that fits a model's latency, traffic pattern, payload size and cost, and scale it safely.",
          ["real-time endpoints: always-on instances, auto scaling on invocations per instance, multi-model and multi-container endpoints, inference components",
           "serverless inference: scales to zero, pay per use, cold starts, memory sizes; for spiky low traffic",
           "asynchronous inference: queued requests, large payloads up to 1 GB, long processing, scale to zero, SNS notifications",
           "batch transform: offline scoring of a whole dataset, no endpoint left running",
           "safe deployment: blue/green with canary or linear traffic shifting and auto rollback on alarms, shadow tests",
           "monitoring: Model Monitor for data and model quality drift, CloudWatch latency and error metrics"],
          "four lanes for the inference options with latency and cost dials, then a canary traffic shift between two endpoint variants.", ["D1", "D3"]),
        R("aws-ai.09", exam=["D2"]),
        N("aws-arch.16", "Governing AI applications: AgentCore Identity, human approval and AI audit trails", 7,
          "Put access controls, human oversight and audit logging around generative and agentic AI applications.",
          ["the risks: agents acting with too much power, prompt injection through tools, unlogged decisions",
           "Amazon Bedrock AgentCore Identity: agent identities, inbound auth for who may call the agent, outbound auth to tools with OAuth or API keys from a token vault, acting on behalf of a user",
           "least privilege for tools: each tool behind AgentCore Gateway with its own permissions; Bedrock Guardrails on inputs and outputs, and organization-wide guardrail enforcement",
           "human oversight: a Step Functions workflow that waits for a task token while a person approves a high-impact action, with a timeout and a safe default",
           "audit: model invocation logging, CloudTrail for API calls, AgentCore Observability traces, and retention rules for prompts that contain personal data",
           "the exam pattern: approval for irreversible actions, guardrails for content, IAM and identity for access"],
          "an agent box with arrows to tools, each through a gate; one arrow paused at a person with an Approve button; logs flowing into an audit store.", ["D2"]),
        R("aws-ai.15", exam=["D5"]),
    ],
    "labs": [
        LAB("Lab: An Amazon Bedrock guardrail and model invocation logging", 7, 30,
            ["In Amazon Bedrock settings, turn on model invocation logging to a new CloudWatch Logs log group (text data only).",
             "Create a guardrail sap-guardrail with a denied topic (for example investment advice), a PII filter that masks email addresses, and a prompt attack filter.",
             "In the playground, choose an Amazon Nova Lite model with sap-guardrail and send one normal prompt, one prompt asking for investment advice, and one containing an email address.",
             "Read the guardrail trace for each prompt to see which policy acted.",
             "Open the log group and find the three invocations."],
            "The investment prompt is blocked with your message, the email is masked, the normal prompt answers, and the log group shows the invocations.",
            "Delete the guardrail, turn off invocation logging and delete the log group (a few short Nova Lite calls cost well under a cent)."),
    ],
    "quiz": {"focus": [
        "A central AI platform account for Amazon Bedrock",
        "Application inference profiles for cost per team",
        "Restricting models and Regions with SCPs",
        "Choosing a vector store for RAG",
        "When an agent is better than RAG",
        "SageMaker AI serverless vs asynchronous inference",
        "Canary deployments for SageMaker AI endpoints",
        "AgentCore Identity for outbound tool access",
        "Human approval with a Step Functions task token",
        "Bedrock Guardrails and model invocation logging",
    ]},
})

# ------------------------------------------------------------------------------------------------ 10
S.append({
    "title": "Cost-optimized architecture design",
    "lessons": [
        R("aws-compute.02", exam=["D3"]),
        R(f"{SAA}.24", exam=["D3"]),
        R(f"{SAA}.26", exam=["D3"]),
        N("aws-arch.17", "Cost allocation at scale: tag policies, cost categories, split cost allocation and chargeback", 7,
          "Design cost visibility for many accounts and teams with enforced tags, cost categories, showback and chargeback, and alerts on anomalies.",
          ["a tagging strategy: a few required keys (cost-center, project, environment, owner), consistent values, activated as cost allocation tags",
           "enforcing tags: tag policies in AWS Organizations, SCPs that deny untagged creates, AWS Config required-tags rule",
           "AWS Cost Categories: rules that group accounts, tags and services into business units, with split charges for shared costs",
           "split cost allocation data for Amazon ECS and Amazon EKS: cost per task or pod",
           "AI cost: token usage per team with application inference profiles and their tags, and CloudWatch metrics for Bedrock tokens",
           "reporting: Cost Explorer, AWS Data Exports (CUR 2.0) to S3 queried with Athena, showback dashboards; AWS Budgets actions and Cost Anomaly Detection for alerts"],
          "a bill split into coloured slices by cost category, with tags as labels, then a budget gauge and an anomaly spike alert.", ["D3"]),
        N("aws-arch.18", "Cutting database, storage and observability costs: Aurora I/O-Optimized, Database Savings Plans, gp3 and log retention", 8,
          "Choose capacity modes, commitments, storage classes and retention settings that cut the cost of databases, storage, backups and observability.",
          ["databases: DynamoDB on-demand vs provisioned with auto scaling and reserved capacity, RDS reserved instances, Aurora Serverless v2, Aurora I/O-Optimized when I/O is more than about a quarter of the bill",
           "Database Savings Plans (since December 2025): a 1-year hourly commitment across Aurora, RDS, DynamoDB, ElastiCache and other database services; not stacked with RIs for the same usage",
           "block storage: gp3 sets IOPS and throughput separately and costs less than gp2; io2 only for sustained high IOPS",
           "object and file storage: S3 Intelligent-Tiering, lifecycle rules to Glacier classes, EFS lifecycle to Infrequent Access and Archive",
           "backups: AWS Backup lifecycle to cold storage, Amazon Data Lifecycle Manager for EBS snapshots and AMIs, snapshot archive",
           "observability: log retention periods, the Infrequent Access log class, filtering before ingestion, metric filters instead of custom metrics, sampling traces"],
          "a cost dashboard with five dials (database, block, object, backup, logs) each turned down by one setting.", ["D3"]),
        R("aws-ai.17", exam=["D3"]),
    ],
    "labs": [
        LAB("Lab: Cost allocation tags, a cost category and a team budget", 4, 25,
            ["Tag two resources you already have (for example an S3 bucket and a log group) with cost-center=research and cost-center=platform.",
             "In Billing and Cost Management, activate cost-center as a user-defined cost allocation tag (new tags can take up to 24 hours to appear).",
             "Create a cost category sap-teams with two rules: cost-center research -> Research, everything else -> Platform.",
             "Create a monthly budget filtered to the cost category value Research with an 80% forecasted alert.",
             "Open Cost Explorer, group by the cost category and note what you see (new categories fill in over the next day)."],
            "The tag is listed as active (or pending), the cost category has two rules, and the budget is filtered to Research with a forecast alert.",
            "Delete the budget and the cost category and keep or remove the tags (none of these features cost anything)."),
    ],
    "quiz": {"focus": [
        "Compute Savings Plans vs EC2 Instance Savings Plans vs Reserved Instances",
        "Spot Instances and Fargate Spot for interruptible work",
        "Graviton for price performance",
        "Cutting NAT gateway and inter-AZ data transfer costs",
        "Enforcing tags with tag policies and SCPs",
        "Cost categories for showback and chargeback",
        "Aurora I/O-Optimized vs Standard",
        "Database Savings Plans",
        "gp3 vs gp2 volumes",
        "Bedrock batch inference and prompt caching to cut AI cost",
    ]},
})

# ------------------------------------------------------------------------------------------------ 11
S.append({
    "title": "Migration and modernization",
    "lessons": [
        N("aws-arch.19", "Planning a large migration: discovery, portfolio assessment, the 7 Rs and migration waves", 8,
          "Plan a migration of hundreds of applications: discover servers and dependencies, assess the portfolio, choose a strategy per application and group them into waves.",
          ["the migration phases: assess, mobilize, migrate and modernize; a business case first",
           "discovery: agentless and agent-based collection of servers, utilization and network dependencies, and AWS Transform's discovery and assessment features (AWS Migration Hub is closed to new customers)",
           "the 7 Rs: retire, retain, rehost, relocate, repurchase, replatform, refactor, and the signals that point to each",
           "dependency mapping and move groups: applications that talk constantly move together",
           "migration waves: start with low-risk apps, build a factory, a landing zone ready before the first wave",
           "the exam pattern: least effort for many servers (rehost), managed services to cut operations (replatform), new features or scale (refactor)"],
          "a portfolio grid of application cards sorted into seven columns labelled with the 7 Rs, then grouped into wave 1, 2 and 3 lanes.", ["D4"]),
        N("aws-arch.20", "Rehosting and modernizing with AWS Transform: Transform MGN, VMware, mainframe and .NET", 8,
          "Use AWS Transform MGN to rehost servers with minimal downtime, and know how AWS Transform helps modernize VMware, mainframe and .NET workloads.",
          ["AWS Transform MGN (formerly AWS Application Migration Service): agent on the source, continuous block-level replication, a staging area, test and cutover launches",
           "cutover with minimal downtime: replication lag near zero, a short final sync, launch templates and post-launch actions",
           "AWS Transform for VMware: discovery, network translation and wave planning for VMware estates",
           "AWS Transform for mainframe: analysing COBOL code, decomposing it and refactoring to Java, or replatforming",
           "AWS Transform for .NET: porting .NET Framework applications to cross-platform .NET on Linux",
           "databases alongside: AWS DMS with full load plus change data capture, AWS SCT and DMS Schema Conversion for engine changes"],
          "a server on premises replicating blocks into a staging subnet, then a test launch and a cutover launch, with AWS Transform agents for VMware, mainframe and .NET.", ["D4"]),
        R(f"{SAA}.21", exam=["D4"]),
        R(f"{SAA}.22", exam=["D1", "D4"]),
        N("aws-arch.21", "Modernizing legacy integration: Amazon MQ, API façades and the strangler fig pattern", 7,
          "Modernize a legacy system step by step: put an API façade in front of it, move features to new services with the strangler fig pattern, and keep old messaging working with Amazon MQ.",
          ["why big-bang rewrites fail, and incremental modernization instead",
           "the strangler fig pattern: route each feature through a façade (API Gateway or an ALB), move one route at a time to a new service, retire the old code",
           "an anti-corruption layer: Lambda or a small service that transforms old data formats into the new model",
           "Amazon MQ for existing apps that speak JMS, AMQP, MQTT, OpenWire or STOMP: lift the broker without rewriting clients, then bridge to SQS or EventBridge",
           "decomposing into microservices by business capability, with events between them",
           "replatforming to managed services (RDS, Aurora, ECS, Lambda) to cut operational overhead"],
          "a legacy monolith box with a façade in front; routes peel off one by one to new services, like a vine growing around a tree.", ["D1", "D4"],
          analogy="A strangler fig grows around an old tree until the tree can be removed: the new system grows around the old one the same way."),
    ],
    "quiz": {"focus": [
        "Choosing between rehost, replatform and refactor",
        "Discovering dependencies before planning waves",
        "Move groups and migration waves",
        "How AWS Transform MGN replicates servers",
        "Minimal-downtime cutover",
        "DMS full load plus CDC",
        "When to use AWS SCT or DMS Schema Conversion",
        "Choosing DataSync, Transfer Family, Storage Gateway or Snowball",
        "The strangler fig pattern with an API façade",
        "When Amazon MQ fits instead of Amazon SQS",
    ]},
})

# ------------------------------------------------------------------------------------------------ 12
S.append({
    "title": "Resilience, disaster recovery and business continuity",
    "lessons": [
        R(f"{SAA}.15", exam=["D4"]),
        R(f"{SAA}.16", exam=["D4"]),
        DV("aws-devops.23", exam=["D4"]),
        N("aws-arch.22", "Disaster recovery at scale: AWS Elastic Disaster Recovery, Application Recovery Controller and AWS Resilience Hub", 8,
          "Design, assess and test multi-Region disaster recovery that meets an RTO and RPO, with continuous replication, controlled failover and regular validation.",
          ["matching strategy to RTO and RPO and cost: backup and restore, pilot light, warm standby, multi-site active-active",
           "AWS Elastic Disaster Recovery: continuous block-level replication of servers to a low-cost staging area, recovery in minutes, drills without disrupting replication, failback",
           "Amazon Application Recovery Controller: routing controls for manual, reliable failover, readiness checks, zonal shift and zonal autoshift for AZ impairments, Region switch plans",
           "Route 53 health checks and failover records, and AWS Global Accelerator for fast traffic moves",
           "AWS Resilience Hub: define the RTO and RPO policy, assess the application, get recommendations and runbooks, track drift",
           "multi-cluster containers: EKS or ECS clusters in two Regions with images replicated in ECR and GitOps or pipelines keeping them in sync",
           "a DR runbook with Systems Manager Automation, tested on a schedule"],
          "two Regions side by side with a replication arrow, an Application Recovery Controller switch flipping traffic, and a Resilience Hub scorecard.", ["D4"]),
        R("aws-ops.15", exam=["D3", "D4"]),
        N("aws-arch.23", "Chaos engineering and ransomware protection: AWS Fault Injection Service, Object Lock and snapshot lock", 7,
          "Prove resilience with controlled experiments in AWS Fault Injection Service, and protect backups and data from ransomware and accidental deletion.",
          ["chaos engineering: a steady-state hypothesis, a small blast radius, stop conditions, and learning from the result",
           "AWS Fault Injection Service: experiment templates with actions (stop instances, inject CPU stress, network disruption, AZ power interruption scenarios), targets and CloudWatch alarm stop conditions",
           "measuring recovery: time to detect and time to recover, from alarms and Route 53 health checks",
           "ransomware protection: immutable copies that even an administrator cannot delete",
           "S3 Object Lock (governance vs compliance mode, legal hold), Amazon EBS snapshot lock, AWS Backup Vault Lock and logically air-gapped vaults",
           "a separate backup account with its own credentials and restore tests"],
          "an experiment dial turning up a fault on one AZ while a dashboard holds its steady state, then a vault with a lock icon that a deletion arrow bounces off.", ["D4", "D5"]),
    ],
    "labs": [
        LAB("Lab: A controlled experiment with AWS Fault Injection Service", "aws-arch.23", 35,
            ["Create a launch template for a t3.micro (Amazon Linux) and an Auto Scaling group sap-asg with desired, min and max capacity 2 across two AZs, tagged chaos=yes.",
             "Create a CloudWatch alarm on the group's GroupInServiceInstances below 1 to use as a stop condition.",
             "Create an FIS experiment template with the action aws:ec2:terminate-instances targeting one instance with tag chaos=yes, the alarm as a stop condition, and a new FIS role.",
             "Run the experiment and watch the Auto Scaling activity history replace the terminated instance.",
             "Write down the time from termination to a new InService instance."],
            "The experiment completes, one instance is terminated, the group returns to 2 InService instances, and you have a recovery time.",
            "Delete the experiment template, set the group to 0 and delete it, then delete the launch template, the alarm and the FIS role (two t3.micro instances for half an hour and the FIS action-minutes cost a few cents)."),
    ],
    "quiz": {"focus": [
        "Matching a DR strategy to an RTO and RPO",
        "AWS Elastic Disaster Recovery continuous replication",
        "Application Recovery Controller routing controls",
        "Zonal shift and zonal autoshift",
        "What AWS Resilience Hub assesses",
        "Cross-account backup policies in AWS Backup",
        "Stop conditions in an FIS experiment",
        "S3 Object Lock compliance vs governance mode",
        "EBS snapshot lock and Backup Vault Lock",
        "Multi-Region container clusters for DR",
    ]},
})

# ------------------------------------------------------------------------------------------------ 13
S.append({
    "title": "Infrastructure as code and deployment pipelines",
    "lessons": [
        R("aws-ops.17", exam=["D5"]),
        R("aws-dev.34", exam=["D5"]),
        DV("aws-devops.13", exam=["D5", "D2"]),
        DV("aws-devops.12", exam=["D5"]),
        R("aws-dev.38", exam=["D5"]),
        DV("aws-devops.03", exam=["D5"]),
        DV("aws-devops.06", exam=["D5"]),
        R("aws-dev.39", exam=["D5"]),
        DV("aws-devops.09", exam=["D5"]),
    ],
    "quiz": {"focus": [
        "StackSets with service-managed permissions",
        "CDK vs CloudFormation templates",
        "CloudFormation Hooks vs Config rules",
        "CDK Aspects for enforcing settings",
        "Dynamic references for secrets in templates",
        "Cross-account CodePipeline roles and KMS keys",
        "Build once, promote many",
        "Signing and scanning images in a pipeline",
        "Canary vs linear vs all-at-once deployments",
        "Automatic rollback on alarms",
    ]},
})

# ------------------------------------------------------------------------------------------------ 14
S.append({
    "title": "Observability and operational automation",
    "lessons": [
        R("aws-ops.09", exam=["D5"]),
        R("aws-dev.44", exam=["D5"]),
        R("aws-ops.10", exam=["D5"]),
        N("aws-arch.24", "Service-level objectives and user experience: CloudWatch Application Signals, Synthetics and RUM", 7,
          "Define SLOs with measurable indicators, and monitor what users actually see with synthetic canaries and real user monitoring.",
          ["SLIs and SLOs: availability and latency indicators, a target over a period, the error budget and burn-rate alerts",
           "CloudWatch Application Signals: automatic service maps and metrics from OpenTelemetry instrumentation, and SLOs on services or operations",
           "CloudWatch Synthetics canaries: scripted checks of pages and APIs on a schedule from outside, with screenshots and alarms",
           "CloudWatch RUM: real user page loads, errors and Core Web Vitals by browser and location",
           "standardized instrumentation with AWS Distro for OpenTelemetry for metrics, traces and logs",
           "AI workload metrics: inference latency, token usage, agent success rates and drift"],
          "an SLO gauge with an error budget draining, a canary bird pinging a website, and a map of real users lighting up.", ["D5"]),
        N("aws-arch.25", "Safe operational automation: circuit breakers, bulkheads, backoff, load shedding and quotas", 7,
          "Build automation and resilience patterns that react to failure without making it worse, and plan capacity with predictive scaling and Service Quotas.",
          ["retries with exponential backoff and jitter, and retry budgets, so retries don't become a storm",
           "circuit breakers: stop calling a failing dependency, fail fast, try again later; the ECS deployment circuit breaker as an example",
           "bulkheads: separate pools (queues, concurrency, accounts or cells) so one failure doesn't sink everything; Lambda reserved concurrency as a bulkhead",
           "rate limits and load shedding at API Gateway and in services",
           "static stability: keep enough capacity running that a failure needs no scaling or control-plane calls to recover",
           "capacity planning: Service Quotas, quota increase requests and CloudWatch alarms on quota usage",
           "automated runbooks: EventBridge rules starting Systems Manager Automation with rate control and approvals, and Incident Manager in Systems Manager for response"],
          "a fuse box tripping on a failing service, compartments in a ship hull, and a scaling graph rising before the morning peak.", ["D5", "D4"]),
        R("aws-ops.13", exam=["D5"]),
    ],
    "labs": [
        LAB("Lab: A CloudWatch Synthetics canary with an alarm", "aws-arch.24", 25,
            ["Create a CloudWatch Synthetics canary sap-canary from the heartbeat monitoring blueprint against a public URL you may test (for example https://aws.amazon.com).",
             "Run it every 15 minutes with the newest runtime, let the console create the artifacts bucket and role, and keep data for 7 days.",
             "After the first runs, open the canary's screenshots, HAR file and logs.",
             "Create a CloudWatch alarm on the canary's SuccessPercent below 90 for 1 datapoint.",
             "Edit the canary to a URL that returns an error (for example a made-up path), wait for a run, and see the alarm go to ALARM."],
            "The canary shows passing runs with screenshots, then a failing run, and the alarm moves to ALARM.",
            "Stop and delete the canary (and its Lambda function and layer if the console leaves them), delete the alarm, the artifacts bucket and the canary role (a few runs cost about US$0.0012 each)."),
    ],
    "quiz": {"focus": [
        "Cross-account observability with a monitoring account",
        "Centralizing logs with subscription filters",
        "Distributed tracing with X-Ray and OpenTelemetry",
        "Container Insights for ECS and EKS",
        "An SLO with an error budget and burn-rate alarm",
        "Synthetics canaries vs RUM",
        "Exponential backoff with jitter",
        "Circuit breakers and bulkheads",
        "Predictive scaling for a known daily peak",
        "Automated runbooks with EventBridge and Systems Manager",
    ]},
})

# ------------------------------------------------------------------------------------------------ 15
S.append({
    "title": "Final review and exam strategy",
    "lessons": [
        L("Final review: designing for the cloud, security and governance (Domains 1 and 2)", 9,
          "Work through professional-level scenarios on architecture, AI integration, hybrid and network design, identity, encryption and multi-account governance, and spot the deciding constraint.",
          ["how to read a long scenario: underline the constraints, then the current state, then what must change",
           "worked scenario: an event-driven order system that must not double-charge (idempotency, FIFO ordering)",
           "worked scenario: microservices in many accounts that need private, authenticated calls (VPC Lattice vs PrivateLink vs Transit Gateway)",
           "worked scenario: a RAG assistant across business units with per-team cost and approved models only",
           "worked scenario: hybrid DNS and resilient Direct Connect for a data centre",
           "worked scenario: a data perimeter so data leaves only to the organization, with RCPs and endpoint policies",
           "worked scenario: data residency in two Regions with audit evidence",
           "common traps: answers that work but add operational overhead, single points of failure, long-term credentials"],
          "a scenario card with constraint words highlighted, four answer cards, and the wrong ones crossed out with the reason.", ["D1", "D2"]),
        L("Final review: cost, resilience, migration and operations (Domains 3 to 5)", 9,
          "Work through professional-level scenarios on cost, migration, disaster recovery and operational excellence, and choose the answer that meets every constraint.",
          ["worked scenario: cut a large bill without re-architecting (Savings Plans, rightsizing, gp3, NAT and data transfer)",
           "worked scenario: chargeback for 40 teams with enforced tags and cost categories",
           "worked scenario: migrate 800 servers in six months with minimal downtime (discovery, waves, AWS Transform MGN, DMS)",
           "worked scenario: RTO 15 minutes and RPO near zero across Regions at the lowest cost (warm standby, Aurora Global Database, ARC)",
           "worked scenario: ransomware-proof backups in a separate account",
           "worked scenario: deploy to 60 accounts in three Regions with guardrails (StackSets, Hooks, cross-account pipelines)",
           "worked scenario: an SLO with alerts that don't wake people for nothing",
           "a final checklist for exam week: the two practice exams, a gap list, and pacing at about 2 minutes 20 seconds per question"],
          "a split screen of cost, DR, migration and pipeline scenarios, each resolved to one highlighted answer.", ["D3", "D4", "D5"]),
        R("core-exam.06"),
        R("core-exam.07"),
        R("core-exam.08"),
    ],
    "quiz": {"focus": [
        "Picking the deciding constraint in a long scenario",
        "Idempotent processing for payments",
        "Private service-to-service calls across accounts",
        "A RAG design with per-team cost tracking",
        "A data perimeter for an organization",
        "Cutting cost without re-architecting",
        "Rehosting hundreds of servers with minimal downtime",
        "Warm standby with near-zero RPO",
        "Deploying to many accounts and Regions with guardrails",
        "Pacing for 75 questions in 180 minutes",
    ]},
})


for _sec in S:
    _sec["lessons"] = [x for x in _sec["lessons"] if x is not None]
    for _lab in _sec.get("labs", []):
        if isinstance(_lab["after_lesson"], str):
            _keys = [x.get("ref") or x.get("key") for x in _sec["lessons"]]
            _lab["after_lesson"] = _keys.index(_lab["after_lesson"]) + 1

OUTLINE = {
    "slug": SLUG,
    "title": "AWS Certified Solutions Architect – Professional (SAP-C03) Exam Prep",
    "level": "Advanced",
    "language": "English",
    "page": {
        "subtitle": "Design multi-account, AI-ready, secure, cost-optimized and resilient AWS architectures, and pass the current Solutions Architect – Professional exam",
        "description": (
            "Prepare for the AWS Certified Solutions Architect – Professional exam (SAP-C03), the version AWS has used since "
            "17 November 2026. The course follows the official exam guide's five domains: architecture built for the cloud, "
            "including AI and ML integration; security, compliance and governance; cost-optimized design; resilience, migration "
            "and business continuity; and operational excellence and automation. Short video lessons explain how each design "
            "works and when to choose it over the alternatives. Hands-on labs in your own AWS account cost cents and end with "
            "clean-up, every section has a quiz, and two full practice exams match the real exam's 75 questions and 180 minutes."
        ),
        "highlights": [
            "Follows the five domains and weights of the current SAP-C03 exam guide (from 17 November 2026)",
            "103 short video lessons on choosing between designs, not just what each service does",
            "Covers the new AI and ML integration topics with Amazon Bedrock, AgentCore and SageMaker AI",
            "A quiz with explained answers after every section",
            "12 hands-on labs in your own AWS account, each with its cost and clean-up steps",
            "Long scenario practice for the multi-account, migration and disaster recovery questions",
        ],
        "who_this_is_for": [
            "Architects and senior engineers with a couple of years of AWS experience preparing for SAP-C03",
            "Holders of AWS Solutions Architect – Associate moving to the professional level",
            "Platform and cloud leads who design for many accounts, teams and Regions",
        ],
        "prerequisites": [
            "Hands-on AWS experience at the Associate level: VPCs, IAM, EC2, S3, databases and serverless",
            "Comfort reading architecture diagrams and long scenario questions",
            "An AWS account for the labs (most cost cents; every lab has clean-up steps)",
        ],
        "learning_outcomes": [
            "Design event-driven, container and serverless architectures with the right messaging, scaling and ingress patterns",
            "Integrate Amazon Bedrock, AgentCore and SageMaker AI into multi-account architectures with guardrails and audit trails",
            "Design hybrid, multi-VPC and global networks with Direct Connect, Transit Gateway, Cloud WAN, VPC Lattice and IPv6",
            "Govern many accounts with Organizations, Control Tower, SCPs, RCPs, data perimeters and central logging",
            "Encrypt with KMS, CloudHSM and ACM, and plan for post-quantum cryptography",
            "Cut cost with the right purchase options, cost allocation, storage tiers and database capacity modes",
            "Plan migrations with AWS Transform and design disaster recovery that meets RTO and RPO",
            "Automate with policy as code, cross-account pipelines, SLOs and safe operational patterns",
        ],
        "seo_title": "AWS Solutions Architect Professional (SAP-C03) Exam Prep Course",
        "seo_description": "Prepare for AWS SAP-C03: multi-account, AI-integrated, secure, cost-optimized and resilient architectures, with labs, quizzes and two full practice exams.",
        "tools": ["AWS Organizations", "Amazon VPC", "AWS Transit Gateway", "Amazon Bedrock", "AWS Lambda", "Amazon EKS"],
    },
    "sections": S,
    "notes": [
        "Built from the official exam guide (generator/inputs/exam-guides/aws-solutions-architect-professional-exam-prep.md, read 23 Dec 2026). SAP-C03 has been the exam since 17 November 2026: five domains, 25/25/15/15/20%, 75 questions (65 scored), 180 minutes, pass 750. Use the guide's product names and current names (AWS Transform MGN, formerly AWS Application Migration Service; Amazon SageMaker AI; Amazon Data Firehose), and say 'check the current documentation' for console paths, prices and quotas.",
        "The exam is professional level: long scenarios across many accounts, where several answers work and one fits every constraint (LEAST operational overhead, MOST cost-effective, fewest changes, a given RTO and RPO). Lessons explain how a design works, when to choose it over the alternatives and the traps.",
        "Labs run in the learner's own AWS account in us-east-1, in the console and AWS CloudShell. Every lab states its cost and ends with clean-up. Never use NAT gateways, Direct Connect, Transit Gateway attachments, Shield Advanced, Elastic Disaster Recovery, provisioned database instances or SageMaker endpoints in a lab (cost). Never promise a free allowance.",
        "New shared lessons aws-arch.01-.27 (registered in generator/inputs/aws-associate-shared.md) are written course-neutral: no course or exam name, no 'in this course', no exam domain names in the script. Reused as written: core-exam.02, .04, .06, .07, .08, aws-core.02, aws-iam.02, .04, .06, aws-net.11-.14, aws-compute.02, .05, aws-storage.05, aws-db.02, .03, aws-security.01, .02, .04, aws-ops.01, .02, .09, .10, .13, .15, .17, aws-dev.34, .38, .39, .44, aws-ai.04, .06, .09, .14, .15, .17, and lessons of the SAA-C03 and Security Specialty courses.",
    ],
    "source": "planned in a Claude session from the official exam guide; content written in Claude Code sessions (owner, 22 Dec)",
}


def main() -> int:
    if PENDING:
        print("not yet on main, left out (re-run when they land):", ", ".join(PENDING))
    errs = validate_outline(OUTLINE)
    if errs:
        print("problems:\n  " + "\n  ".join(errs))
        return 1
    save_outline(OUTLINE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
