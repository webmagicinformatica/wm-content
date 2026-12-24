"""The planned outline of Google Cloud Professional Cloud Architect Exam Prep (wm-lms CB41-03).

Planned in a Claude session from the official Professional Cloud Architect exam guide and its four case studies
(generator/inputs/exam-guides/<slug>.md, read 24 Dec 2026) and the current Google Cloud documentation. The owner chose
(22 Dec) to have the content written in Claude Code sessions, not by the paid API. The course replaces the old lessons
of the existing Coming-soon course of the same slug. Run once to write courses/<slug>.yaml and the lesson and lab meta
files (re-running keeps keys by title; written work is never retitled):

    python3 generator/inputs/outlines/google-cloud-professional-cloud-architect.py            # the full course
    python3 generator/inputs/outlines/google-cloud-professional-cloud-architect.py --check    # validate only

New shared lessons are gcp-pca.01 to .36 (registered in generator/inputs/gcp-shared.md): architect-level design
lessons any Google Cloud course can list. The foundation is reused from gcp-core.* (CB38), gcp-ace.* (CB40), gcp-cdl.*
(CB39), gcp-start/gcp-iam/gcp-security/gcp-ops/gcp-ai, core-exam and a few CB11 (Cloud DevOps Engineer) lessons.
Course lessons are google-cloud-professional-cloud-architect.NN (the exam, the case-study method, the four case
studies and two final reviews).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tools.curriculum.core import validate_outline  # noqa: E402
from tools.curriculum.library import save_outline  # noqa: E402

SLUG = "google-cloud-professional-cloud-architect"
DEVOPS = "google-cloud-professional-cloud-devops-engineer-exam-prep"
AGENTIC = "google-cloud-professional-agentic-architect-exam-prep"

WHERE = "your own Google Cloud lab project (Cloud Shell and the Google Cloud console)"

PENDING: list[str] = []


def L(title, minutes, after, covers, show, exam, *, kind="course", ref=None, analogy=""):
    item = {"ref": ref, "kind": kind, "title": title, "minutes": minutes, "after": after, "covers": covers, "show": show, "exam": exam}
    if analogy:
        item["analogy"] = analogy
    return item


def N(ref, title, minutes, after, covers, show, exam, analogy=""):
    """A new shared library lesson (gcp-ace.*): written course-neutral (no course or exam framing in the script) so
    other Google Cloud courses can reuse it; exam traps go in the reading text's "Exam tips"."""
    return L(title, minutes, after, covers, show, exam, kind="new", ref=ref, analogy=analogy)


def R(ref, title, exam=()):
    """A library lesson reused as written: its title, length and brief are the library's; only the exam tags are this
    course's. It keeps its one video (which names no course: wm-lms P10-41). None while its meta.json isn't on main."""
    mp = ROOT / "lessons" / ref / "meta.json"
    if not mp.exists():
        PENDING.append(ref)
        return None
    meta = json.loads(mp.read_text(encoding="utf-8"))
    assert meta["title"] == title, (ref, meta["title"])
    brief = meta.get("brief") or {}
    item = {"ref": ref, "kind": "reuse", "title": meta["title"], "minutes": meta["minutes"],
            **{k: brief[k] for k in ("after", "covers", "show", "analogy") if k in brief}, "exam": list(exam)}
    item.setdefault("after", meta["title"])
    if not meta.get("shared"):
        item.update(ref=None, key=ref, kind="course")
    return item


def LAB(title, after_lesson, minutes, steps, done_when, cleanup, *, where=WHERE, ui="35%", env="gcp"):
    return {"title": title, "env": env, "where": where, "ui_share": ui, "minutes": minutes, "after_lesson": after_lesson,
            "steps": steps, "done_when": done_when, "cleanup": cleanup}


S1, S2, S3, S4, S5, S6 = "S1", "S2", "S3", "S4", "S5", "S6"
D = DEVOPS

S = []

# ------------------------------------------------------------------------------------------------ 1
S.append({
    "title": "Start here: the exam, the case studies and your lab project",
    "lessons": [
        L("The Professional Cloud Architect exam: six sections, two case studies and the current guide", 6,
          "Explain how the Professional Cloud Architect exam is delivered and weighted, what the current guide added, and how this course maps to it.",
          ["who it is for: architects who design, build and manage secure, scalable, cost-effective solutions; 3+ years in industry including 1+ year designing on Google Cloud recommended; no prerequisites",
           "exam facts to check on the official page: 2 hours, 50 to 60 multiple-choice and multiple-select questions, US$200 plus tax, English and Japanese, online or at a test centre, valid 2 years; Google publishes no pass mark",
           "the six sections and weights: design and plan ~25%, manage and provision ~17.5%, security and compliance ~17.5%, technical and business processes ~15%, managing implementation ~12.5%, solution and operations excellence ~12.5%",
           "case studies: each exam uses 2 of the 4 (Altostrat Media, Cymbal Retail, EHR Healthcare, KnightMotives Automotive); 20-30% of questions; shown on a split screen; read them before exam day",
           "the Well-Architected Framework and its six pillars run through every section",
           "what the current guide added: generative AI in three case studies, Gemini Cloud Assist, Agent Platform pipelines and prebuilt AI, Model Armor, Migration Center, Private Service Connect, chaos engineering; product names: the guide's Agent Builder and NotebookLM are today's Agent Platform and Gemini Notebook",
           "renewing: a 1-hour, 25-question renewal exam (US$100) built on one generative AI case study, from 60 days before to 30 days after expiry, or the standard exam",
           "how the course works: short lessons, a quiz after every section, labs in your own project with clean-up, a case-study section and two practice exams"],
          "the six sections as a bar chart of weights, the four case-study companies as cards, then the course path lighting up section by section.", []),
        R("core-exam.02", "Reading an exam guide: domains, weights and objectives"),
        R("core-exam.04", "Answering scenario questions: keywords and elimination"),
        L("Reading a case study like an architect: requirements, constraints and the executive statement", 6,
          "Turn a case study into a short list of requirements and constraints you can use to eliminate answers quickly.",
          ["the parts of every case study: company overview, solution concept, existing technical environment, business requirements, technical requirements, executive statement",
           "business requirements (outcomes such as 99.9% availability, lower cost, faster onboarding) versus technical requirements (how: connectivity, logging, containers)",
           "reading the existing environment for constraints: what must stay on-premises, what is already on Google Cloud, which databases and identity systems exist",
           "the executive statement shows priorities and pain: outages from misconfiguration, cost, reliability, AI ambitions",
           "a one-page note per case study: requirement, matching Google Cloud product, the trap answer",
           "in the exam: read the question first, then check the case study for the one requirement that decides it; prefer managed services, least operations and the stated priorities",
           "worked example: a 99.9% availability requirement plus containerised apps points to regional GKE and a global load balancer, not single-zone VMs"],
          "a case study page being highlighted in two colours (business and technical), then the highlights sorted into a requirement-to-product table.", [S1]),
        R("gcp-start.01", "Set up a Google Cloud lab project: billing, budget alerts, Cloud Shell and gcloud", [S5]),
    ],
    "labs": [
        LAB("Lab: Set up your lab project, a budget and Cloud Shell for the course", 5, 20,
            ["Create (or pick) a project for the course, link it to your billing account and set a small budget (for example US$10) with alerts at 50%, 90% and 100%.",
             "Open Cloud Shell, run gcloud config list, and set compute/region and compute/zone (for example us-central1 and us-central1-a).",
             "Enable the APIs later labs use: gcloud services enable compute.googleapis.com run.googleapis.com cloudkms.googleapis.com storage.googleapis.com monitoring.googleapis.com.",
             "Open the Professional Cloud Architect exam guide and the four case studies from the certification page and save them for later sections.",
             "Write a one-line note for each case study: the company, its top business requirement and one product you expect to use."],
            "The budget exists in Billing > Budgets and alerts; gcloud services list --enabled shows the five APIs; you have a note for each of the four case studies.",
            "Keep the project and budget: later labs use them."),
    ],
    "quiz": {"focus": [
        "The weights of the six exam sections",
        "How many case studies appear in an exam and what share of questions they make up",
        "Exam length, question types and validity",
        "The renewal exam option and its case study",
        "The six pillars of the Well-Architected Framework",
        "Business versus technical requirements in a case study",
        "Using the existing technical environment as constraints",
        "What the executive statement tells you",
        "Eliminating answers with one deciding requirement",
        "Current product names versus the names in the guide",
    ]},
})

# ------------------------------------------------------------------------------------------------ 2
S.append({
    "title": "Designing for business and technical requirements",
    "lessons": [
        N("gcp-pca.01", "The Google Cloud Well-Architected Framework: six pillars and how architects use them", 7,
          "Name the six pillars of the Well-Architected Framework, the core principles of each, and use them to review a design.",
          ["what the framework is: Google's guidance for designing and operating reliable, secure, efficient and cost-optimised workloads; it replaced the older Architecture Framework",
           "operational excellence: operational readiness, incident management, automation, continuous improvement",
           "security, privacy and compliance: security by design, zero trust, shift left, AI for security and security for AI",
           "reliability: user-focused goals (SLOs), redundancy, horizontal scale, observability, graceful degradation, recovery testing",
           "cost optimization: align spending with business value, a cost-aware culture, optimise usage continuously",
           "performance optimization: plan resources, scale elastically, design modular systems, monitor and improve",
           "sustainability: low-carbon regions, efficient resources, the Carbon Footprint report",
           "perspectives for AI and ML and for industries; using the pillars as a review checklist and naming trade-offs between them"],
          "six pillars rising under a roof labelled 'your workload', then a design review ticking each pillar and flagging a trade-off between cost and reliability.", [S1, S6],
          analogy="The pillars are like a building inspection: each inspector checks a different thing, and the building passes only when all of them sign."),
        N("gcp-pca.02", "From business needs to requirements: functional, non-functional, KPIs and ROI", 6,
          "Turn business goals into functional and non-functional requirements and the KPIs and ROI that prove the solution works.",
          ["business use cases and product strategy: what the business sells, to whom, and what must change",
           "functional requirements (what the system does) versus non-functional requirements (availability, latency, scalability, security, compliance, cost)",
           "writing measurable requirements: '99.9% availability for customer-facing systems', 'p95 latency under 300 ms', 'onboard a provider in a week'",
           "success measurements: KPIs, SLOs, ROI and total cost of ownership; leading versus lagging indicators",
           "cost optimisation as a requirement, not an afterthought: budgets, unit cost per customer or per transaction",
           "integration patterns with external systems (APIs, files, events) and movement of data as requirements",
           "observability and security and compliance as requirements from day one",
           "worked example from a case study: EHR Healthcare's goals turned into measurable requirements"],
          "a business goal card splitting into functional and non-functional requirement cards, each getting a KPI gauge.", [S1]),
        N("gcp-pca.03", "Design trade-offs, workload disposition and future-proofing", 6,
          "Weigh design trade-offs, choose to build, buy, modify or deprecate each workload, and leave room for how the business and the cloud will change.",
          ["common trade-offs: cost versus availability, consistency versus latency, managed service versus control, speed of delivery versus customisation",
           "workload disposition strategies: build (custom), buy (SaaS or Marketplace), modify (refactor or replatform), deprecate (retire); how they relate to the six Rs",
           "deciding with criteria: business value, differentiation, skills, time, licence and run cost",
           "recording decisions: architecture decision records and the trade-off stated in one sentence",
           "envisioning future improvements: cloud-first design, managed and serverless defaults, APIs and loose coupling so parts can change",
           "evolution of business needs and cloud technology: new regions, new AI services, product retirements; review the design on a schedule",
           "worked example: KnightMotives' outdated ERP and mainframe: modify, buy or deprecate"],
          "a balance scale weighing cost against availability, then four workload cards sorted into build, buy, modify and deprecate columns.", [S1]),
        R("gcp-core.01", "Google Cloud's global infrastructure: regions, zones and choosing a location", [S1]),
        N("gcp-pca.04", "High availability and failover design: zonal, regional and multi-region architectures", 7,
          "Design an architecture for a target availability using zones, regions, health checks and automatic failover.",
          ["availability targets and what they allow: 99.9% (about 43 minutes a month) versus 99.99% (about 4 minutes)",
           "failure domains: zone, region, global; zonal, regional and multi-regional resources",
           "patterns: a regional managed instance group or regional GKE cluster across three zones; regional Cloud SQL (HA) and Spanner multi-region; Cloud Storage dual- and multi-region buckets",
           "global external Application Load Balancer with health checks for automatic failover across regions; active-active versus active-passive",
           "removing single points of failure: databases, NAT, VPN tunnels (HA VPN's two interfaces), DNS",
           "composite availability: multiply the SLAs of serial components; add redundancy to raise it",
           "flexibility of cloud resources: autoscaling and instance templates instead of pets"],
          "an app in one zone failing, then the same app across three zones and two regions behind a global load balancer that shifts traffic when a region goes dark.", [S1, S2]),
        N("gcp-pca.05", "Backup and disaster recovery: RTO, RPO, DR patterns and testing the plan", 7,
          "Pick a disaster recovery pattern that meets an RTO and RPO, protect data with backups, and test the plan.",
          ["RTO (how long to recover) and RPO (how much data you can lose); cost rises as both shrink",
           "DR patterns: cold (backup and restore), warm (pilot light or warm standby) and hot (active-active); on-premises to cloud, cloud to cloud",
           "Backup and DR Service: centrally managed backups for Compute Engine, databases and VMware Engine, backup vaults that make backups immutable and indelible",
           "database recovery: Cloud SQL automated backups, point-in-time recovery and cross-region replicas; Spanner and AlloyDB backups; Cloud Storage versioning and soft delete",
           "infrastructure as code as part of DR: rebuild an environment in another region from Terraform",
           "a business continuity plan: people, process, communications, and the order systems come back",
           "testing: scheduled DR drills, failover tests and game days; a plan that is never tested doesn't count"],
          "a timeline with the disaster in the middle, RPO stretching back and RTO forward, then three DR patterns compared by cost and recovery time.", [S1, S4]),
        N("gcp-pca.06", "Scalability and performance: autoscaling, caching, content delivery and latency", 6,
          "Design for growth and low latency with autoscaling, caching, Cloud CDN and the right placement of data and compute.",
          ["horizontal versus vertical scaling; stateless services scale out",
           "autoscaling options: managed instance groups (CPU, load-balancing, custom and scheduled signals), GKE cluster and Pod autoscaling, Cloud Run instances",
           "caching layers: Cloud CDN and Media CDN at the edge, Memorystore for hot data, BigQuery BI Engine for dashboards",
           "decoupling with Pub/Sub to absorb spikes; asynchronous work",
           "latency: put compute near users, premium network tier, global load balancing, read replicas close to readers",
           "database scaling: Cloud SQL read replicas, Spanner and Bigtable for horizontal scale",
           "performance testing and quotas: know the limits before peak traffic; capacity planning and reservations"],
          "a traffic spike hitting a single server, then the same spike absorbed by a CDN, an autoscaling group and a queue.", [S1]),
        R("gcp-core.35", "Help from the platform: Gemini Cloud Assist, Cloud Hub, Personalized Service Health and Active Assist", [S1, S5]),
    ],
    "labs": [],
    "quiz": {"focus": [
        "The six Well-Architected pillars and one principle of each",
        "Functional versus non-functional requirements",
        "KPIs, SLOs and ROI as success measures",
        "Build, buy, modify or deprecate",
        "Zonal, regional and multi-region resources",
        "Composite availability of serial components",
        "RTO and RPO and the DR pattern that fits",
        "Backup and DR Service backup vaults",
        "Caching and CDN choices for latency",
        "What Gemini Cloud Assist helps an architect do",
    ]},
})

# ------------------------------------------------------------------------------------------------ 3
S.append({
    "title": "Designing and provisioning compute",
    "lessons": [
        R("gcp-core.26", "Choosing where code runs: Compute Engine, GKE, Cloud Run, Cloud Run functions and App Engine", [S1, S2]),
        R("gcp-core.11", "Compute Engine: machine families, machine types and images", [S1, S2]),
        N("gcp-pca.07", "Choosing compute resources: custom machine types, Spot VMs, sole-tenant nodes and reservations", 7,
          "Match a workload to the right Compute Engine resources and consumption model, from custom machine types to Spot VMs and reservations.",
          ["predefined versus custom machine types; extended memory; right-sizing recommendations",
           "specialised workloads: compute-optimised (C-series) for HPC, memory-optimised (M-series) for SAP HANA, accelerator-optimised (A- and G-series) for AI, Arm (Axion C4A, Tau T2A)",
           "compute volatility: standard VMs versus Spot VMs (up to 91% cheaper, can be preempted at any time, no maximum runtime); good for batch, fault-tolerant and stateless work",
           "sole-tenant nodes for licensing and isolation needs",
           "reservations (on-demand and future reservations) for capacity, committed use discounts (resource-based and spend-based) and sustained use discounts for price",
           "Dynamic Workload Scheduler for GPU and TPU capacity: flex-start and calendar mode",
           "decision rules for exam scenarios: interruptible batch -> Spot; steady 24/7 -> committed use; BYOL per-core licence -> sole-tenant"],
          "a workload card being matched to machine families, then a price bar comparing on-demand, committed use and Spot for the same VM.", [S1, S2]),
        R("gcp-core.14", "Instance templates and managed instance groups: autoscaling, autohealing and rolling updates", [S2]),
        R("gcp-core.30", "Google Kubernetes Engine: Autopilot and Standard, regional and private clusters, node pools", [S1, S2]),
        N("gcp-pca.08", "GKE architecture for production: multi-cluster, fleets and container networking", 7,
          "Design production GKE platforms: cluster mode and topology, VPC-native networking, multi-cluster traffic and fleet management.",
          ["Autopilot as the default; Standard when you need node-level control",
           "regional clusters for availability; private nodes and authorised networks or DNS-based control plane access",
           "container networking: VPC-native clusters with alias IP ranges for Pods and Services, IP address planning, Dataplane V2, network policies",
           "exposing services: Services, Ingress and the Gateway API; container-native load balancing with network endpoint groups",
           "multi-cluster: fleets, multi-cluster Gateway and Services for cross-region failover; GKE Enterprise features (Config Sync, Policy Controller, Cloud Service Mesh)",
           "hybrid and multicloud Kubernetes: GKE on-premises and on other clouds attached to a fleet (relevant to Altostrat and EHR)",
           "patching and upgrades: release channels, maintenance windows and exclusions, surge upgrades"],
          "a fleet of three clusters in two regions and on-premises, a multi-cluster Gateway sending users to the nearest healthy cluster.", [S1, S2]),
        R("gcp-core.28", "Cloud Run services: deploy, revisions, traffic splitting and autoscaling", [S2]),
        R("gcp-core.29", "Event-driven apps: Cloud Run functions, Cloud Run jobs, Pub/Sub and Eventarc", [S1, S2]),
        R("gcp-ace.07", "VM Manager in practice: OS patch management, OS inventory and OS policies", [S2]),
    ],
    "labs": [
        LAB("Lab: A regional managed instance group with autohealing and autoscaling", 4, 35,
            ["Create an instance template with an e2-small Debian image and a startup script that installs nginx and writes the VM's hostname to the home page.",
             "Create a firewall rule that allows health checks from 35.191.0.0/16 and 130.211.0.0/22 on port 80 to VMs with the network tag 'web'.",
             "Create an HTTP health check, then a regional managed instance group across three zones with that template, the health check for autohealing, and autoscaling on 60% CPU (minimum 2, maximum 4).",
             "List the instances with gcloud compute instance-groups managed list-instances and note their zones.",
             "Delete one VM by hand and watch the group recreate it; then compare the cost of the same template as Spot VMs with the pricing calculator."],
            "The group shows two RUNNING VMs in different zones, and a deleted VM is recreated automatically.",
            "Delete the managed instance group, the instance template, the health check and the firewall rule."),
        LAB("Lab: Deploy to Cloud Run and split traffic between revisions", 9, 25,
            ["Deploy the sample container us-docker.pkg.dev/cloudrun/container/hello to Cloud Run as 'hello-arch' in your region, allowing unauthenticated access.",
             "Deploy a second revision with an environment variable change and --no-traffic, and a revision tag 'green'.",
             "Open the tagged URL to test the new revision without sending users to it.",
             "Split traffic 90/10 between the old and new revisions with gcloud run services update-traffic, then move 100% to the new one.",
             "Set a minimum of 0 and a maximum of 3 instances and read the service's revisions list."],
            "gcloud run services describe shows the traffic split you set, and the tagged URL serves the new revision.",
            "Delete the Cloud Run service with gcloud run services delete hello-arch."),
    ],
    "quiz": {"focus": [
        "Mapping a workload to Compute Engine, GKE, Cloud Run or Cloud Run functions",
        "Custom machine types and when to use them",
        "Spot VMs versus standard VMs",
        "Sole-tenant nodes for licensing",
        "Reservations versus committed use discounts",
        "Regional managed instance groups and autohealing",
        "Autopilot versus Standard GKE",
        "VPC-native GKE and IP planning",
        "Multi-cluster Gateway and fleets",
        "Patch management for VMs and GKE",
    ]},
})

# ------------------------------------------------------------------------------------------------ 4
S.append({
    "title": "Designing storage, databases and data processing",
    "lessons": [
        R("gcp-core.23", "Choosing a database and storage service: Cloud SQL, AlloyDB, Spanner, Firestore, Bigtable, Memorystore and Filestore", [S1, S2]),
        R("gcp-core.21", "Cloud Storage: buckets, objects, storage classes and locations", [S1, S2]),
        R("gcp-core.22", "Protecting data in Cloud Storage: access control, versioning, soft delete, lifecycle rules and signed URLs", [S2, S3]),
        R("gcp-ace.13", "File storage on Google Cloud: Filestore, NetApp Volumes and Managed Lustre", [S1, S2]),
        R("gcp-ace.18", "Database Center and multi-region redundancy across data services", [S2]),
        N("gcp-pca.09", "Choosing data processing solutions: BigQuery, Dataflow, Pub/Sub, Spark and Data Fusion", 7,
          "Pick the right data processing service for batch, streaming, ETL and analytics, and design a pipeline end to end.",
          ["ingest: Pub/Sub for events, Storage Transfer Service and Datastream for bulk and change data, BigQuery Data Transfer Service for SaaS sources",
           "process: Dataflow (Apache Beam, batch and streaming, serverless) versus Managed Service for Apache Spark (formerly Dataproc, for existing Spark and Hadoop jobs) versus Cloud Data Fusion (visual ETL) versus BigQuery SQL (ELT)",
           "store and analyse: BigQuery as the warehouse and lakehouse with BigLake tables over Cloud Storage; Bigtable for high-throughput time series",
           "orchestrate: Cloud Composer (Apache Airflow) and Workflows",
           "govern: Dataplex Universal Catalog for discovery, lineage and data quality",
           "decision rules: existing Spark code -> managed Spark; new streaming pipeline -> Pub/Sub + Dataflow; SQL analysts -> BigQuery",
           "data growth planning: partitioning and clustering in BigQuery, lifecycle tiers in Cloud Storage"],
          "a pipeline drawn left to right: sources into Pub/Sub and Cloud Storage, through Dataflow, into BigQuery, with Composer orchestrating above.", [S1, S2]),
        R("gcp-core.25", "Data and analytics services: BigQuery, Pub/Sub, Dataflow and loading data", [S2]),
        N("gcp-pca.10", "Moving data: Storage Transfer Service, Transfer Appliance, Database Migration Service and Datastream", 6,
          "Choose how to move data into Google Cloud by size, bandwidth, downtime and source.",
          ["the bandwidth maths: how long 100 TB takes over 1 Gbps versus 10 Gbps; when to ship a device",
           "online transfers: gcloud storage for small sets, Storage Transfer Service for large or scheduled transfers from other clouds, HTTP sources or on-premises file systems (with agents)",
           "offline: Transfer Appliance for tens of terabytes to petabytes with little bandwidth",
           "databases: Database Migration Service for MySQL, PostgreSQL, SQL Server and Oracle to Cloud SQL or AlloyDB, with continuous replication for minimal downtime",
           "change data capture: Datastream into BigQuery or Cloud Storage",
           "configuration for latency and transfer: private connectivity, Interconnect, parallel composite uploads",
           "security in transit and at rest; validating the move"],
          "a decision tree from data size and bandwidth to online transfer, Storage Transfer Service, Transfer Appliance or Database Migration Service.", [S1, S2, S5]),
    ],
    "labs": [
        LAB("Lab: Design a bucket for retention, lifecycle and recovery", 3, 25,
            ["Create a regional bucket with uniform bucket-level access and public access prevention enforced.",
             "Turn on object versioning and check the soft delete policy (default 7 days) with gcloud storage buckets describe.",
             "Add a lifecycle configuration that moves objects to Nearline after 30 days and Coldline after 90 days, and deletes noncurrent versions after 30 days.",
             "Upload a file, overwrite it, delete it, then list and restore the noncurrent version with gcloud storage ls --all-versions and gcloud storage cp.",
             "Set a 1-day retention policy (do not lock it) and try to delete an object to see it refused."],
            "gcloud storage buckets describe shows versioning, the lifecycle rules and the retention policy; you restored an overwritten version.",
            "Remove the retention policy after it allows deletion (or wait a day), then delete the objects and the bucket."),
    ],
    "quiz": {"focus": [
        "Choosing between Cloud SQL, AlloyDB, Spanner, Firestore and Bigtable",
        "Storage classes and locations in Cloud Storage",
        "Versioning, soft delete and retention policies",
        "Filestore, NetApp Volumes and Managed Lustre",
        "Multi-region redundancy for data services",
        "Dataflow versus managed Spark versus Data Fusion",
        "Pub/Sub in a streaming pipeline",
        "BigQuery partitioning and clustering for growth",
        "Transfer Appliance versus Storage Transfer Service",
        "Database Migration Service and minimal downtime",
    ]},
})

# ------------------------------------------------------------------------------------------------ 5
S.append({
    "title": "Designing networks: VPC, hybrid connectivity and load balancing",
    "lessons": [
        R("gcp-core.16", "VPC networks: global networks, regional subnets, IP ranges and routes", [S1, S2]),
        R("gcp-core.20", "Connecting networks: VPC Network Peering, Shared VPC, Cloud VPN and Cloud Interconnect", [S1, S2]),
        R(f"{D}.03", "Shared networking: Shared VPC, VPC Network Peering, Network Connectivity Center and Private Service Connect", [S1, S2]),
        N("gcp-pca.11", "Hybrid and multicloud connectivity: Cloud Interconnect, HA VPN, Cross-Cloud Interconnect and Network Connectivity Center", 7,
          "Choose and design the connection between Google Cloud, on-premises data centres and other clouds for bandwidth, availability and security.",
          ["HA VPN: two interfaces, 99.99% with two tunnels to a redundant peer, encrypted over the internet, up to about 3 Gbps per tunnel",
           "Dedicated Interconnect (10 or 100 Gbps at a colocation facility) versus Partner Interconnect (50 Mbps to 50 Gbps through a provider); topologies for 99.9% and 99.99% SLAs",
           "Cross-Cloud Interconnect to AWS, Azure, Oracle and Alibaba Cloud; Cross-Cloud Network",
           "Cloud Router and BGP: dynamic routes, global versus regional dynamic routing mode",
           "Network Connectivity Center as a hub for VPC spokes and hybrid spokes",
           "encryption over Interconnect: HA VPN over Cloud Interconnect or MACsec",
           "Google Cloud-to-Google Cloud: VPC peering, Shared VPC and Private Service Connect between organisations",
           "decision rules for EHR Healthcare and KnightMotives: secure, high-performance connection -> Interconnect with redundancy"],
          "an on-premises data centre and another cloud linked to a Google Cloud hub by Interconnect, Cross-Cloud Interconnect and HA VPN, with Cloud Router exchanging routes.", [S1, S2]),
        R("gcp-core.19", "Cloud Load Balancing: choosing a load balancer, and Network Service Tiers", [S1, S2]),
        N("gcp-pca.12", "Designing global front ends: Application Load Balancer, Cloud CDN, Cloud Armor and Service Extensions", 6,
          "Design an internet-facing entry point that is fast, global and protected.",
          ["global external Application Load Balancer: one anycast IP, URL maps, backend services, serverless NEGs for Cloud Run, backend buckets",
           "Cloud CDN and Media CDN for cached content and large media (relevant to Altostrat)",
           "Cloud Armor: WAF rules (preconfigured OWASP rules), rate limiting, adaptive protection, bot management, edge and backend security policies",
           "certificates with Certificate Manager; HTTPS and HTTP/2 and HTTP/3",
           "Service Extensions to add custom logic (callouts and plugins) at the load balancer",
           "internal Application Load Balancer for private services; cross-region internal load balancing",
           "Identity-Aware Proxy on the load balancer for user access"],
          "a user request entering at a Google edge, passing Cloud Armor and Cloud CDN, then a URL map sending it to Cloud Run or a bucket.", [S1, S2, S3]),
        R("gcp-core.17", "Firewall rules and Cloud NGFW policies: targets, network tags, secure tags and service accounts", [S2, S3]),
        N("gcp-pca.13", "Network security at scale: hierarchical firewall policies, intrusion prevention and Secure Web Proxy", 6,
          "Protect networks across an organisation with hierarchical and global firewall policies, Cloud NGFW Enterprise and controlled egress.",
          ["policy order: hierarchical firewall policies (organisation and folders) -> global and regional network firewall policies -> VPC firewall rules; goto_next",
           "Cloud NGFW tiers: Essentials, Standard (FQDN, geolocation and threat intelligence objects) and Enterprise (intrusion prevention with TLS inspection, firewall endpoints)",
           "secure tags with IAM control versus network tags",
           "egress control: Secure Web Proxy, Cloud NAT and Private Google Access",
           "Cloud IDS (detection) versus NGFW Enterprise (prevention); Packet Mirroring",
           "VPC Flow Logs and firewall rules logging for evidence",
           "separation of duties: security team owns the hierarchical policy, app teams own their project rules"],
          "an organisation tree with a hierarchical firewall policy at the top, folder policies below and project rules at the leaves, and a packet passing each in order.", [S2, S3]),
    ],
    "labs": [
        LAB("Lab: Put a global load balancer and Cloud Armor in front of Cloud Run", 7, 35,
            ["Deploy the sample container us-docker.pkg.dev/cloudrun/container/hello to Cloud Run as 'front-demo' with ingress set to internal and Cloud Load Balancing.",
             "Create a serverless network endpoint group for the service and a global backend service that uses it.",
             "Create a URL map, a target HTTP proxy, a global forwarding rule on port 80, and open the load balancer's IP address (allow a few minutes).",
             "Create a Cloud Armor security policy with a rate-limiting rule (for example 20 requests a minute per IP) and attach it to the backend service.",
             "Send 40 quick requests with a curl loop and see 429 responses once the limit is reached."],
            "The load balancer IP serves the Cloud Run page and the curl loop shows 429 responses after the limit.",
            "Delete the forwarding rule, target proxy, URL map, backend service, network endpoint group, security policy and Cloud Run service."),
    ],
    "quiz": {"focus": [
        "Global VPCs and regional subnets",
        "Shared VPC versus VPC Network Peering",
        "Private Service Connect for managed services",
        "HA VPN versus Dedicated and Partner Interconnect",
        "Cross-Cloud Interconnect for multicloud",
        "Cloud Router and dynamic routing mode",
        "Choosing a load balancer type",
        "Cloud Armor rules and rate limiting",
        "Hierarchical firewall policy evaluation order",
        "Cloud NGFW Enterprise intrusion prevention",
    ]},
})

# ------------------------------------------------------------------------------------------------ 6
S.append({
    "title": "Planning migrations and the road ahead",
    "lessons": [
        R("gcp-cdl.23", "Cloud migration terms: workloads, discovery and the six Rs", [S1]),
        N("gcp-pca.14", "Migration Center: discovery, assessment, TCO and planning migration waves", 6,
          "Use Migration Center to discover what runs today, assess it, estimate cost and plan migration waves with dependencies.",
          ["the migration journey: assess, plan, deploy (migrate), optimise",
           "discovery: the Migration Center discovery client, imports from RVTools or CMDB exports, and the Migration Center use-case tools",
           "assessment: grouping assets, right-sized Compute Engine and GKE recommendations, TCO and pricing reports compared with on-premises",
           "dependency mapping and planning waves: move what talks to each other together; pilot first",
           "network planning: IP ranges that don't overlap, connectivity before cut-over, DNS",
           "workload testing before cut-over and rollback plans",
           "migration documents: current-state and target architecture diagrams, a wave plan, a runbook"],
          "on-premises servers being discovered as dots, grouped into colour-coded waves by their dependency lines, with a TCO chart beside them.", [S1, S5]),
        N("gcp-pca.15", "Migrating workloads: Migrate to Virtual Machines, Migrate to Containers, VMware Engine and Bare Metal Solution", 7,
          "Choose the right tool to move each workload: rehost VMs, containerise them, lift a VMware estate or run special hardware.",
          ["Migrate to Virtual Machines: replicate VMs from VMware, AWS or Azure, test clones, then cut over with little downtime",
           "Migrate to Containers: turn suitable VMs into containers for GKE or Cloud Run",
           "Google Cloud VMware Engine: run vSphere workloads unchanged on dedicated nodes; networking through private connections; good for fast data-centre exits",
           "Bare Metal Solution for Oracle and other workloads that need dedicated hardware",
           "databases: Database Migration Service and homogeneous versus heterogeneous moves",
           "integrating with existing systems that stay: hybrid connectivity, API facades, legacy file interfaces (EHR's insurance integrations)",
           "decision rule: lease ending soon -> rehost first, modernise later"],
          "four workloads leaving a data centre along four paths: Migrate to VMs, Migrate to Containers, VMware Engine and Bare Metal Solution.", [S1, S2, S5]),
        N("gcp-pca.16", "Licensing and the financial impact of a migration: BYOL, licence-included images and TCO", 6,
          "Work out how software licences and pricing models change the cost of moving workloads to Google Cloud.",
          ["licence-included premium images (Windows Server, SQL Server, RHEL, SLES) versus bring your own licence (BYOL)",
           "BYOL with sole-tenant nodes for per-core or per-socket licences; Microsoft licence mobility",
           "Oracle and other database licences: Bare Metal Solution or moving to a managed open engine",
           "financial impact: CapEx to OpEx, TCO with Migration Center, committed use discounts, migration credits and programmes",
           "running two environments during migration costs money: plan the overlap",
           "reporting the business case: costs, savings, risks and timeline"],
          "a cost chart before and after migration with bars for licences, hardware and operations, and a toggle between BYOL and licence-included.", [S1, S4]),
    ],
    "labs": [],
    "quiz": {"focus": [
        "The six Rs of migration",
        "What Migration Center discovers and assesses",
        "Planning waves around dependencies",
        "Migrate to Virtual Machines and test clones",
        "Migrate to Containers candidates",
        "When to choose Google Cloud VMware Engine",
        "Bare Metal Solution use cases",
        "BYOL and sole-tenant nodes",
        "Licence-included premium images",
        "Building the financial case for a migration",
    ]},
})

# ------------------------------------------------------------------------------------------------ 7
S.append({
    "title": "Designing AI and ML solutions on Google Cloud",
    "lessons": [
        R("gcp-ai.06", "Google's foundation models: Gemini, Gemma, Imagen and Veo", [S1]),
        R("gcp-ai.07", "Gemini Enterprise Agent Platform: Model Garden, Agent Studio, AutoML and MLOps", [S1, S2]),
        R("gcp-ai.08", "Google's pre-built AI APIs: speech, translation, documents, vision, video and language", [S2]),
        R("gcp-ai.02", "Agent Search: connecting enterprise data to agents", [S1, S2]),
        N("gcp-pca.17", "AI in business workflows: Gemini Enterprise agents, Gemini Notebook and models from Model Garden", 6,
          "Design how people and applications use AI: Gemini Enterprise agents and Gemini Notebook for staff, and Model Garden models inside your own solution.",
          ["Gemini Enterprise: search, assistants and agents across company data with connectors; prebuilt and custom agents; governance",
           "Gemini Notebook (formerly NotebookLM, the name in the exam guide): research and summaries grounded in uploaded sources",
           "Model Garden: first-party (Gemini, Imagen, Veo), partner (for example Claude) and open models (Gemma, Llama); deploy to an endpoint or call as a managed API",
           "choosing a model: quality, latency, cost, context length, data residency, tuning",
           "integrating models into an app: Agent Platform APIs, grounding with Agent Search, function calling",
           "human-in-the-loop review for generated content (Cymbal's catalog), explainability and audit (Altostrat)",
           "differentiating Google AI APIs (Search, Conversation, Vision, Image, Video, Audio) from foundation models"],
          "a staff member using Gemini Enterprise and Gemini Notebook on one side, an app calling a Model Garden model through Agent Platform on the other.", [S1, S2]),
        N("gcp-pca.18", "End-to-end ML on Agent Platform: pipelines, data integration and MLOps", 7,
          "Design an ML lifecycle on Gemini Enterprise Agent Platform: prepare data, train, evaluate, deploy and monitor with Agent Platform Pipelines.",
          ["the ML lifecycle: data, training, evaluation, deployment, monitoring, retraining",
           "Agent Platform Pipelines (Kubeflow Pipelines or TFX): reproducible, scheduled workflows with metadata and lineage",
           "preparing for data integration: BigQuery as the source, Dataflow for preparation, Feature Store on BigQuery, managed datasets",
           "training options: AutoML, custom training jobs, tuning foundation models",
           "Model Registry, endpoints for online prediction and batch prediction",
           "model monitoring for skew and drift; continuous evaluation",
           "cost and governance: labels, service accounts per pipeline, VPC Service Controls around data"],
          "a looping pipeline diagram: BigQuery data -> prepare -> train -> evaluate -> register -> deploy -> monitor, with a retrain arrow back to the start.", [S2]),
        R("gcp-ai.10", "AI-optimised infrastructure: AI Hypercomputer, TPUs and GPUs", [S1, S2]),
        N("gcp-pca.19", "Training and serving at scale: GPUs, TPUs, consumption models and where to run them", 6,
          "Choose accelerators, a consumption model and a platform for large-scale training and serving.",
          ["GPUs versus TPUs: framework support, model type, scale; A- and G-series VMs, TPU slices",
           "consumption models: on-demand, Spot, reservations and committed use, Dynamic Workload Scheduler flex-start and calendar mode",
           "where to run: Agent Platform custom training and endpoints (managed), GKE with GPU and TPU node pools (control), Cloud Run with GPUs for serverless inference, Cloud Run functions for light event-driven AI tasks",
           "large-scale training: multi-host slices, checkpointing to Cloud Storage or Managed Lustre, Cluster Director",
           "serving optimisation: autoscaling endpoints, batching, smaller models, caching",
           "quotas and capacity: request accelerators early, by region"],
          "a training job spread across a TPU slice with checkpoints to storage, next to a serving path that autoscales GPUs on GKE and Cloud Run.", [S2]),
    ],
    "labs": [
        LAB("Lab: Call a Gemini model and a pre-built AI API from Cloud Shell", 5, 25,
            ["Enable the Agent Platform API (aiplatform.googleapis.com) and the Cloud Vision API in your project.",
             "In Cloud Shell, send a prompt to a current Gemini model with curl and the generateContent endpoint, using gcloud auth print-access-token for the bearer token.",
             "Ask the model to summarise a short paragraph and to return three tags as JSON.",
             "Send a public sample image URL to the Cloud Vision API's images:annotate endpoint with LABEL_DETECTION and compare the labels with what you see.",
             "Note which tasks fitted a foundation model and which fitted the pre-built API."],
            "You have a JSON response from the Gemini model with a summary and tags, and a Vision API response with labels.",
            "Nothing to delete; disable the two APIs if you won't use them again."),
    ],
    "quiz": {"focus": [
        "Gemini, Gemma, Imagen and Veo use cases",
        "What Agent Platform and Model Garden provide",
        "Pre-built AI APIs versus foundation models",
        "Grounding answers with Agent Search",
        "Gemini Enterprise and Gemini Notebook for staff",
        "Human-in-the-loop review of generated content",
        "Agent Platform Pipelines for the ML lifecycle",
        "Feature Store and BigQuery as ML data sources",
        "GPUs versus TPUs and consumption models",
        "Where to serve a model: Agent Platform, GKE or Cloud Run",
    ]},
})

# ------------------------------------------------------------------------------------------------ 8
S.append({
    "title": "Designing for security",
    "lessons": [
        R("gcp-start.02", "The resource hierarchy: organization, folders, projects, labels and tags", [S3]),
        R("gcp-core.07", "IAM policies: principals, roles, bindings and inheritance", [S3]),
        R("gcp-core.10", "Guardrails: organization policies, IAM conditions, deny policies and Privileged Access Manager", [S3]),
        N("gcp-pca.20", "Separation of duties and a secure resource hierarchy", 6,
          "Design folders, projects, groups and roles so that no single person or team can both make and approve a risky change.",
          ["separation of duties: different people deploy, approve, audit and manage keys; why it matters for compliance",
           "a hierarchy for security: folders per environment or business unit, separate projects for shared services, logging, security and keys",
           "groups not individuals; predefined roles; custom roles only when needed",
           "key management separated from data: KMS keys in their own project, the Cloud KMS CryptoKey Encrypter/Decrypter role versus the KMS Admin role",
           "break-glass access and Privileged Access Manager for just-in-time elevation",
           "the security foundations blueprint and landing zones as a starting point",
           "auditing that the separation holds: Policy Analyzer and IAM recommender"],
          "an organisation tree with folders for prod and non-prod, separate projects for logging and keys, and three teams each holding a different key.", [S3]),
        R("gcp-security.01", "Cloud KMS: key rings, keys, rotation and CMEK", [S3]),
        N("gcp-pca.21", "Encryption choices: default encryption, CMEK, Autokey, Cloud HSM, Cloud EKM and Confidential Computing", 7,
          "Choose the encryption and key control model a requirement calls for, from Google default encryption to external keys and data in use.",
          ["default: all data encrypted at rest and in transit by Google with no setup",
           "customer-managed encryption keys (CMEK) in Cloud KMS: you control rotation, disable and destroy; supported services",
           "Cloud KMS Autokey: keys created on demand with the right settings for each resource",
           "Cloud HSM: FIPS 140-2 Level 3 hardware keys; Cloud External Key Manager (EKM): keys held outside Google, with Key Access Justifications",
           "customer-supplied encryption keys (CSEK) are being retired: prefer CMEK",
           "Confidential Computing: Confidential VMs and GKE nodes protect data in use",
           "secret management with Secret Manager; certificates with Certificate Manager",
           "decision rules: 'control rotation' -> CMEK; 'keys never in Google' -> EKM; 'hardware-backed' -> Cloud HSM"],
          "a ladder of key control from Google default to CMEK, Cloud HSM and Cloud EKM, with control rising and convenience falling.", [S3]),
        R("gcp-security.02", "Secret Manager, Parameter Manager and Certificate Manager", [S3]),
        R("gcp-iam.01", "Service accounts done right: impersonation, short-lived tokens and Workload Identity Federation", [S3]),
        N("gcp-pca.22", "Secure remote access: Identity-Aware Proxy, Chrome Enterprise Premium and context-aware access", 6,
          "Give people and machines access to apps and VMs without a VPN or public IPs, based on identity and context.",
          ["Identity-Aware Proxy for web apps (on load balancers, Cloud Run and App Engine) and IAP TCP forwarding for SSH and RDP",
           "context-aware access with Access Context Manager: access levels by device, IP and location",
           "Chrome Enterprise Premium (formerly BeyondCorp Enterprise): zero-trust access with threat and data protection in the browser",
           "service account impersonation for admins and pipelines instead of keys",
           "Workload Identity Federation for code running on other clouds or CI systems; Workload Identity Federation for GKE",
           "access for Active Directory users: federation with Cloud Identity or Workforce Identity Federation",
           "decision rule: 'no public IP and no VPN for admin SSH' -> IAP TCP forwarding"],
          "a remote worker reaching an internal app through IAP with a device check, while an admin SSHes to a VM with no public IP through an IAP tunnel.", [S3]),
        R("gcp-core.36", "Security foundations: shared responsibility, Security Command Center and VPC Service Controls", [S3]),
        N("gcp-pca.23", "VPC Service Controls in depth: perimeters, access levels, bridges and dry-run mode", 6,
          "Design service perimeters that stop data leaving through Google APIs, and roll them out safely.",
          ["the problem: stolen credentials copying data from BigQuery or Cloud Storage to another project",
           "service perimeters around projects and the services they protect",
           "access levels and ingress and egress rules for trusted callers",
           "perimeter bridges and shared perimeters between projects",
           "dry-run mode and the VPC Service Controls troubleshooter before enforcing",
           "with Private Google Access and restricted.googleapis.com from on-premises",
           "VPC Service Controls for AI services (Agent Platform) and data platforms"],
          "a dotted perimeter around two projects, an attacker's copy request to an outside project blocked at the line, and an ingress rule letting a trusted pipeline in.", [S3]),
        R(f"{D}.21", "Artifact Analysis, vulnerability scanning and Binary Authorization", [S3]),
        R("gcp-ai.09", "Google's Secure AI Framework (SAIF) and security across the ML lifecycle", [S3]),
        R("gcp-ai.05", "Model Armor: screening prompts and responses", [S3]),
    ],
    "labs": [
        LAB("Lab: Encrypt a bucket with your own key and use service account impersonation", 6, 30,
            ["Create a key ring and a symmetric key in Cloud KMS in your region with a 90-day rotation period.",
             "Grant the Cloud Storage service agent the Cloud KMS CryptoKey Encrypter/Decrypter role on the key (find it with gcloud storage service-agent).",
             "Create a bucket with that key as its default (--default-encryption-key), upload a file and check its kmsKeyName with gcloud storage objects describe.",
             "Create a service account 'reader-sa', grant it Storage Object Viewer on the bucket, and grant yourself Service Account Token Creator on it.",
             "Read the object with --impersonate-service-account=reader-sa and confirm that writing is refused."],
            "The object shows your KMS key as its kmsKeyName, and reading as reader-sa works while writing is denied.",
            "Delete the object and bucket, the service account, and schedule the key version for destruction (key rings can't be deleted)."),
    ],
    "quiz": {"focus": [
        "Policy inheritance in the resource hierarchy",
        "Separation of duties with folders, projects and groups",
        "CMEK versus Cloud HSM versus Cloud EKM",
        "Autokey and CSEK retirement",
        "Secret Manager for credentials",
        "Service account impersonation and keyless access",
        "Identity-Aware Proxy and context-aware access",
        "VPC Service Controls perimeters and dry-run mode",
        "Binary Authorization and supply chain security",
        "Model Armor and securing AI",
    ]},
})

# ------------------------------------------------------------------------------------------------ 9
S.append({
    "title": "Designing for compliance",
    "lessons": [
        N("gcp-pca.24", "Designing for compliance: health records, children's privacy, payment cards and SOC 2", 7,
          "Map a compliance requirement to Google Cloud controls and the shared responsibility for each.",
          ["legislation and regulation: health record privacy (for example HIPAA in the US, with a Business Associate Agreement), children's privacy (COPPA), data privacy (GDPR and similar laws), data ownership and sovereignty",
           "commercial obligations: PCI DSS for card data, handling personally identifiable information (PII)",
           "industry certifications: SOC 1, 2 and 3, ISO 27001, 27017 and 27018; the Compliance Reports Manager",
           "shared responsibility: Google's certifications cover the platform, you configure and operate your workload compliantly",
           "design patterns: isolate regulated data in its own projects and perimeters, CMEK, tokenise card numbers, least privilege, logging",
           "Sensitive Data Protection: discover, classify, mask and de-identify PII in Cloud Storage and BigQuery",
           "worked examples: EHR Healthcare (health records), KnightMotives (EU data protection), Cymbal (customer data)"],
          "a compliance requirement card pointing to controls on Google Cloud, with a line dividing what Google certifies from what the customer configures.", [S3]),
        N("gcp-pca.25", "Data residency and sovereignty: Assured Workloads, resource locations and sovereign cloud options", 6,
          "Keep data and operations in the right country or region with location policies, Assured Workloads and sovereign controls.",
          ["data residency versus data sovereignty versus operational sovereignty",
           "the resource locations organisation policy constraint (gcp.resourceLocations) and value groups such as in:eu-locations",
           "Assured Workloads: control packages (for example EU Data Boundary, FedRAMP, IL4) that set location, personnel and key controls on a folder",
           "Access Transparency and Access Approval for Google staff access",
           "Cloud EKM and Key Access Justifications for key sovereignty",
           "sovereign cloud offerings with local partners and Google Distributed Cloud air-gapped for disconnected needs",
           "checking which services support a location or a control package before designing"],
          "a map with an EU boundary drawn around regions, a folder with an Assured Workloads badge, and a request from outside the boundary turned away.", [S3]),
        N("gcp-pca.26", "Audit logging for compliance: Cloud Audit Logs, Access Transparency, retention and evidence", 6,
          "Design logging that proves who did what, keeps it as long as rules require, and makes it hard to tamper with.",
          ["Cloud Audit Logs: Admin Activity (always on), Data Access (off by default except BigQuery), System Event and Policy Denied",
           "turning on Data Access logs for sensitive services; cost versus coverage",
           "aggregated sinks at the organisation or folder to a central logging project, BigQuery or Cloud Storage",
           "retention: log bucket retention, locked log buckets, Cloud Storage retention policies and Bucket Lock",
           "Access Transparency logs of Google staff actions",
           "audits: giving auditors read access, exporting evidence, Security Command Center compliance views",
           "redacting sensitive data in logs"],
          "audit log streams from many projects flowing into a central, locked log bucket, with an auditor reading a filtered view.", [S3, S6]),
        R("gcp-cdl.37", "How Google Cloud earns trust: audits, transparency, data residency and digital sovereignty", [S3]),
    ],
    "labs": [
        LAB("Lab: Find and mask personal data with Sensitive Data Protection", 1, 20,
            ["Enable the Sensitive Data Protection API (dlp.googleapis.com).",
             "In Cloud Shell, write a short text with a made-up name, email address and test card number (for example 4111 1111 1111 1111).",
             "Call the content:inspect endpoint with curl for the EMAIL_ADDRESS, PERSON_NAME and CREDIT_CARD_NUMBER infoTypes and read the findings and their likelihood.",
             "Call content:deidentify with a character mask so the card number and email address come back masked.",
             "In Logs Explorer, find the Data Access or Admin Activity audit entries for your calls (or note which audit log type would record them)."],
            "The inspect call returns findings for all three infoTypes and the de-identify call returns masked text.",
            "Nothing to delete; disable the API if you won't use it again."),
    ],
    "quiz": {"focus": [
        "Shared responsibility for compliance",
        "Health record privacy and a Business Associate Agreement",
        "PCI DSS and card data handling",
        "SOC 2 and the Compliance Reports Manager",
        "Sensitive Data Protection inspection and de-identification",
        "The resource locations organization policy",
        "Assured Workloads control packages",
        "Access Transparency and Access Approval",
        "Which audit logs are on by default",
        "Locked log buckets and retention for evidence",
    ]},
})

# ------------------------------------------------------------------------------------------------ 10
S.append({
    "title": "Analysing and defining technical processes",
    "lessons": [
        R(f"{D}.12", "CI/CD architecture on Google Cloud: Cloud Build, Cloud Deploy, Artifact Registry and third-party tools", [S4, S5]),
        R("core-cicd.03", "Testing in the pipeline: unit, integration and quality gates", [S4, S5]),
        N("gcp-pca.27", "Testing and validating software and infrastructure: load, integration and policy tests", 6,
          "Plan the tests that prove an application and its infrastructure work before and after release.",
          ["the test pyramid: unit, integration, end-to-end; where each runs in the pipeline",
           "load and performance testing: baseline, peak and soak tests; tools such as Locust or JMeter on GKE; watch quotas",
           "testing infrastructure as code: terraform validate and plan, terraform test, policy checks with Policy Controller or gcloud beta terraform vet",
           "testing with emulators and ephemeral environments",
           "validating a migration: data checks, parallel runs, canary users",
           "security testing: dependency and container scanning, DAST, penetration tests (no need to notify Google, but follow the Acceptable Use Policy)",
           "the SDLC: where architecture reviews and threat models fit"],
          "a pipeline with test gates at each stage, and a load test graph climbing to peak with the autoscaler keeping latency flat.", [S4, S5]),
        N("gcp-pca.28", "Troubleshooting and root cause analysis: a method, the tools and blameless postmortems", 6,
          "Find the root cause of an incident with a repeatable method and Google Cloud's observability tools, then prevent it from happening again.",
          ["a method: define the impact, gather signals, form hypotheses, test, fix, verify",
           "the tools: Cloud Monitoring dashboards, Logs Explorer, Error Reporting, Cloud Trace, Cloud Profiler, Gemini Cloud Assist investigations",
           "recent changes first: audit logs and deployment history",
           "the five whys and contributing factors rather than one person",
           "blameless postmortems: timeline, impact, root cause, action items with owners",
           "turning findings into fixes: alerts, runbooks, automation, design changes",
           "worked example: EHR's outages from misconfiguration and inconsistent monitoring"],
          "an incident timeline with signals from metrics, logs and traces converging on one bad deployment, then a postmortem card with action items.", [S4, S6]),
        N("gcp-pca.29", "Service catalogs and governed self-service: Service Catalog, Application Design Center and Infrastructure Manager", 6,
          "Let teams provision approved, compliant solutions on their own through a catalogue, templates and managed Terraform.",
          ["why a catalogue: speed for teams, guardrails for the platform team",
           "Service Catalog: share approved Terraform configurations and solutions with internal users",
           "Application Design Center: templates and application designs that teams deploy as governed applications",
           "Infrastructure Manager: Google-managed Terraform runs with state and history",
           "Private Marketplace and Cloud Marketplace for approved third-party products",
           "guardrails behind self-service: organisation policies, budgets, labels and naming",
           "measuring adoption and cost per team"],
          "a developer picking a 'three-tier web app' template from a catalogue, Infrastructure Manager deploying it into a project with guardrails already applied.", [S4, S5]),
    ],
    "labs": [],
    "quiz": {"focus": [
        "Where CI/CD stages and tools fit",
        "Unit, integration and end-to-end tests",
        "Load, peak and soak tests",
        "Testing Terraform with plan, test and policy checks",
        "Penetration testing rules on Google Cloud",
        "A root cause analysis method",
        "Blameless postmortems and action items",
        "Service Catalog and approved solutions",
        "Infrastructure Manager for managed Terraform",
        "Guardrails behind self-service",
    ]},
})

# ------------------------------------------------------------------------------------------------ 11
S.append({
    "title": "Analysing and defining business processes",
    "lessons": [
        N("gcp-pca.30", "Stakeholders, change management and team readiness", 7,
          "Lead the people side of a cloud solution: influence stakeholders, manage change, assess skills and make decisions that stick.",
          ["stakeholder management: map interest and influence, tailor the message, influence through data and facilitation",
           "decision-making processes: who decides, who is consulted (RACI), architecture review boards, decision records",
           "change management: communicate why, train, pilot, celebrate early wins, handle resistance",
           "team assessment and skills readiness: skills gap analysis, training paths, certifications, a cloud centre of excellence",
           "customer success management: adoption, success criteria, regular reviews",
           "business continuity as a business process: roles, communications, exercises",
           "worked example: KnightMotives' upskilling and business-technical communication goals"],
          "a stakeholder map with four quadrants, then a change curve with training and early wins lifting the team through the dip.", [S4]),
        R("gcp-cdl.38", "From CapEx to OpEx: what the cloud does to total cost of ownership", [S4]),
        R(f"{D}.38", "FinOps on Google Cloud: billing data, labels, budgets and observability costs", [S4]),
        R(f"{D}.39", "Compute savings: committed-use and sustained-use discounts, Spot VMs and network tiers", [S4]),
    ],
    "labs": [],
    "quiz": {"focus": [
        "Mapping stakeholders by interest and influence",
        "Facilitation and influencing with data",
        "RACI and decision records",
        "Steps of change management",
        "Skills gap analysis and training plans",
        "Customer success management",
        "CapEx versus OpEx",
        "FinOps practices: labels, budgets and billing export",
        "Committed use versus sustained use discounts",
        "Business continuity as a process",
    ]},
})

# ------------------------------------------------------------------------------------------------ 12
S.append({
    "title": "Managing implementation",
    "lessons": [
        R(f"{D}.07", "Managing environments: staging, production, ephemeral and serverless", [S5]),
        R(f"{D}.17", "Canary, blue/green and traffic splitting on Cloud Run and GKE, with success metrics", [S5, S6]),
        N("gcp-pca.31", "API management with Apigee: proxies, products, security and analytics", 6,
          "Design how APIs are published, secured and measured with Apigee, and when a lighter API gateway is enough.",
          ["why API management: one front door for partners and apps, security, quotas, versioning, analytics",
           "Apigee concepts: API proxies, policies, environments, API products, developer apps and keys, the developer portal",
           "security: OAuth 2.0, API keys, spike arrest and quotas, Advanced API Security",
           "hybrid: Apigee hybrid runtime on GKE on-premises or other clouds",
           "API Gateway for simple serverless back ends versus Apigee for full lifecycle management",
           "best practices: versioning, consistent errors, pagination, backwards compatibility",
           "worked example: EHR Healthcare onboarding insurance providers through managed APIs"],
          "partners calling an Apigee proxy that checks a key and a quota before forwarding to Cloud Run and a legacy system, with an analytics dashboard beside it.", [S5]),
        R(f"{D}.05", "Infrastructure as code on Google Cloud: Terraform, Infrastructure Manager, Config Connector, Helm and Application Design Center", [S5]),
        N("gcp-pca.32", "Developer tools: Cloud Shell Editor, Cloud Code and local emulators", 6,
          "Use Google Cloud's developer tools and emulators to build and test against Google Cloud services quickly and cheaply.",
          ["Cloud Shell: a terminal with gcloud, kubectl, Terraform and 5 GB of home storage; Cloud Shell Editor for editing in the browser",
           "Cloud Code for VS Code and JetBrains: Kubernetes and Cloud Run development, Gemini Code Assist",
           "the SDK tools: gcloud (including gcloud storage), bq, and the older gsutil still named in the guide",
           "emulators: Pub/Sub, Firestore, Bigtable, Spanner and Datastore with gcloud emulators or gcloud beta emulators; environment variables such as PUBSUB_EMULATOR_HOST",
           "why emulators: fast tests, no cost, no shared state; limits compared with the real service",
           "Cloud Workstations for managed, secure developer environments"],
          "a developer's laptop running the Pub/Sub emulator in a test, then the same code pointed at the real Pub/Sub by changing one environment variable.", [S5]),
        N("gcp-pca.33", "Calling Google APIs well: client libraries, credentials, retries and quotas", 6,
          "Write and review code that calls Google Cloud APIs securely and reliably.",
          ["Cloud Client Libraries (idiomatic, recommended) versus Google API Client Libraries (generated) versus REST and gRPC",
           "Application Default Credentials: the lookup order; attached service accounts in production, no key files",
           "retries with exponential backoff and jitter for 429 and 5xx errors; idempotency",
           "quotas and rate limits: request increases, batch requests, pagination",
           "regional endpoints and Private Service Connect endpoints for APIs",
           "least-privilege scopes and roles for the calling identity",
           "observability: client-side metrics and tracing"],
          "code calling an API, getting a 429, waiting longer each time with jitter, then succeeding; a side panel showing the ADC lookup order.", [S5]),
        R("gcp-ace.01", "The gcloud CLI in depth: configurations, properties, output formats and filters", [S5]),
    ],
    "labs": [
        LAB("Lab: Test with the Pub/Sub emulator, then deploy the real topic with Terraform", 5, 30,
            ["In Cloud Shell, start the Pub/Sub emulator with gcloud beta emulators pubsub start and set PUBSUB_EMULATOR_HOST in a second tab with gcloud beta emulators pubsub env-init.",
             "Install the Python client (pip install google-cloud-pubsub) and run a short script that creates a topic and subscription and publishes and pulls a message against the emulator.",
             "Stop the emulator and unset PUBSUB_EMULATOR_HOST.",
             "Write a main.tf with the google provider that creates a Pub/Sub topic and subscription, then run terraform init, plan and apply.",
             "Run the same script against the real topic (skip the create steps) and see the message arrive."],
            "The script works against the emulator and against the real topic, and terraform state list shows the topic and subscription.",
            "Run terraform destroy and delete the main.tf folder."),
    ],
    "quiz": {"focus": [
        "Environments and promotion between them",
        "Canary versus blue/green releases",
        "Apigee proxies, products and developer apps",
        "Apigee versus API Gateway",
        "Terraform and Infrastructure Manager",
        "Cloud Shell, Cloud Shell Editor and Cloud Code",
        "Emulators for Pub/Sub, Firestore, Bigtable and Spanner",
        "Application Default Credentials",
        "Retries with exponential backoff",
        "gcloud, gcloud storage and bq",
    ]},
})

# ------------------------------------------------------------------------------------------------ 13
S.append({
    "title": "Ensuring solution and operations excellence",
    "lessons": [
        N("gcp-pca.34", "The operational excellence pillar: readiness, incidents, automation and continuous improvement", 6,
          "Apply the operational excellence principles of the Well-Architected Framework to run a solution well.",
          ["ensure operational readiness and performance with CloudOps: SLOs, runbooks, capacity, launch reviews",
           "manage incidents and problems: on-call, alerting, escalation, postmortems",
           "manage and optimise cloud resources: right-sizing, autoscaling, clean-up",
           "automate and manage change: infrastructure as code, CI/CD, progressive rollouts",
           "continuously improve and innovate: reviews, feedback loops, learning from incidents",
           "observability and AI assistance: Gemini Cloud Assist and Active Assist",
           "turning the pillar into a checklist for a design review"],
          "five operational excellence principles as gears turning together, with an incident feeding back into continuous improvement.", [S6]),
        R("gcp-core.32", "Cloud Monitoring: dashboards, uptime checks and alerting policies", [S6]),
        R("gcp-ops.03", "SLOs in Cloud Monitoring: services, Cloud Run, Cloud Service Mesh and burn-rate alerts", [S6]),
        R(f"{D}.33", "Alerting policies people act on, and third-party notification channels", [S6]),
        R("gcp-ace.21", "Diagnosing applications: Cloud Profiler, Query Insights and index advisor", [S6]),
        R("gcp-ops.02", "Cloud Deploy: delivery pipelines, targets, releases and rollouts", [S5, S6]),
        N("gcp-pca.35", "Supporting solutions in production: Customer Care, Service Health and escalation", 6,
          "Plan how a deployed solution is supported: who answers, how issues reach Google, and how users are kept informed.",
          ["Google Cloud Customer Care plans (Standard, Enhanced, Premium) and what each adds: response times, Technical Account Manager",
           "creating and escalating support cases: priority levels, information to include",
           "Personalized Service Health and the Service Health dashboard for Google-side incidents",
           "your own support model: tiers, runbooks, on-call rotation, status pages",
           "knowledge bases and handover from project to operations",
           "measuring support quality: time to acknowledge, time to resolve, ticket trends"],
          "a user's report flowing from the help desk to on-call to a Google support case, with Personalized Service Health showing a Google incident alongside.", [S6]),
        N("gcp-pca.36", "Quality and reliability in production: chaos engineering, load testing and penetration testing", 6,
          "Prove a production solution is reliable and secure with controlled experiments, and judge quality with the right measures.",
          ["quality control measures: SLOs and error budgets, defect rates, change failure rate and the other DORA metrics",
           "chaos engineering: a hypothesis, a small blast radius, inject failure (stop VMs, add latency, fail a zone), observe, learn; game days",
           "load testing in production-like environments; testing autoscaling and quotas",
           "penetration testing on your own resources within the Acceptable Use Policy; Web Security Scanner",
           "fault injection with Cloud Service Mesh",
           "using results: fix weak points, update runbooks, adjust SLOs",
           "worked example: proving EHR's 99.9% target with a zone-failure game day"],
          "a chaos experiment: one zone switched off on a diagram, traffic shifting, the SLO graph staying green.", [S6]),
    ],
    "labs": [
        LAB("Lab: An uptime check, an alerting policy and an SLO for a Cloud Run service", 3, 30,
            ["Deploy the sample container us-docker.pkg.dev/cloudrun/container/hello to Cloud Run as 'ops-demo' with unauthenticated access.",
             "Create an uptime check for the service URL from three regions with a 1-minute interval.",
             "Create an alerting policy on the uptime check failing, with an email notification channel to yourself.",
             "In Monitoring > SLOs, define a 99% availability SLO for the Cloud Run service over a rolling 7 days and add a burn-rate alert.",
             "Make the check fail: set the service's ingress to internal with gcloud run services update ops-demo --ingress=internal, watch the uptime check turn red, then set --ingress=all again."],
            "The uptime check shows results from three regions, the alerting policy and the SLO exist, and you saw the check fail and recover.",
            "Delete the SLO, the alerting policy, the uptime check, the notification channel and the Cloud Run service."),
    ],
    "quiz": {"focus": [
        "The operational excellence principles",
        "Dashboards, uptime checks and alerting",
        "SLOs and burn-rate alerts",
        "Alerts people act on",
        "Profiling with Cloud Profiler and Query Insights",
        "Release management with Cloud Deploy",
        "Customer Care plans and escalation",
        "Personalized Service Health",
        "Chaos engineering and game days",
        "DORA metrics as quality measures",
    ]},
})

# ------------------------------------------------------------------------------------------------ 14
S.append({
    "title": "The four case studies",
    "lessons": [
        L("Case study: EHR Healthcare", 8,
          "Answer case-study questions about EHR Healthcare by mapping its requirements to Google Cloud designs.",
          ["the company: electronic health records SaaS growing fast, leaving colocation facilities (one lease expiring)",
           "existing environment: containerised web apps on Kubernetes, MySQL, SQL Server, Redis and MongoDB, legacy insurance integrations staying on-premises, Active Directory, open-source monitoring with ignored email alerts",
           "requirements to designs: 99.9% availability -> regional GKE and a global load balancer; consistent container management across environments -> GKE fleets (including on-premises); secure high-performance link -> Dedicated or Partner Interconnect with redundancy",
           "data: Cloud SQL for MySQL and SQL Server, Memorystore for Redis, MongoDB Atlas or Firestore; Database Migration Service",
           "logging, retention and alerting -> Cloud Logging and Monitoring with routed alerts; insights and predictions -> BigQuery and Agent Platform",
           "identity: federate Active Directory to Cloud Identity with Google Cloud Directory Sync and SSO",
           "compliance: health records privacy, CMEK, VPC Service Controls, audit logs",
           "practice questions worked through with elimination"],
          "the EHR Healthcare case study as a before-and-after architecture: colocation sites on the left, Google Cloud with Interconnect back to the legacy integrations on the right.", [S1, S2, S3, S4]),
        L("Case study: Cymbal Retail", 8,
          "Answer case-study questions about Cymbal Retail's generative AI catalogue, conversational commerce and stack modernisation.",
          ["the company: a fast-growing online retailer with a huge, hard-to-manage product catalogue",
           "catalogue enrichment: Gemini models to generate attributes and descriptions from supplier data, Imagen for image variations, a human-in-the-loop review app before publishing",
           "conversational commerce and discovery: virtual agents in web and app (CX Agent Studio / Conversational Agents) and product search with Agent Search for commerce (Discovery AI)",
           "replacing the IVR and manual call-centre orders: Customer Engagement Suite, Agent Assist",
           "stack modernisation: GKE, Cloud SQL and Memorystore, Pub/Sub and Dataflow instead of SFTP and batch ETL, Cloud Monitoring instead of Grafana, Nagios and Elastic",
           "security and compliance: customer data protection, Sensitive Data Protection, Model Armor",
           "scalability for a large catalogue and growth",
           "practice questions worked through with elimination"],
          "Cymbal's three goals as three lanes: catalogue enrichment with Gemini and human review, conversational shopping with agents and search, and the modernised stack beneath both.", [S1, S2, S3]),
        L("Case study: Altostrat Media", 8,
          "Answer case-study questions about Altostrat Media's generative AI content platform on Google Cloud.",
          ["the company: a media company with a large library of audio and video, already on GKE, Cloud Storage, BigQuery and Cloud Run functions, with some on-premises ingestion and archive",
           "summaries and metadata: Gemini multimodal models for summarisation, Speech-to-Text, Video Intelligence and Vision for metadata",
           "harmful content: AI-powered detection with safety filters, Model Armor and human review; auditable, explainable AI decisions",
           "natural language interaction and 24/7 support: agents and chat with Agent Platform and Conversational Agents; personalised recommendations",
           "cost-optimised storage: storage classes, Autoclass, lifecycle rules for growing media",
           "hybrid: GKE on-premises in a fleet, centralised CI/CD with Cloud Build and Cloud Deploy, secure hybrid connectivity",
           "observability: replace email alerts with alert routing; Managed Service for Prometheus",
           "practice questions worked through with elimination"],
          "a media file flowing from upload into Cloud Storage, through Gemini and the media APIs to summaries and tags in BigQuery, and out to a chat assistant for viewers.", [S1, S2, S3]),
        L("Case study: KnightMotives Automotive", 8,
          "Answer case-study questions about KnightMotives' AI-powered vehicle experience, dealer systems and data monetisation.",
          ["the company: a car maker moving from cars to an 'automotive experience', with BEV, hybrid and combustion models, mostly on-premises with a mainframe and an outdated ERP",
           "in-vehicle AI and rural connectivity: edge processing in the vehicle, sync when connected, Pub/Sub ingestion",
           "autonomous driving: large-scale training on TPUs and GPUs, simulation, data in Cloud Storage and BigQuery",
           "data monetisation: a governed data platform (BigQuery, Dataplex, Analytics Hub), privacy controls",
           "security after past breaches: Security Command Center, VPC Service Controls, incident response, training",
           "EU data protection: resource location policies, Assured Workloads EU controls, CMEK",
           "dealers and build-to-order: modern web apps on Cloud Run, APIs with Apigee to legacy systems, a CRM",
           "hybrid strategy, plant connectivity, upskilling; practice questions worked through with elimination"],
          "a car sending data from a rural road when it reconnects, the data landing in Google Cloud for training and dealer apps, with an EU boundary around the personal data.", [S1, S2, S3, S4]),
    ],
    "labs": [],
    "quiz": {"focus": [
        "EHR Healthcare: availability and container management",
        "EHR Healthcare: connecting to on-premises insurance systems",
        "EHR Healthcare: identity with Active Directory",
        "Cymbal Retail: catalogue enrichment with human review",
        "Cymbal Retail: conversational commerce and product discovery",
        "Cymbal Retail: replacing file-based integrations",
        "Altostrat Media: harmful content detection and explainability",
        "Altostrat Media: storage cost optimisation",
        "KnightMotives: EU data protection",
        "KnightMotives: data monetisation and AI infrastructure",
    ]},
})

# ------------------------------------------------------------------------------------------------ 15
S.append({
    "title": "Final review and exam readiness",
    "lessons": [
        L("Final review: designing, provisioning and securing solutions", 8,
          "Recall the key decisions and traps from sections 1 to 3 of the exam guide in one pass.",
          ["the Well-Architected pillars and requirement types",
           "availability, DR and scalability decision rules",
           "compute, storage, data processing and network choices with one-line rules",
           "migration tools and licensing",
           "AI and ML design choices and current product names",
           "security and compliance controls: hierarchy, IAM, keys, perimeters, residency, audit logs",
           "the most common traps: unmanaged answers when a managed one fits, single-zone designs for high availability, keys in code"],
          "a one-page decision map filling in section by section, with traps marked in red.", [S1, S2, S3]),
        L("Final review: processes, implementation and operations", 7,
          "Recall the key decisions and traps from sections 4 to 6 of the exam guide in one pass.",
          ["SDLC, CI/CD, testing and troubleshooting",
           "service catalogues and governed provisioning",
           "stakeholders, change management, skills and cost",
           "advising teams: environments, releases, Apigee, IaC, developer tools and API best practices",
           "operational excellence, observability, release management, support and reliability testing",
           "the last week: re-read the four case studies, take both practice exams, review the gap list"],
          "a second decision map for sections 4 to 6, ending on a checklist for the last week before the exam.", [S4, S5, S6]),
        R("core-exam.06", "Using mock tests well: review, gap list and retake"),
        R("core-exam.07", "Exam day: online proctoring checklist and time management"),
    ],
    "labs": [],
    "quiz": {"focus": [
        "A design for 99.99% availability",
        "Choosing a DR pattern from RTO and RPO",
        "Choosing a data processing service",
        "Choosing a hybrid connection",
        "Choosing an encryption model",
        "Keeping data in a region",
        "Testing and releasing safely",
        "Advising on API management",
        "Alerting and SLOs",
        "Reliability testing in production",
    ]},
})

OUTLINE = {
    "slug": SLUG,
    "title": "Google Cloud Professional Cloud Architect Exam Prep",
    "subtitle": "Design, build and run secure, reliable and cost-effective solutions on Google Cloud, with the four case studies and two practice exams for the Professional Cloud Architect certification",
    "level": "intermediate to advanced",
    "project": "Your own Google Cloud lab project, set up with a budget and Cloud Shell, then used for a regional autohealing "
               "instance group, Cloud Run traffic splitting, a bucket designed for retention and recovery, a global load "
               "balancer with Cloud Armor, Gemini and Vision API calls, a CMEK bucket with service account "
               "impersonation, Sensitive Data Protection, the Pub/Sub emulator with Terraform, and uptime checks, alerts "
               "and an SLO, each cleaned up after the lab",
    "prerequisites": ["google-cloud-associate-cloud-engineer"],
    "exam": {"code": "Professional Cloud Architect", "domains": [
        {"tag": S1, "name": "Designing and planning a cloud solution architecture", "weight": "~25%"},
        {"tag": S2, "name": "Managing and provisioning a cloud solution infrastructure", "weight": "~17.5%"},
        {"tag": S3, "name": "Designing for security and compliance", "weight": "~17.5%"},
        {"tag": S4, "name": "Analyzing and optimizing technical and business processes", "weight": "~15%"},
        {"tag": S5, "name": "Managing implementation", "weight": "~12.5%"},
        {"tag": S6, "name": "Ensuring solution and operations excellence", "weight": "~12.5%"},
    ]},
    "page": {
        "description": (
            "<p>Prepare for the <strong>Google Cloud Professional Cloud Architect</strong> certification with short video "
            "lessons that explain, in plain English, how architects design solutions on Google Cloud. You turn business "
            "needs into requirements, design for availability, disaster recovery and scale with the Well-Architected "
            "Framework, choose compute, storage, data, network and AI services, plan migrations, and design security "
            "and compliance with IAM, Cloud KMS, VPC Service Controls and Assured Workloads.</p>"
            "<p>The course follows the current exam guide section by section, including what it added recently: "
            "generative AI on Agent Platform, Gemini Cloud Assist, Migration Center, Model Armor and chaos engineering. "
            "A full section walks through the four official case studies (EHR Healthcare, Cymbal Retail, Altostrat Media "
            "and KnightMotives Automotive). Every section ends with a quiz, many with a hands-on lab in your own project "
            "with clean-up steps, and two full practice exams test you at the end.</p>"
        ),
        "highlights": [
            "Follows the six sections and weights of the current Professional Cloud Architect exam guide",
            "A lesson for each of the four official case studies, with worked exam-style questions",
            "Design decisions explained with the Google Cloud Well-Architected Framework",
            "Generative AI architecture on Agent Platform, as the current case studies expect",
            "Hands-on labs in your own Google Cloud project, each with clean-up so costs stay small",
            "A 10-question quiz with explained answers after every section, and two full practice exams",
        ],
        "who_this_is_for": [
            "Anyone preparing for the Google Cloud Professional Cloud Architect exam",
            "Cloud engineers moving into solution architecture on Google Cloud",
            "Architects from AWS, Azure or on-premises who need to design on Google Cloud",
        ],
        "prerequisites": [
            "Hands-on Google Cloud basics: projects, IAM, VMs, networks and storage",
            "Our Associate Cloud Engineer course helps but isn't required; the course reuses its lessons where needed",
            "A Google Cloud account with the free trial or a small budget for the labs",
        ],
        "learning_outcomes": [
            "Turn business goals into requirements, KPIs and a design that meets them",
            "Design for high availability, disaster recovery, scale and cost with the Well-Architected Framework",
            "Choose compute, storage, database, data processing and network services with clear decision rules",
            "Plan migrations with Migration Center, the right migration tools and licensing",
            "Design generative AI and ML solutions on Gemini Enterprise Agent Platform",
            "Design security and compliance: hierarchy, IAM, encryption, VPC Service Controls and data residency",
            "Advise teams on CI/CD, testing, APIs with Apigee, infrastructure as code and operations",
            "Answer case-study questions on EHR Healthcare, Cymbal Retail, Altostrat Media and KnightMotives",
        ],
        "seo_title": "Google Cloud Professional Cloud Architect Exam Prep Course",
        "seo_description": "Prepare for the Google Cloud Professional Cloud Architect exam: design, security, migration, AI, networks and operations, the four case studies, labs and two practice exams.",
        "tools": ["Google Cloud", "Compute Engine", "Google Kubernetes Engine", "Cloud Run", "Cloud Storage",
                  "BigQuery", "Cloud Load Balancing", "Cloud Armor", "Cloud KMS", "VPC Service Controls",
                  "Gemini Enterprise Agent Platform", "Apigee", "Cloud Monitoring", "Terraform"],
    },
    "sections": S,
    "notes": [
        "Built from the official Professional Cloud Architect exam guide v6.1 and its four case studies (generator/inputs/exam-guides/google-cloud-professional-cloud-architect.md, read 24 Dec 2026): design ~25%, provisioning ~17.5%, security and compliance ~17.5%, processes ~15%, implementation ~12.5%, operations ~12.5%. Questions are scenario multiple choice, 20-30% on two of the four case studies: show the requirement, the decision rule and the trap answer.",
        "Labs run in the learner's own project (free trial or a small budget) from Cloud Shell; each lab ends with clean-up. Organization-level controls (organization policies, hierarchical firewall policies, VPC Service Controls, Assured Workloads) are taught but not required in labs: many personal accounts have no organization.",
        "New shared lessons gcp-pca.01-.36 (course-neutral; registered in gcp-shared.md). Reused as written: gcp-core.*, gcp-ace.*, gcp-cdl.*, gcp-start.*, gcp-iam.01, gcp-security.*, gcp-ops.*, gcp-ai.*, core-exam.*, core-cicd.03 and CB11 lessons. Course lessons are google-cloud-professional-cloud-architect.NN (exam, case-study method, the four case studies, two final reviews).",
    ],
    "source": "planned in a Claude session from the official Professional Cloud Architect exam guide and case studies; content written in Claude sessions",
}

def main() -> int:
    if PENDING:
        print("reused lessons not on main yet (left out; run again once they land): " + ", ".join(PENDING))
    if "--draft" in sys.argv:
        draft = {**OUTLINE, "sections": []}
        for s in S:
            own = [l for l in s["lessons"] if l["kind"] in ("new", "course")]
            if own:
                draft["sections"].append({"title": s["title"], "lessons": own, "labs": [], "quiz": s["quiz"]})
        save_outline(draft)
        return 0
    errs = validate_outline(OUTLINE)
    if errs:
        print("problems:\n  " + "\n  ".join(errs))
        return 1
    if "--check" in sys.argv:
        n = sum(len(s["lessons"]) for s in S)
        print(f"ok: {len(S)} sections, {n} lessons listed, {sum(len(s['labs']) for s in S)} labs")
        return 0
    save_outline(OUTLINE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
