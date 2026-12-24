"""The planned outline of Cloud Computing Fundamentals (wm-lms BLUEPRINT, CB44).

A vendor-neutral beginner course: what cloud computing is, service and deployment models, shared responsibility,
global infrastructure, compute, storage, networking, databases, identity and security, pricing, operations, and how
AWS, Azure and Google Cloud compare. Planned in a Claude session on 24 Dec 2026 from the current official docs (notes:
generator/inputs/research/cloud-computing-fundamentals.md). Not an exam course: no mock-test pack.

It reuses the intro lessons of the AWS, Azure and Google Cloud libraries and writes new shared `cloud-fund.*` lessons
(generator/inputs/cloud-fund-shared.md) only for the vendor-neutral gaps. Written in Claude sessions (no API key,
owner 22 Dec) against the generator's dry-run prompts and saved with tools/ingest_answers.py. Run once to write
courses/<slug>.yaml and the lesson and lab meta files (re-running keeps keys by title):

    python3 generator/inputs/outlines/cloud-computing-fundamentals.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tools.curriculum.core import validate_outline  # noqa: E402
from tools.curriculum.library import save_outline  # noqa: E402

SLUG = "cloud-computing-fundamentals"

CONSOLE = "your own free account on the cloud named in the lab title, in that cloud's web console in your browser"
AZURE = "your own Azure account (a free account works), in the Azure portal in your browser"
AWS = "your own AWS account (the Free plan works), in the AWS Management Console in your browser"
GCP = "your own Google Cloud account (the free trial works), in the Google Cloud console and Cloud Shell in your browser"
WEB = "any web browser; no cloud account needed (public pricing calculators)"


def N(ref, title, minutes, after, covers, show, analogy=""):
    """A new shared lesson (cloud-fund.*), written course-neutral so other courses can list it."""
    item = {"ref": ref, "kind": "new", "title": title, "minutes": minutes, "after": after, "covers": covers,
            "show": show, "exam": []}
    if analogy:
        item["analogy"] = analogy
    return item


def R(ref):
    """A shared library lesson reused as written: title, length and brief are the library's. It keeps its one video
    (whose job must name no course: wm-lms P10-41)."""
    meta = json.loads((ROOT / "lessons" / ref / "meta.json").read_text(encoding="utf-8"))
    brief = meta.get("brief") or {}
    item = {"ref": ref, "kind": "reuse", "title": meta["title"], "minutes": meta["minutes"],
            **{k: brief[k] for k in ("after", "covers", "show", "analogy") if k in brief}, "exam": []}
    item.setdefault("after", meta["title"])
    return item


def LAB(title, after_lesson, minutes, steps, done_when, cleanup, *, where, env="portal", ui="90%"):
    return {"title": title, "env": env, "where": where, "ui_share": ui, "minutes": minutes, "after_lesson": after_lesson,
            "steps": steps, "done_when": done_when, "cleanup": cleanup}


S = []

# ------------------------------------------------------------------------------------------------ 1
S.append({
    "title": "What cloud computing is",
    "lessons": [
        N("cloud-fund.01", "What cloud computing is: on-demand self-service and the five essential characteristics", 6,
          "Define cloud computing in plain words and recognise a real cloud service by its five essential characteristics.",
          ["cloud computing: renting computing (servers, storage, databases, networks, software) over the internet from a provider, when you need it, paying for what you use, instead of buying and running your own",
           "the widely used NIST definition (SP 800-145) and its five essential characteristics: on-demand self-service, broad network access, resource pooling, rapid elasticity, measured service",
           "each characteristic with an everyday example: a web form or API call instead of a purchase order; reachable from laptop or phone; many customers sharing pooled hardware but kept apart; scaling up for a sale and back down after; a meter like an electricity bill",
           "what is NOT cloud just because it is online: a rented server in a hosting company with a monthly contract and a support ticket to resize lacks self-service and elasticity",
           "the three big public clouds today: Amazon Web Services (AWS), Microsoft Azure and Google Cloud; many others exist (Oracle Cloud, IBM Cloud, Alibaba Cloud, regional providers)",
           "a first look at the vocabulary used for the rest of the lessons: provider, customer, workload, resource, region, service"],
          "a company buying a server box and waiting weeks, then the same company clicking 'create' and getting a server in a minute; then the five characteristics appear one by one as cards with an icon each.",
          "The cloud is like the electricity grid: you don't build a power station, you plug in and pay for the units you use."),
        R("gcp-cdl.02"),
        R("gcp-cdl.01"),
        N("cloud-fund.02", "How a cloud provider works: data centres, virtualisation and APIs", 6,
          "Explain what is behind a cloud service: huge data centres, virtualisation that slices hardware into many isolated machines, and APIs that let software ask for resources.",
          ["data centres: buildings full of racks of servers, storage and network gear, with power, cooling, physical security and fast links; providers group them into regions",
           "virtualisation: a hypervisor runs many virtual machines on one physical server, each with its own operating system, isolated from the others; examples of hypervisors: KVM, Xen, Hyper-V, and custom ones such as the AWS Nitro System",
           "beyond VMs: the same pooling idea applies to storage (data spread across many disks) and networks (software-defined networks laid over the physical one)",
           "the control plane and the data plane: the control plane takes your request (create, change, delete) and the data plane runs your workload",
           "everything is an API: the console, the command line and code all send the same API requests; that is what makes self-service and automation possible",
           "economies of scale: providers buy hardware and power in enormous volumes and spread the cost across millions of customers, so each pays less than running their own"],
          "zoom from a world map to a region, into a data centre, down a rack to one server, then the server splits into several virtual machines; finally a console click and a line of code both send the same API request to the control plane.",
          "A hypervisor is like a block of flats: one building, many separate homes, each with its own lock."),
        R("gcp-cdl.06"),
    ],
    "quiz": {"focus": [
        "The plain-words definition of cloud computing",
        "Recognising on-demand self-service",
        "Recognising rapid elasticity versus scalability on paper",
        "What measured service means for a bill",
        "Resource pooling and isolation between customers",
        "Why a monthly-contract hosted server is not really cloud",
        "What a hypervisor does",
        "Control plane versus data plane",
        "Why APIs make automation possible",
        "Latency versus bandwidth",
    ]},
})

# ------------------------------------------------------------------------------------------------ 2
S.append({
    "title": "Service models, deployment models and shared responsibility",
    "lessons": [
        R("gcp-cdl.08"),
        N("cloud-fund.03", "Serverless and managed services: beyond IaaS, PaaS and SaaS", 6,
          "Explain what serverless and managed services mean, how they relate to IaaS, PaaS and SaaS, and when they help.",
          ["the IaaS, PaaS, SaaS stack as a spectrum of how much you hand over, not three boxes",
           "managed services: the provider runs the software for you (a managed database, a managed Kubernetes control plane): you still choose sizes and settings",
           "serverless: no servers to see or size; it scales automatically, often to zero, and you pay per request or per second of use; examples: functions (AWS Lambda, Azure Functions, Cloud Run functions), serverless containers (Cloud Run, Azure Container Apps, AWS Fargate), serverless data (Amazon DynamoDB on-demand, BigQuery)",
           "functions as a service (FaaS): small pieces of code run in response to events such as an upload or an HTTP request",
           "trade-offs: less operations work and pay-per-use, but limits on run time and memory, cold starts, and more provider-specific designs",
           "a quick decision guide: steady heavy load you want full control of, VMs; a web app or API, a serverless container or PaaS; event handling, functions; a standard business tool, SaaS"],
          "a slider from 'you manage everything' to 'provider manages everything', with on-premises, IaaS, PaaS, serverless and SaaS placed along it; then a request counter driving a function from zero to many copies and back to zero.",
          "Serverless is like a taxi you call per trip: no car to park, no driver to pay while you sleep."),
        R("gcp-cdl.05"),
        N("cloud-fund.04", "The shared responsibility model on AWS, Azure and Google Cloud", 6,
          "Explain who secures what in the cloud, and how the line moves between IaaS, PaaS and SaaS on any of the three big clouds.",
          ["the idea: the provider secures the cloud itself (buildings, hardware, the global network, the virtualisation layer); the customer secures what they put in it",
           "the same model under three names: AWS 'security of the cloud versus security in the cloud', Microsoft's shared responsibility model, Google Cloud's 'shared fate', which adds secure defaults, blueprints and guidance to help customers",
           "how the line moves: with IaaS you patch the guest operating system and configure the firewall; with PaaS the provider patches the platform and you secure the code and its settings; with SaaS you mostly manage users, access and data",
           "always the customer's, in every model: data and who can see it, identities and access, device and account security, and configuration choices",
           "common real-world failures are on the customer side: a public storage bucket, an open database port, leaked access keys, no MFA",
           "a worked example: the same customer database on a VM, on a managed database service and inside a SaaS CRM, with the line drawn for each"],
          "a layered stack (data, identities, application, operating system, virtualisation, hardware, facilities) with a coloured line that slides down as the model moves from on-premises to IaaS to PaaS to SaaS; then three provider name cards side by side saying the same thing in different words.",
          "Renting a flat: the landlord fixes the roof and the wiring, but locking your door and who you give keys to is up to you."),
    ],
    "labs": [],
    "quiz": {"focus": [
        "Matching a scenario to IaaS, PaaS or SaaS",
        "What a managed service still leaves to you",
        "What makes a service serverless",
        "The main trade-offs of serverless",
        "Private, public, hybrid and multicloud scenarios",
        "What the provider always secures",
        "What the customer always secures",
        "Who patches the guest operating system on IaaS",
        "How Google Cloud's shared fate differs",
        "A typical customer-side misconfiguration",
    ]},
})

# ------------------------------------------------------------------------------------------------ 3
S.append({
    "title": "Global infrastructure, availability and resilience",
    "lessons": [
        N("cloud-fund.05", "Regions, availability zones and edge locations on AWS, Azure and Google Cloud", 7,
          "Explain regions, availability zones and edge locations, compare how AWS, Azure and Google Cloud name and use them, and choose a region for a workload.",
          ["a region: a geographic area with one or more data centres; each provider has dozens around the world and adds more every year, so check the provider's live map",
           "availability zones: separate data-centre locations inside a region with their own power, cooling and networking, close enough for fast links; AWS Availability Zones, Azure availability zones (not every Azure region has them), Google Cloud zones",
           "a few naming differences: Azure region pairs for disaster recovery and some non-paired regions; Google Cloud's global VPC network and multi-region services; AWS Local Zones and Wavelength Zones",
           "edge locations: smaller sites near users for content delivery and DNS (Amazon CloudFront, Azure Front Door, Cloud CDN), much more numerous than regions",
           "zonal, regional and global services: a VM lives in one zone, some storage is regional or multi-region, DNS and identity are global",
           "how to choose a region: closeness to users (latency), data residency and law, which services and machine types are offered there, price (it differs by region), and the sustainability of the region"],
          "a world map with region dots; zoom into one region showing three separate zone buildings linked by fast lines; then a row of three provider headings (AWS, Microsoft Azure, Google Cloud) with their terms underneath; then a checklist for choosing a region.",
          "A region is a city, its zones are separate neighbourhoods with their own power stations, and edge locations are corner shops near your house."),
        R("aws-core.05"),
        R("gcp-cdl.42"),
        N("cloud-fund.06", "Disaster recovery basics: RTO, RPO, backups and multi-region designs", 6,
          "Explain recovery time objective and recovery point objective, and match the common disaster recovery strategies to a business need and budget.",
          ["what a disaster is in the cloud: a zone or region outage, a bad deployment, deleted data, ransomware, a mistake in configuration",
           "RTO (recovery time objective): how long you can be down; RPO (recovery point objective): how much data, measured in time, you can afford to lose",
           "backups are the base: automatic, tested, kept in another location and protected from deletion (immutable or locked backups); a backup you have never restored is a hope, not a plan",
           "the four classic strategies from cheapest and slowest to dearest and fastest: backup and restore, pilot light, warm standby, active-active (multi-site)",
           "multi-zone versus multi-region: spreading across zones protects against a data-centre failure and is cheap; a second region protects against a regional failure and costs more",
           "each provider has backup and recovery services (AWS Backup and AWS Elastic Disaster Recovery, Azure Backup and Azure Site Recovery, Google Cloud Backup and DR Service); the ideas are the same everywhere"],
          "a timeline with the moment of failure in the middle, RPO measured backwards to the last good copy and RTO forwards to recovery; then four strategy cards on a cost-versus-speed chart.",
          "RPO is how many pages of your diary you can lose; RTO is how long you can go without a diary."),
    ],
    "quiz": {"focus": [
        "Region versus availability zone",
        "Why spread across zones",
        "What edge locations are used for",
        "Zonal versus regional versus global services",
        "Factors in choosing a region",
        "Scalability versus elasticity",
        "High availability versus disaster recovery",
        "RTO versus RPO in a scenario",
        "Ordering DR strategies by cost and speed",
        "Why backups must be tested and kept elsewhere",
    ]},
})

# ------------------------------------------------------------------------------------------------ 4
S.append({
    "title": "Getting started on AWS, Azure and Google Cloud",
    "lessons": [
        N("cloud-fund.07", "Free tiers and safe practice: AWS, Azure and Google Cloud accounts, budgets and clean-up", 7,
          "Open a practice account on any of the three clouds safely, understand what its free offer covers, and protect yourself with MFA, a budget alert and a clean-up habit.",
          ["AWS (accounts created since 15 July 2025): a Free plan with up to US$200 in credits (US$100 at sign-up, up to US$100 more for activities), for up to 6 months or until the credits are used; then upgrade to a paid plan or the account closes; some services stay always free",
           "Microsoft Azure free account: US$200 credit to use within 30 days, some popular services free for 12 months, and a list of always-free services; move to pay-as-you-go to keep going",
           "Google Cloud free trial: US$300 credit for 90 days for new customers, plus Free Tier products with monthly limits that stay free (for example one small e2-micro VM in some US regions)",
           "all three need a phone number and a card for identity checks; offers change, so read each provider's free page before you start; turn on MFA on the account straight away",
           "budgets and alerts: AWS Budgets, Microsoft Cost Management budgets, Google Cloud Billing budgets; a budget alert warns you, it does not stop spending",
           "the clean-up habit: one container per exercise (an AWS tag or stack, an Azure resource group, a Google Cloud project) and delete it at the end; stopped is not deleted (disks and IP addresses can still cost)"],
          "three columns, one per provider, each filling with its free offer, then a budget gauge with alert marks at 50, 80 and 100 percent; then a delete button removing one practice container with everything in it.",
          "A budget alert is a smoke alarm, not a sprinkler: it tells you, it doesn't put the fire out."),
        N("cloud-fund.08", "How each cloud organises resources: AWS accounts, Azure subscriptions and resource groups, Google Cloud projects", 7,
          "Map the resource hierarchy of AWS, Azure and Google Cloud and explain where billing, access and policies attach in each.",
          ["why a hierarchy: to separate teams and environments, to send bills to the right place, and to apply access and rules once to many resources",
           "AWS: resources live in an AWS account (the boundary for billing and security); AWS Organizations groups accounts into organizational units (OUs) under a management account, with service control policies; tags label resources",
           "Azure: a Microsoft Entra tenant, management groups, subscriptions (billing and access boundary), resource groups (lifecycle containers: delete the group, delete its contents), then resources; Azure Policy and role assignments inherit downwards",
           "Google Cloud: an organization node (tied to a Google Workspace or Cloud Identity domain), folders, projects (every resource belongs to one project; billing is linked per project), then resources; IAM policies and organization policies inherit downwards",
           "the same pattern three times: a top node for the company, groups for departments or environments, a working container, then resources; labels or tags across all of it",
           "a worked example: a small company with dev, test and prod mapped onto each cloud's hierarchy"],
          "three tree diagrams side by side, one per provider, built level by level (AWS Organizations to OUs to accounts; Microsoft Entra tenant to management groups to subscriptions to resource groups; Google Cloud organization to folders to projects), with a policy flowing down each tree.",
          "A hierarchy is like a company's filing cabinets: drawers per department, folders per project, and a rule written on the drawer applies to every folder inside."),
        N("cloud-fund.09", "Consoles, command lines, SDKs and APIs: four ways to drive any cloud", 6,
          "Use the right tool to work with a cloud: the web console, a cloud shell and command line, SDKs in code, or infrastructure as code, knowing they all call the same APIs.",
          ["the web console: AWS Management Console, Azure portal, Google Cloud console; good for learning, exploring and one-off tasks; mobile apps for checking on the go",
           "command lines: AWS CLI, Azure CLI and Azure PowerShell, the gcloud CLI; browser-based shells with the CLI already signed in: AWS CloudShell, Azure Cloud Shell, Cloud Shell on Google Cloud",
           "SDKs and client libraries for languages such as Python, JavaScript, Java, Go and .NET, used by applications and scripts",
           "APIs underneath: every action is an authenticated HTTPS request; the console and CLI are clients of the same API",
           "infrastructure as code as the fourth way: describe resources in files and let a tool create them repeatably (more later)",
           "AI assistants in the consoles (Amazon Q Developer, Microsoft Copilot in Azure, Gemini Cloud Assist) can explain and suggest, but you still check before you run"],
          "the same task, creating a storage bucket, shown four ways side by side: console clicks, one CLI command, five lines of Python, a short code file; all four arrows meet at one API endpoint.",
          ""),
    ],
    "labs": [
        LAB("Lab: Open a free cloud account safely with MFA and a budget alert", 1, 25,
            ["Choose one provider for your practice (AWS, Azure or Google Cloud) and read its current free offer page.",
             "Create the account with a strong, unique password, then turn on multi-factor authentication (MFA) for the sign-in straight away.",
             "Create a monthly budget of a small amount (for example US$5) with email alerts at 50%, 80% and 100%: AWS Budgets, Microsoft Cost Management > Budgets, or Billing > Budgets & alerts in Google Cloud.",
             "Create one practice container for these labs: an Azure resource group rg-cloudfund, a Google Cloud project cloudfund-labs-<initials>, or on AWS decide on the tag project=cloudfund for everything you create."],
            "MFA is on for your sign-in, a budget with three email alerts exists, and your practice container (or tag plan) is ready.",
            "Keep the account, the budget and the empty container for the next labs: none of them costs anything.",
            where=CONSOLE),
        LAB("Lab: Explore regions and run your first commands in a cloud shell", 3, 20,
            ["Open your provider's region list in the console and note three regions near you and whether each has availability zones.",
             "Open the browser shell (AWS CloudShell, Azure Cloud Shell in Bash, or Cloud Shell in the Google Cloud console).",
             "Run one command to list regions: aws ec2 describe-regions --output table, az account list-locations -o table, or gcloud compute regions list.",
             "Run one command to show who you are signed in as: aws sts get-caller-identity, az account show, or gcloud config list."],
            "You have listed regions from the command line and seen your signed-in identity and account, subscription or project.",
            "Nothing to delete; close the shell. (Cloud shells keep a small home directory for you at no charge within their limits.)",
            where=CONSOLE, env="cloudshell", ui="40%"),
    ],
    "quiz": {"focus": [
        "What each provider's free offer includes",
        "What happens when the AWS Free plan ends",
        "Why a budget alert is not a spending cap",
        "Why stopped resources can still cost money",
        "The AWS account as the billing and security boundary",
        "Azure subscriptions versus resource groups",
        "The Google Cloud project as the working container",
        "How policies inherit down a hierarchy",
        "Console versus CLI versus SDK",
        "What cloud shells give you",
    ]},
})

# ------------------------------------------------------------------------------------------------ 5
S.append({
    "title": "Compute: virtual machines, containers and serverless",
    "lessons": [
        R("gcp-cdl.24"),
        N("cloud-fund.10", "Virtual machines on three clouds: Amazon EC2, Azure Virtual Machines and Compute Engine", 7,
          "Describe how virtual machines work on the three clouds: sizes, images, disks, networking, scaling groups and the ways to pay.",
          ["the VM services: Amazon EC2, Azure Virtual Machines, Google Compute Engine; the same building blocks everywhere",
           "sizes: families tuned for general purpose, compute, memory, storage, and accelerators (GPUs; Google also offers TPUs); burstable small sizes for light work; names differ (t3.micro, B1s, e2-micro) but the idea is the same",
           "images: the operating system template (Linux distributions, Windows Server), public or your own; AMIs on AWS, images on Azure and Google Cloud",
           "disks attached over the network: Amazon EBS, Azure managed disks, Persistent Disk and Hyperdisk; plus fast temporary local disks that are lost when the VM stops",
           "groups that scale and heal: Amazon EC2 Auto Scaling groups, Azure Virtual Machine Scale Sets, managed instance groups on Google Cloud; usually behind a load balancer",
           "connecting and paying: SSH or RDP, or browser-based access without open ports (EC2 Instance Connect and Session Manager, Azure Bastion, IAP on Google Cloud); pay per second while running; discounts for commitments and spot capacity (covered later)"],
          "a VM card built piece by piece: size, image, disk, network, then copied into a group of three behind a load balancer; then a compare table with three headings (Amazon EC2, Azure Virtual Machines, Compute Engine) and one row per building block.",
          "Choosing a VM size is like renting a car: a small hatchback for town, a van for moving house, a sports car for speed; you pay more for the bigger one, by the hour."),
        R("core-containers.01"),
        N("cloud-fund.11", "Containers and Kubernetes services compared: Amazon ECS and EKS, AKS and Azure Container Apps, GKE and Cloud Run", 7,
          "Compare the ways each cloud runs containers, from managed Kubernetes to serverless containers, and pick one for a simple scenario.",
          ["why a service at all: running containers on many machines needs scheduling, restarts, scaling, networking and rolling updates",
           "container registries: Amazon ECR, Azure Container Registry, Artifact Registry on Google Cloud",
           "managed Kubernetes: Amazon EKS, Azure Kubernetes Service (AKS), Google Kubernetes Engine (GKE, with an Autopilot mode where Google manages the nodes); the provider runs the control plane, you run workloads",
           "provider-native orchestration: Amazon ECS, a simpler AWS-only scheduler, which can run on EC2 or on AWS Fargate (no servers to manage)",
           "serverless containers: Cloud Run on Google Cloud, Azure Container Apps, AWS Fargate (with ECS or EKS) and AWS App Runner (closed to new customers, so prefer the others for new work); you give an image, the platform runs and scales it, often to zero",
           "how to choose: Kubernetes for portability and big platforms with skills to run it; serverless containers for web apps and APIs with the least operations work"],
          "a container image moving from a laptop into a registry, then branching to two paths: a Kubernetes cluster with nodes and pods, and a serverless platform scaling from zero to many; then a compare table with three provider columns.",
          ""),
        N("cloud-fund.12", "Serverless functions compared: AWS Lambda, Azure Functions and Cloud Run functions", 6,
          "Explain how functions as a service work on the three clouds, with triggers, limits and pricing, and when to use them.",
          ["a function: a small piece of code that runs when an event happens; you upload code, the platform runs it and scales it",
           "the three services: AWS Lambda, Azure Functions, Cloud Run functions (formerly Cloud Functions, now part of Cloud Run)",
           "triggers: HTTP requests, file uploads to object storage, messages on a queue or topic, database changes, schedules",
           "limits to know: maximum run time per call (minutes, not hours, by default), memory sizes, cold starts when a new copy starts up",
           "pricing: per request and per unit of compute time, with a monthly free allowance; nothing to pay when idle",
           "good fits and poor fits: resizing an uploaded image, a webhook, a nightly clean-up job; poor for long-running jobs or steady heavy traffic"],
          "a photo uploaded to a bucket fires an event, a function wakes, makes a thumbnail and writes it back; then a counter of requests and a bill that only grows when requests come in; then three provider name cards with their trigger icons.",
          "A function is like a motion-sensor light: it switches on when something happens and costs nothing while the room is empty."),
    ],
    "labs": [
        LAB("Lab: Launch a small Linux virtual machine on AWS, connect from the browser and delete it", 2, 25,
            ["In the AWS Management Console, pick a region near you and open EC2 > Launch instance.",
             "Name it cloudfund-vm, add the tag project=cloudfund, choose the Amazon Linux image and a free-plan-eligible small size, create no key pair (use EC2 Instance Connect), and allow SSH only from your IP address.",
             "Launch it, then Connect with EC2 Instance Connect and run: uname -a, df -h and curl -s http://169.254.169.254/ -o /dev/null -w '%{http_code}\\n' (the instance metadata service may answer 401 because IMDSv2 needs a token; that is expected).",
             "Stop the instance and see that its EBS volume is still listed, then terminate the instance and confirm the volume is deleted with it."],
            "You connected to the VM in the browser, ran the commands, then terminated it and its volume is gone.",
            "Terminate the instance (not just stop) and check EC2 > Volumes and Elastic IPs show nothing left with the tag project=cloudfund.",
            where=AWS),
        LAB("Lab: Deploy a container to Cloud Run and watch it scale to zero", 4, 20,
            ["In the Google Cloud console, select your project and open Cloud Shell.",
             "Enable the API: gcloud services enable run.googleapis.com.",
             "Deploy Google's public sample image: gcloud run deploy hello --image=us-docker.pkg.dev/cloudrun/container/hello --region=us-central1 --allow-unauthenticated.",
             "Open the service URL it prints, then in the console open Cloud Run > hello > Metrics and see the request count and the instance count fall back to zero after a few minutes with no traffic."],
            "The hello service URL shows the sample page and Cloud Run shows its revision and metrics.",
            "Delete the service: gcloud run services delete hello --region=us-central1. If your organization blocks public access, deploy without --allow-unauthenticated and open it with gcloud run services proxy instead.",
            where=GCP, env="cloudshell", ui="50%"),
    ],
    "quiz": {"focus": [
        "VMs versus containers versus serverless",
        "Matching the VM service names to providers",
        "What an image is",
        "Network disks versus local temporary disks",
        "Scaling groups behind a load balancer",
        "Managed Kubernetes services by provider",
        "What GKE Autopilot changes",
        "Serverless containers versus Kubernetes",
        "Function triggers",
        "A poor fit for functions",
    ]},
})

# ------------------------------------------------------------------------------------------------ 6
S.append({
    "title": "Storage in the cloud",
    "lessons": [
        N("cloud-fund.13", "Block, file and object storage: what each is for", 6,
          "Tell block, file and object storage apart and pick the right type for a disk, a shared folder or a pile of files served over the web.",
          ["block storage: a raw disk for one machine, formatted with a file system; fast and low-latency; for operating systems and databases (Amazon EBS, Azure managed disks, Persistent Disk and Hyperdisk)",
           "file storage: a shared network folder many machines mount at once over NFS or SMB (Amazon EFS and Amazon FSx, Azure Files, Filestore)",
           "object storage: files stored as objects with a key, data and metadata in a bucket or container, reached over HTTPS; almost unlimited, cheap and very durable; for backups, media, data lakes and static websites (Amazon S3, Azure Blob Storage, Cloud Storage)",
           "how they differ: who can attach, how you reach it, whether you can edit part of a file, how big it can grow, price per GB",
           "temporary local disks versus persistent storage: data on a local SSD can vanish when the VM stops",
           "a quick picker: a database server's disk, block; a team's shared drive for several servers, file; user uploads and backups, object"],
          "three icons side by side: a disk attached to one server, a folder shared by several servers, a bucket of objects reached by a web URL; then three example workloads dropping into the right one.",
          "Block storage is your laptop's own drive, file storage is the shared office drive, and object storage is a huge warehouse where every box has a label and an address."),
        N("cloud-fund.14", "Object storage compared: Amazon S3, Azure Blob Storage and Cloud Storage, with storage classes and lifecycle rules", 7,
          "Compare the object storage services of the three clouds, choose a storage class by how often data is read, and protect data with versioning, lifecycle rules and private access.",
          ["names: Amazon S3 buckets and objects; Azure Blob Storage inside a storage account, with containers and blobs; Cloud Storage buckets and objects on Google Cloud",
           "durability and redundancy: copies across devices and zones (Amazon S3 Standard across at least three Availability Zones; Azure LRS, ZRS, GRS and GZRS; Cloud Storage regional, dual-region and multi-region locations)",
           "storage classes by access: frequent, infrequent and archive; S3 Standard, Standard-IA, Glacier classes and S3 Intelligent-Tiering; Azure hot, cool, cold and archive tiers; Cloud Storage Standard, Nearline, Coldline and Archive, with Autoclass; colder is cheaper to keep but costs more to read and can have minimum storage times",
           "lifecycle rules move or delete objects by age automatically; versioning and soft delete protect against overwrites and mistakes",
           "access: private by default on all three; block public access settings; share with time-limited signed URLs (S3 presigned URLs, Azure SAS tokens, Cloud Storage signed URLs) rather than making data public",
           "static websites: S3 static website hosting, Azure Blob Storage static website, Cloud Storage with a load balancer; often with a CDN in front"],
          "a compare table with three headings (Amazon S3, Azure Blob Storage, Cloud Storage) filling row by row; then a temperature bar from hot to archive with price-to-keep falling and price-to-read rising; then a lifecycle arrow moving an object down the tiers over 30, 90 and 365 days.",
          "Storage classes are like a home: the kitchen shelf for daily things, the loft for seasonal ones, and a storage unit across town for the boxes you rarely open."),
    ],
    "labs": [
        LAB("Lab: Host a static web page in Azure Blob Storage", 2, 20,
            ["In the Azure portal, in your resource group rg-cloudfund, create a storage account with a unique name, Standard performance and locally-redundant storage (LRS).",
             "Open the storage account > Data management > Static website, enable it, and enter index.html as the index document.",
             "Create a small index.html on your computer with a heading and a sentence, and upload it to the $web container.",
             "Open the primary endpoint URL shown on the Static website page and see your page; then look at the blob's access tier."],
            "Your page loads from the static website endpoint, and you can name the blob's access tier.",
            "Delete the storage account (or the whole resource group rg-cloudfund if you are finished with Azure labs).",
            where=AZURE),
    ],
    "quiz": {"focus": [
        "Picking block, file or object storage for a scenario",
        "What happens to data on a local temporary disk",
        "Which services are file storage",
        "Matching object storage names to providers",
        "How object storage keeps data durable",
        "Choosing a storage class by access frequency",
        "The cost trade-off of colder classes",
        "What lifecycle rules do",
        "Versioning and soft delete",
        "Sharing a private object safely with a signed URL",
    ]},
})

# ------------------------------------------------------------------------------------------------ 7
S.append({
    "title": "Networking in the cloud",
    "lessons": [
        N("cloud-fund.15", "Virtual networks: VPCs and VNets, subnets, CIDR ranges and routes", 7,
          "Describe a virtual network on each cloud, read a CIDR range, split it into subnets and explain how routes decide where traffic goes.",
          ["a virtual network: your private, isolated network inside the cloud; Amazon VPC, Azure Virtual Network (VNet), VPC network on Google Cloud",
           "private IP ranges and CIDR notation: 10.0.0.0/16 holds about 65,000 addresses, a /24 holds 256; providers reserve a few in each subnet",
           "subnets: slices of the range; AWS subnets live in one Availability Zone; Azure subnets span the zones of a region; Google Cloud VPC networks are global and their subnets are regional",
           "public versus private subnets: a public one has a route to the internet (an internet gateway on AWS; default system routes on Azure and Google Cloud); private resources reach out through NAT (NAT gateway, Azure NAT Gateway, Cloud NAT)",
           "route tables: rules that say where traffic for each destination goes",
           "plan ranges that don't overlap, so networks can be connected later (peering, VPN)"],
          "a big box labelled 10.0.0.0/16 divided into four /24 subnets, two public and two private, with a route table beside it and arrows to an internet gateway and a NAT; then three provider headings showing which subnets are zonal, regional or global.",
          "A virtual network is a private estate: the CIDR range is the land, subnets are the streets, route tables are the road signs, and the gateway is the estate's main gate."),
        N("cloud-fund.16", "Cloud firewalls: security groups, network security groups and VPC firewall rules", 6,
          "Explain how cloud firewalls filter traffic on each cloud and write simple least-privilege rules.",
          ["why: decide which traffic may reach a resource and from where; default to deny what you don't need",
           "AWS: security groups attached to instances and interfaces (stateful, allow rules only) and network ACLs on subnets (stateless, allow and deny)",
           "Azure: network security groups (NSGs) on subnets or network interfaces, with priority-ordered allow and deny rules (stateful); Azure Firewall for central control",
           "Google Cloud: VPC firewall rules and Cloud Next Generation Firewall policies, applied by network tags, secure tags or service accounts (stateful)",
           "stateful means the reply to an allowed request is allowed back automatically",
           "good habits: never open SSH (22) or RDP (3389) to the whole internet; use browser-based access or a bastion; open only the ports a service needs; review rules regularly; add a web application firewall for websites (AWS WAF, Azure Web Application Firewall, Google Cloud Armor)"],
          "a server inside a dashed firewall boundary with arrows trying to reach it; allowed arrows (HTTPS 443 from anywhere, SSH from one office IP) turn green, others bounce off red; then a compare table with three headings (AWS, Microsoft Azure, Google Cloud).",
          "A security group is a guest list at the door: if your name and the door you're using aren't on it, you don't get in."),
        N("cloud-fund.17", "Load balancers, DNS and content delivery networks on three clouds", 7,
          "Explain how users reach a cloud application through DNS, a load balancer and a CDN, and name each service on the three clouds.",
          ["DNS turns a name into an address: Amazon Route 53, Azure DNS, Cloud DNS; routing options such as latency-based or failover routing",
           "load balancers spread traffic across healthy servers and remove unhealthy ones with health checks; layer 7 (HTTP, by path or host name) versus layer 4 (TCP and UDP)",
           "the services: Elastic Load Balancing on AWS (Application Load Balancer, Network Load Balancer); Azure Load Balancer (layer 4), Azure Application Gateway (layer 7), Azure Front Door (global); Cloud Load Balancing on Google Cloud (global and regional, application and network load balancers)",
           "content delivery networks cache content at edge locations near users: Amazon CloudFront, Azure Front Door, Cloud CDN; faster pages and less load on your servers",
           "TLS certificates: managed certificates on all three so HTTPS is easy (AWS Certificate Manager, App Service and Front Door managed certificates, Google-managed certificates)",
           "the full path of one request: browser, DNS, CDN edge, load balancer, servers, database"],
          "one request travelling left to right: a phone, a DNS lookup, a CDN edge near the user, a load balancer splitting arrows to three servers (one marked unhealthy and skipped), a database; then a compare table naming each piece for the three providers.",
          "A load balancer is the queue manager at a bank who sends each customer to the next free counter, and skips the one that's closed."),
        N("cloud-fund.18", "Connecting your network to the cloud: VPNs and dedicated links (Direct Connect, ExpressRoute, Cloud Interconnect)", 6,
          "Compare the ways to connect an office or data centre to a cloud network, and connect cloud networks to each other.",
          ["site-to-site VPN: an encrypted tunnel over the internet between your router and the cloud; quick and cheap, but internet performance (AWS Site-to-Site VPN, Azure VPN Gateway, Cloud VPN)",
           "point-to-site or client VPN for single users (AWS Client VPN, Azure VPN Gateway point-to-site)",
           "dedicated private links: AWS Direct Connect, Azure ExpressRoute, Cloud Interconnect (Dedicated and Partner); steady bandwidth and latency, not over the public internet, takes weeks to set up and costs more",
           "connecting cloud networks together: VPC peering, VNet peering, VPC Network Peering; hubs for many networks (AWS Transit Gateway, Azure Virtual WAN, Network Connectivity Center)",
           "private access to provider services without the internet: AWS PrivateLink and VPC endpoints, Azure Private Link and private endpoints, Private Service Connect and Private Google Access",
           "choosing: start with VPN, move to a dedicated link for heavy, steady or regulated traffic; often use both, with VPN as backup"],
          "an office building on the left and a cloud network on the right; first a dashed tunnel across a cloud of internet labelled VPN, then a solid private line labelled dedicated link; then three provider headings with the names for each.",
          "A VPN is an armoured van on the public motorway; a dedicated link is your own private road."),
    ],
    "labs": [
        LAB("Lab: Build a virtual network with two subnets and a network security group in Azure", 2, 25,
            ["In the Azure portal, in rg-cloudfund, create a virtual network vnet-cloudfund with the address space 10.10.0.0/16.",
             "Add two subnets: snet-web 10.10.1.0/24 and snet-data 10.10.2.0/24, and note how many usable addresses Azure shows for each.",
             "Create a network security group nsg-web with an inbound rule allowing TCP 443 from Any at priority 100, and see the default rules below it.",
             "Associate nsg-web with snet-web, then open the subnet and confirm the association; read the effective default rules that deny other inbound internet traffic."],
            "vnet-cloudfund has two /24 subnets and nsg-web, with its HTTPS rule, is associated with snet-web.",
            "Delete the resource group rg-cloudfund when you finish (virtual networks and NSGs cost nothing, but tidy up).",
            where=AZURE),
    ],
    "quiz": {"focus": [
        "Reading a CIDR range",
        "Subnet scope on AWS, Azure and Google Cloud",
        "Public versus private subnets and NAT",
        "What a route table does",
        "Stateful versus stateless filtering",
        "Security groups versus network security groups",
        "Why not open SSH to the internet",
        "Layer 4 versus layer 7 load balancing",
        "What a CDN does",
        "VPN versus a dedicated link",
    ]},
})

# ------------------------------------------------------------------------------------------------ 8
S.append({
    "title": "Databases, data and AI services",
    "lessons": [
        R("gcp-cdl.09"),
        N("cloud-fund.19", "Relational and NoSQL databases, and the managed database services of AWS, Azure and Google Cloud", 7,
          "Tell relational and NoSQL databases apart and choose a managed database service on any of the three clouds.",
          ["relational databases: tables, rows, SQL, joins and transactions; MySQL, PostgreSQL, SQL Server, Oracle",
           "NoSQL: key-value, document, wide-column and graph databases for flexible data and very large scale; in-memory caches for speed",
           "managed relational: Amazon RDS and Amazon Aurora; Azure SQL Database, Azure SQL Managed Instance and Azure Database for PostgreSQL and MySQL; Cloud SQL, AlloyDB for PostgreSQL and Spanner (globally distributed relational) on Google Cloud",
           "managed NoSQL and caches: Amazon DynamoDB, Azure Cosmos DB, Firestore and Bigtable; caches Amazon ElastiCache, Azure Managed Redis, Memorystore",
           "what 'managed' gives you: automated backups, patching, high availability across zones, read replicas and scaling; you still design the schema, manage access and pay for size",
           "self-managed on a VM versus managed: control and licences versus less work"],
          "a table of rows and columns beside a set of JSON documents and a key-value list; then a three-column compare (Amazon Web Services, Microsoft Azure, Google Cloud) filling with relational, NoSQL and cache services; then a 'managed' badge listing backups, patching and failover.",
          ""),
        N("cloud-fund.20", "Analytics and AI on three clouds: data warehouses, Amazon Bedrock, Microsoft Foundry and Gemini Enterprise Agent Platform", 7,
          "Name the main analytics and AI platforms of each cloud and explain what each is for, at a beginner's level.",
          ["data warehouses for analysis with SQL: Amazon Redshift, Microsoft Fabric (its data warehouse and lakehouse), BigQuery on Google Cloud",
           "streaming and pipelines in one line each: Amazon Kinesis and AWS Glue; Azure Event Hubs and Fabric pipelines; Pub/Sub and Dataflow",
           "ready-made AI APIs for speech, vision, translation and documents: Amazon Rekognition, Amazon Textract and Amazon Transcribe; Azure AI services (Speech, Vision, Translator, Document Intelligence); Google Cloud's Speech-to-Text, Vision AI and Document AI",
           "generative AI platforms: Amazon Bedrock (many foundation models, agents and guardrails); Microsoft Foundry (formerly Azure AI Foundry: models including OpenAI's, agents and evaluation); Gemini Enterprise Agent Platform on Google Cloud (formerly Vertex AI: Gemini and other models, agents and evaluation)",
           "machine learning platforms for building your own models: Amazon SageMaker AI, Azure Machine Learning, and the same Google platform",
           "the shared pattern: store data, analyse it, then add AI; keep responsible AI and data protection in mind"],
          "a pipeline from raw data to a warehouse to a dashboard, then a generative AI platform answering a question from that data; then a compare table with three provider headings for warehouse, AI APIs and generative AI platform.",
          ""),
    ],
    "quiz": {"focus": [
        "Database versus data warehouse versus data lake",
        "Relational versus NoSQL",
        "Choosing a database type for a scenario",
        "Matching managed relational services to providers",
        "Matching NoSQL services to providers",
        "What a managed database still leaves to you",
        "Matching data warehouses to providers",
        "What a pre-built AI API is for",
        "Matching generative AI platforms to providers",
        "Current names of renamed AI platforms",
    ]},
})

# ------------------------------------------------------------------------------------------------ 9
S.append({
    "title": "Identity and security in the cloud",
    "lessons": [
        R("core-security.01"),
        R("core-security.02"),
        R("core-security.03"),
        N("cloud-fund.21", "Identity and access on three clouds: AWS IAM, Microsoft Entra ID with Azure RBAC, and Google Cloud IAM", 7,
          "Compare how AWS, Azure and Google Cloud decide who can do what, and grant access the safe way on each.",
          ["the same question everywhere: who (a principal) can do what (actions or roles) on which resource",
           "AWS: AWS IAM users, groups, roles and JSON policies; AWS IAM Identity Center for people's sign-in; the root user to protect and not use day to day",
           "Azure: Microsoft Entra ID holds users, groups and applications (formerly Azure Active Directory); Azure role-based access control (RBAC) assigns roles such as Reader, Contributor and Owner at a scope (management group, subscription, resource group, resource)",
           "Google Cloud: principals (Google accounts, groups, service accounts, federated identities) get roles in IAM policies on the organization, folders, projects or resources; basic roles are too broad, use predefined roles",
           "identities for software: IAM roles for AWS services, managed identities on Azure, service accounts on Google Cloud; avoid long-lived access keys",
           "safe habits on every cloud: MFA for everyone, groups not individuals, least privilege, separate admin accounts, review and remove unused access"],
          "a sentence 'who can do what on which resource' split into three coloured boxes; then three provider columns showing their principal, permission and scope words; then a long-lived key crossed out and replaced by a role attached to a workload.",
          "Access in the cloud is like a hotel key card: it opens only the doors you were given, and it stops working when you check out."),
        R("core-security.05"),
        R("core-security.08"),
        N("cloud-fund.22", "Compliance, data residency and sovereignty in the cloud", 6,
          "Explain what compliance, data residency and digital sovereignty mean in the cloud, and how providers help you meet them.",
          ["compliance: following laws, standards and contracts; common ones: ISO/IEC 27001, SOC 2, PCI DSS for card data, HIPAA for US health data, GDPR in the EU, and India's Digital Personal Data Protection Act 2023",
           "provider certifications cover their part of the shared responsibility; you still have to build and run your part in a compliant way",
           "where to find the reports: AWS Artifact, the Microsoft Service Trust Portal, the Google Cloud Compliance Reports Manager",
           "data residency: keeping data in a chosen country or region by choosing regions and limiting where services may run (policies that allow only certain locations)",
           "digital sovereignty: control over data, operations and software; sovereign cloud offers such as the AWS European Sovereign Cloud, Microsoft's sovereign cloud options and Google Cloud's sovereign cloud offerings; plus customer-managed encryption keys",
           "a practical checklist: know your data, pick regions, set location policies, encrypt with keys you control where needed, keep audit logs"],
          "a world map with data pinned to one country by a fence; then provider certificate badges on a shelf with the customer's own checklist next to it; then three trust-portal cards, one per provider.",
          ""),
    ],
    "labs": [
        LAB("Lab: Give read-only access the least-privilege way in AWS IAM", 4, 20,
            ["In the AWS Management Console, check that MFA is on for your root user (IAM > Dashboard) and that you are not using the root user for daily work.",
             "Create a user group named auditors and attach the AWS managed policy ReadOnlyAccess.",
             "Create an IAM user named practice-auditor with console access, add it to auditors, and require a password reset at first sign-in.",
             "Sign in as practice-auditor in a private browser window, open S3 and EC2, then try to create a bucket and see the access-denied message."],
            "practice-auditor can view resources but gets access denied when trying to create one.",
            "Delete the IAM user practice-auditor and the group auditors. (For real teams, prefer IAM Identity Center for people's sign-in.)",
            where=AWS),
    ],
    "quiz": {"focus": [
        "Confidentiality, integrity and availability in a scenario",
        "Authentication versus authorisation",
        "Least privilege",
        "Matching IAM terms to providers",
        "Azure RBAC scopes",
        "Why Google Cloud basic roles are discouraged",
        "Identities for software instead of access keys",
        "Encryption at rest versus in transit",
        "Defense in depth",
        "Data residency versus sovereignty",
    ]},
})

# ------------------------------------------------------------------------------------------------ 10
S.append({
    "title": "Cloud pricing and cost control",
    "lessons": [
        R("gcp-cdl.38"),
        N("cloud-fund.23", "Cloud pricing models compared: pay-as-you-go, commitments, spot capacity and data transfer", 7,
          "Explain how cloud prices are built and compare the discount models of AWS, Azure and Google Cloud.",
          ["what you pay for: compute time, storage per GB-month, requests and operations, and data transfer; prices differ by region",
           "pay-as-you-go (on-demand): no commitment, billed per second or hour; the most flexible and the most expensive per hour",
           "commitments for steady use, one or three years: AWS Savings Plans and Reserved Instances, Azure savings plan for compute and Azure Reservations, Google Cloud committed use discounts; Google also gives sustained use discounts automatically on some VMs",
           "spare capacity at a deep discount that can be taken back at short notice: Amazon EC2 Spot Instances, Azure Spot Virtual Machines, Spot VMs on Google Cloud; for batch and fault-tolerant work only",
           "data transfer: data coming in is usually free; data going out to the internet (egress) and between regions is charged",
           "licences: bring your own licence (for example Azure Hybrid Benefit) or pay as part of the hourly price"],
          "a bill broken into slices (compute, storage, requests, data out); then a price ladder with pay-as-you-go at the top, commitments in the middle and spot at the bottom; then arrows into a cloud marked free and out of it marked charged.",
          "Pay-as-you-go is a hotel night, a commitment is a year's lease, and spot is a standby airline seat: cheap, but you can be bumped."),
        N("cloud-fund.24", "Keeping cloud costs under control: calculators, budgets, tags and labels, and FinOps habits", 6,
          "Estimate costs before you build and keep spending under control with budgets, tags, cost reports and simple FinOps habits.",
          ["estimate first: AWS Pricing Calculator, the Azure pricing calculator, the Google Cloud Pricing Calculator",
           "see where money goes: AWS Cost Explorer, Microsoft Cost Management cost analysis, Google Cloud Billing reports; detailed billing exports for analysis",
           "budgets and alerts, with anomaly detection (AWS Cost Anomaly Detection, Cost Management anomaly alerts, Google Cloud Billing anomaly detection)",
           "tags and labels (AWS tags, Azure tags, Google Cloud labels) for owner, environment and project, so each team sees its own costs",
           "recommendations: AWS Trusted Advisor and AWS Compute Optimizer, Azure Advisor, Google Cloud Recommender; rightsizing and deleting idle resources",
           "FinOps: engineering, finance and business working together on cloud spending; inform, optimise, operate; habits: switch off dev at night, delete what you don't need, review the bill monthly"],
          "a calculator estimate, then a monthly cost chart with a budget line and an alert firing; then resources wearing coloured tag labels grouped into one cost bar per team; then a three-step FinOps loop.",
          ""),
    ],
    "labs": [
        LAB("Lab: Price the same small web app in the AWS, Azure and Google Cloud calculators", 3, 25,
            ["Define a small app: two small Linux VMs running all month, 100 GB of object storage and 50 GB of data out to the internet per month, in a region near you.",
             "Build the estimate in the AWS Pricing Calculator (EC2, Amazon S3, data transfer) and note the monthly total.",
             "Build the same in the Azure pricing calculator (Virtual Machines, Storage Accounts, Bandwidth) and in the Google Cloud Pricing Calculator (Compute Engine, Cloud Storage, network egress).",
             "Change one VM to a one-year commitment in each calculator and note the saving; write a three-line summary of the differences."],
            "You have three monthly estimates for the same app and a note of how much a one-year commitment saves on each.",
            "Nothing to delete: calculators create no resources. Save or share the estimate links if you want to keep them.",
            where=WEB, env="browser-sim", ui="95%"),
    ],
    "quiz": {"focus": [
        "CapEx versus OpEx",
        "What makes up a cloud bill",
        "When pay-as-you-go fits best",
        "Commitment discounts by provider",
        "What spot capacity is good and bad for",
        "Ingress versus egress charges",
        "Why prices differ by region",
        "What a pricing calculator is for",
        "Tags and labels for cost allocation",
        "The idea behind FinOps",
    ]},
})

# ------------------------------------------------------------------------------------------------ 11
S.append({
    "title": "Operating in the cloud: monitoring, automation and good architecture",
    "lessons": [
        R("core-obs.01"),
        N("cloud-fund.25", "Monitoring and logging on three clouds: Amazon CloudWatch, Azure Monitor and Google Cloud Observability", 6,
          "Name the monitoring, logging and audit services of each cloud and know what to watch for a simple application.",
          ["metrics, logs and traces in the cloud: collected automatically for most managed services, with agents for VMs",
           "the services: Amazon CloudWatch (metrics, logs, alarms, dashboards) and AWS X-Ray; Azure Monitor with Log Analytics and Application Insights; Google Cloud Observability (Cloud Monitoring, Cloud Logging, Cloud Trace)",
           "audit logs of who did what: AWS CloudTrail, the Azure activity log, Cloud Audit Logs",
           "provider health pages: AWS Health Dashboard, Azure Service Health, Google Cloud Service Health (including Personalized Service Health)",
           "alerts that matter: on symptoms users feel (errors, latency, availability), sent to a team channel; plus a budget alert",
           "a starter set for a web app: uptime check, error rate, response time, CPU and memory, disk space, log search for errors"],
          "an app with three streams flowing out (metrics as a line chart, logs as text lines, traces as a request timeline) into one dashboard; then an alert bell ringing when error rate crosses a line; then three provider headings with their service names.",
          ""),
        N("cloud-fund.26", "Infrastructure as code on three clouds: AWS CloudFormation, Bicep, Infrastructure Manager and Terraform", 7,
          "Explain infrastructure as code, why teams use it, and the native and multi-cloud tools on each provider.",
          ["infrastructure as code (IaC): describe networks, servers and databases in text files, keep them in Git, and let a tool create and change them",
           "why: repeatable environments, review through pull requests, history, fewer manual mistakes, easy tear-down",
           "declarative versus imperative: say what you want, not the steps; the tool works out the changes",
           "native tools: AWS CloudFormation (and the AWS CDK in programming languages); Azure Resource Manager templates and Bicep; Google Cloud Infrastructure Manager, which runs Terraform for you (Deployment Manager has reached end of support)",
           "multi-cloud tools: Terraform (HashiCorp, an IBM company) and its open-source fork OpenTofu; Pulumi",
           "the basic loop: write, plan or preview the change, review, apply; keep state safe; never put secrets in the files"],
          "a code file with a few lines describing a network and a VM, arrows to a plan showing '+2 to add', then the resources appearing in a cloud; then three provider name cards with their native tools and a Terraform card spanning all three.",
          "Infrastructure as code is a recipe: anyone can cook the same dish again, and you can see exactly what changed between versions."),
        N("cloud-fund.27", "Well-architected frameworks: the pillars AWS, Azure and Google Cloud agree on", 6,
          "Use the well-architected frameworks of the three providers to check a design against the same core qualities.",
          ["what a framework is: a set of best practices and questions for reviewing a design",
           "AWS Well-Architected Framework: six pillars: operational excellence, security, reliability, performance efficiency, cost optimization, sustainability; the AWS Well-Architected Tool for reviews",
           "Azure Well-Architected Framework: five pillars: reliability, security, cost optimization, operational excellence, performance efficiency; Azure Advisor and assessments",
           "Google Cloud Well-Architected Framework: operational excellence, security, reliability, cost optimization, performance optimization and sustainability, with perspectives such as AI and ML",
           "the shared ideas: design for failure, automate, secure every layer, measure and right-size, prefer managed services, keep improving",
           "a quick review of a simple web app against the pillars"],
          "three provider columns listing their pillars, with matching pillars joined by lines across columns; then a simple web-app diagram getting a tick or a warning per pillar.",
          ""),
    ],
    "quiz": {"focus": [
        "Monitoring versus observability",
        "Matching monitoring services to providers",
        "What audit logs record",
        "Provider health dashboards",
        "Alerting on symptoms",
        "Benefits of infrastructure as code",
        "Declarative versus imperative",
        "Matching native IaC tools to providers",
        "What Terraform adds",
        "The pillars the frameworks share",
    ]},
})

# ------------------------------------------------------------------------------------------------ 12
S.append({
    "title": "Migration, choosing a cloud and your next steps",
    "lessons": [
        R("gcp-cdl.23"),
        N("cloud-fund.28", "AWS, Azure or Google Cloud? Strengths, overlaps and how to choose", 7,
          "Compare the three big clouds fairly and choose one for a learner, a team or a business by clear criteria.",
          ["all three cover the core well: compute, storage, networking, databases, security, AI; most basic skills transfer between them",
           "AWS: the largest by market share, the widest range of services, a huge community and partner network",
           "Microsoft Azure: strong where companies already use Microsoft (Windows Server, SQL Server, Microsoft 365, Microsoft Entra ID), hybrid tools (Azure Arc), enterprise agreements, OpenAI models in Microsoft Foundry",
           "Google Cloud: strong in data and analytics (BigQuery), Kubernetes (it created Kubernetes; GKE), AI (Gemini models and TPUs), a global private network",
           "how to choose: existing skills and licences, the services you need, where your users and data are, prices for your workload, support and partners, the job market where you live",
           "multicloud on purpose versus by accident; a learner's advice: learn the concepts once, go deep on one cloud first, then map the others"],
          "three provider headings (AWS, Microsoft Azure, Google Cloud) with a strengths list under each; then a decision checklist ticking criteria; then a learner's path: concepts, one cloud deep, then the others mapped.",
          ""),
        N("cloud-fund.29", "Cloud careers and certifications: roles, the three providers' paths and your next steps", 6,
          "Name the main cloud job roles, see how the three providers' certification paths start, and plan your next steps.",
          ["roles: cloud engineer or administrator, solutions architect, DevOps and platform engineer, site reliability engineer, cloud security engineer, data and AI engineer, cloud support and sales roles",
           "the skills under all of them: Linux, networking, scripting (Python or bash), Git, containers, infrastructure as code, security basics",
           "first certifications: AWS Certified Cloud Practitioner, Microsoft Azure Fundamentals (AZ-900), Google Cloud Digital Leader; then associate level: AWS Solutions Architect – Associate, Azure Administrator (AZ-104), Google Cloud Associate Cloud Engineer",
           "certifications open doors; projects and hands-on practice get the job: build a small app with a network, a VM or container, storage, a database, monitoring and IaC, and write it up",
           "keep costs safe while learning: free tiers, budgets and clean-up",
           "a 90-day plan: concepts (done), one cloud deep with labs, one certification, two portfolio projects, then the next cloud"],
          "a map of roles as stations on a metro line with shared skills along the track; then three certification ladders, one per provider; then a 90-day calendar filling with milestones.",
          ""),
    ],
    "quiz": {"focus": [
        "The six Rs of migration",
        "Rehost versus refactor",
        "Skills that transfer between clouds",
        "Typical strengths of AWS",
        "Typical strengths of Azure",
        "Typical strengths of Google Cloud",
        "Criteria for choosing a cloud",
        "Multicloud on purpose versus by accident",
        "Entry-level certifications by provider",
        "Why projects matter alongside certifications",
    ]},
})


OUTLINE = {
    "slug": SLUG,
    "title": "Cloud Computing Fundamentals",
    "subtitle": "What cloud computing is and how it works, with AWS, Azure and Google Cloud side by side, and short labs in free accounts",
    "level": "beginner",
    "project": ("A small, safe practice setup in the learner's own free cloud accounts: MFA and a budget alert, a first CLI "
                "session, a Linux VM on AWS, a container on Cloud Run, a static web page in Azure Blob Storage, an Azure "
                "virtual network with a network security group, a least-privilege read-only user in AWS IAM, and a "
                "three-cloud price estimate, each cleaned up."),
    "prerequisites": [],
    "page": {
        "description": (
            "<p>Learn what cloud computing really is and how it works, without being tied to one provider. Short video "
            "lessons explain the five essential characteristics of the cloud, <strong>IaaS, PaaS, SaaS</strong> and "
            "serverless, public, private, hybrid and multicloud, the <strong>shared responsibility model</strong>, and "
            "regions, availability zones and disaster recovery. Then you learn the building blocks every cloud has: "
            "virtual machines, containers and functions, block, file and object storage, virtual networks, firewalls, load "
            "balancers and CDNs, relational and NoSQL databases, and analytics and AI services.</p>"
            "<p>Every topic shows <strong>Amazon Web Services (AWS)</strong>, <strong>Microsoft Azure</strong> and "
            "<strong>Google Cloud</strong> side by side, so you learn the idea once and the names on all three. You also "
            "cover identity and security, pricing models and cost control, monitoring, infrastructure as code and "
            "well-architected design, migration, how to choose a cloud, and which careers and certifications come next. "
            "Each section ends with a 10-question quiz with explained answers, and eight short guided labs run in free "
            "accounts, each with a cost note and clean-up steps.</p>"
        ),
        "highlights": [
            "Vendor-neutral: every topic explained once, with AWS, Azure and Google Cloud side by side",
            "Short video lessons for complete beginners, with plain-English reading notes",
            "A 10-question quiz with explained answers after every section",
            "Eight guided labs in free accounts, each with a cost note and clean-up steps",
            "Current service names as of December 2026",
            "A clear next step: how to choose a cloud, careers and first certifications",
        ],
        "who_this_is_for": [
            "Complete beginners who want to understand cloud computing",
            "Students and career changers starting a cloud, DevOps or data career",
            "Developers, IT and support staff moving to the cloud",
            "Managers, sales and business roles who work with cloud teams and want to speak their language",
            "Anyone choosing between AWS, Azure and Google Cloud before going deeper",
        ],
        "prerequisites": [
            "Basic computer and internet skills; no cloud or programming experience needed",
            "For the labs (optional): free accounts on AWS, Azure or Google Cloud; each needs a phone number and a card for identity checks",
        ],
        "learning_outcomes": [
            "Explain what cloud computing is, its characteristics and the benefits it brings",
            "Choose between IaaS, PaaS, SaaS and serverless, and between public, private, hybrid and multicloud",
            "Explain the shared responsibility model and who secures what",
            "Describe regions, availability zones, high availability and disaster recovery",
            "Compare compute, storage, networking and database services across AWS, Azure and Google Cloud",
            "Apply identity, access and security basics in the cloud",
            "Explain cloud pricing models and keep costs under control",
            "Describe monitoring, infrastructure as code and well-architected design, and plan your next step in cloud",
        ],
        "seo_title": "Cloud Computing Fundamentals Course: AWS, Azure and Google Cloud",
        "seo_description": "Learn cloud computing from zero: service and deployment models, shared responsibility, compute, storage, networking, security and pricing on AWS, Azure and Google Cloud, with quizzes and labs.",
        "tools": ["Amazon Web Services", "Microsoft Azure", "Google Cloud", "Amazon EC2", "Amazon S3", "Azure Blob Storage", "Cloud Run", "AWS IAM"],
    },
    "sections": S,
    "notes": [
        "Vendor-neutral beginner course (not an exam course). Research notes: generator/inputs/research/cloud-computing-fundamentals.md (read 24 Dec 2026).",
        "Every comparison lesson names AWS, Azure and Google Cloud fairly and in the same order; product names are the Dec 2026 ones (Microsoft Entra ID, Microsoft Foundry, Microsoft Fabric, Gemini Enterprise Agent Platform, Cloud Run functions, Google Cloud Observability, Infrastructure Manager; AWS App Runner closed to new customers). Mention a former name once where it helps.",
        "Free offers change: AWS Free plan (accounts since 15 July 2025: up to US$200 credits, up to 6 months), Azure free account (US$200 for 30 days, 12 months of some services, always-free services), Google Cloud free trial (US$300 for 90 days) plus Free Tier. Tell learners to check each provider's page.",
        "Labs are optional and run in free accounts with a cost note and clean-up: two any-cloud labs, one AWS VM, one Cloud Run, one Azure static website, one Azure VNet, one AWS IAM, one calculator lab.",
        "New shared lessons: cloud-fund.01 to cloud-fund.29 (generator/inputs/cloud-fund-shared.md), written course-neutral. Reused as written: gcp-cdl.01, .02, .05, .06, .08, .09, .23, .24, .38, .42; aws-core.05; core-security.01, .02, .03, .05, .08; core-containers.01; core-obs.01.",
    ],
    "source": "planned in a Claude session from current official docs; content written in Claude sessions (no API)",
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
