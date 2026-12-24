"""The planned outline of Google Cloud Associate Cloud Engineer Exam Prep (wm-lms CB40-03).

Planned in a Claude session from the official Associate Cloud Engineer exam guide (generator/inputs/exam-guides/<slug>.md,
read 24 Dec 2026) and the current Google Cloud documentation. The owner chose (22 Dec) to have the content written in
Claude Code sessions, not by the paid API. The course replaces the 125 old lessons of the existing Coming-soon course
of the same slug. Run once to write courses/<slug>.yaml and the lesson and lab meta files (re-running keeps keys by
title; written work is never retitled):

    python3 generator/inputs/outlines/google-cloud-associate-cloud-engineer.py            # the full course
    python3 generator/inputs/outlines/google-cloud-associate-cloud-engineer.py --draft    # own lessons only

New shared lessons are gcp-ace.01 to .23 (registered in generator/inputs/gcp-shared.md). The foundation is reused from
gcp-core.* (CB38 Google Cloud Foundation), with gcp-start/gcp-iam/gcp-security/gcp-ops/gcp-ai, k8s-core, core-exam
and a few CB2 and CB11 lessons. A reused key whose meta.json is not on main yet is left out with a note; run this again
once it lands, before the import.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tools.curriculum.core import validate_outline  # noqa: E402
from tools.curriculum.library import save_outline  # noqa: E402

SLUG = "google-cloud-associate-cloud-engineer"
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


S1, S2, S3, S4 = "S1", "S2", "S3", "S4"

S = []

# ------------------------------------------------------------------------------------------------ 1
S.append({
    "title": "Start here: the exam, your lab project and gcloud",
    "lessons": [
        L("The Associate Cloud Engineer exam: four sections, AI tooling and the current guide", 6,
          "Explain how the Associate Cloud Engineer exam is delivered and weighted, what the current guide added, and how this course maps to it.",
          ["who it is for: engineers who deploy, secure, monitor and maintain solutions on Google Cloud, now 'supported by AI tooling'; about 6 months of hands-on experience recommended, no prerequisites",
           "exam facts to check on the official page: 2 hours, 50 to 60 multiple-choice and multiple-select questions, US$125 plus tax, English, Japanese, Spanish and Portuguese, online or at a test centre, valid 3 years; Google publishes no pass mark",
           "the four sections and weights: setting up a cloud solution environment ~20%, planning and implementing ~30%, ensuring successful operation ~30%, configuring access and security ~20%",
           "what the current guide added: Gemini Cloud Assist, the Gemini CLI, Antigravity and Application Design Center; Agent Runtime and Agent Platform Workbench; Workforce Identity Federation; Cloud NGFW; Hyperdisk; AlloyDB, Kafka, NetApp Volumes and Managed Lustre; Database Center and Cloud Hub",
           "renewing: a 1-hour, 20-question renewal exam (US$75) from 180 days before expiry, or the standard exam",
           "how the course works: short lessons, a quiz after every section, labs in your own project with clean-up, two practice exams"],
          "the four sections as a bar chart of weights, then the course path with each section lighting up its exam section.", []),
        R("core-exam.02", "Reading an exam guide: domains, weights and objectives"),
        R("gcp-start.01", "Set up a Google Cloud lab project: billing, budget alerts, Cloud Shell and gcloud", [S1]),
        R("gcp-core.02", "Ways to work with Google Cloud: the console, Cloud Shell, gcloud, client libraries and APIs", [S1]),
        N("gcp-ace.01", "The gcloud CLI in depth: configurations, properties, output formats and filters", 7,
          "Work quickly and safely across projects with gcloud: named configurations, properties, --format, --filter and scripting.",
          ["gcloud init and gcloud auth login versus gcloud auth application-default login: user credentials for the CLI, Application Default Credentials for code",
           "named configurations: gcloud config configurations create, activate and list; one per project or environment; --configuration for a single command",
           "properties: core/project, compute/region, compute/zone; gcloud config set and unset; the CLOUDSDK_CORE_PROJECT style environment overrides",
           "components and release tracks: gcloud components install (kubectl, gke-gcloud-auth-plugin), alpha and beta commands; Cloud Shell has them ready",
           "--format: table(), value(), json, yaml and csv with projections, e.g. --format='value(name,zone)'",
           "--filter: server-side and client-side filtering, e.g. --filter='status=RUNNING AND zone:us-central1'; --sort-by and --limit",
           "scripting: --quiet for no prompts, exit codes, looping over value() output; gcloud help and gcloud alpha interactive for discovery",
           "safety habit: check gcloud config list before any change"],
          "a terminal switching between a 'dev' and a 'prod' configuration, then a VM list narrowed with --filter and shaped with --format.", [S1, S3],
          analogy="Named configurations are like separate browser profiles: each remembers its own account and settings, so you don't mix them up."),
    ],
    "labs": [
        LAB("Lab: Set up your lab project, a budget and two gcloud configurations", 5, 25,
            ["Create (or pick) a project for the course, link it to your billing account and set a small budget (for example US$10) with alerts at 50%, 90% and 100%.",
             "Open Cloud Shell and run gcloud config list; set compute/region and compute/zone (for example us-central1 and us-central1-a).",
             "Create a second named configuration called 'lab-alt' with gcloud config configurations create, set its project and region, then switch back to the default with gcloud config configurations activate.",
             "List the zones in your region with gcloud compute zones list --filter='region:us-central1' --format='value(name)'.",
             "Enable the Compute Engine API with gcloud services enable compute.googleapis.com and confirm it with gcloud services list --enabled --filter='name:compute'."],
            "gcloud config configurations list shows two configurations; the budget exists in Billing > Budgets and alerts; the Compute Engine API is listed as enabled.",
            "Keep the project and budget: later labs use them. Delete the extra configuration with gcloud config configurations delete lab-alt (activate another one first)."),
    ],
    "quiz": {"focus": [
        "The weights of the four exam sections",
        "What the current guide means by 'supported by AI tooling'",
        "Exam length and question types",
        "The renewal exam option",
        "gcloud auth login versus application-default login",
        "Named gcloud configurations and when to use them",
        "Setting a default region and zone",
        "Using --format to print only values",
        "Using --filter to narrow a list",
        "Budgets and alert thresholds in a lab project",
    ]},
})

# ------------------------------------------------------------------------------------------------ 2
S.append({
    "title": "Resource hierarchy, identities and organization policies",
    "lessons": [
        R("gcp-start.02", "The resource hierarchy: organization, folders, projects, labels and tags", [S1, S4]),
        R("gcp-core.06", "Identities in Google Cloud: Google accounts, Cloud Identity, groups, service accounts and Workforce Identity Federation", [S1]),
        N("gcp-ace.02", "Cloud Identity administration: users, groups, directory sync and standalone organizations", 7,
          "Set up an organization with Cloud Identity, manage users and groups by hand and automatically, and recognise a standalone organization and how it is managed.",
          ["Cloud Identity Free and Premium versus Google Workspace: identities without the productivity apps",
           "signing up with a domain you own, verifying it, and how the organization resource is created automatically; the first super administrator and the Organization Administrator role",
           "managing users and groups manually in the Admin console; groups as the unit you grant IAM roles to",
           "automated management: Google Cloud Directory Sync (GCDS) from Active Directory or LDAP, SCIM provisioning from an identity provider such as Microsoft Entra ID or Okta, and the Cloud Identity Groups API",
           "standalone organizations: an organization without Cloud Identity or a domain, created automatically for new free-trial sign-ups; Organization Owners managed on the Organization details page (outside IAM), invitations by email or to Workforce Identity Federation principals, and a Cloud Identity super administrator can claim one for the domain",
           "the setup checklist in the console (Google Cloud Setup): identities, admin groups, hierarchy, billing, networking, logging and security",
           "good habits: two or more super administrators with strong 2-step verification, and no day-to-day work as super administrator"],
          "a domain verified in Cloud Identity creating an organization node; users flowing in from Active Directory through GCDS into groups that receive IAM roles.", [S1],
          analogy="Cloud Identity is the company's staff directory; IAM is the list of which doors each team's badge opens."),
        N("gcp-ace.03", "Workforce Identity Federation: sign in to Google Cloud with your own identity provider", 6,
          "Configure a workforce identity pool and provider so staff sign in with an existing identity provider, without copying users into Cloud Identity.",
          ["the problem it solves: staff already have identities in Microsoft Entra ID, Okta or another OIDC or SAML 2.0 provider",
           "workforce identity pools live at the organization level; providers inside a pool point to the IdP",
           "attribute mapping (google.subject, google.groups, custom attributes) and attribute conditions that limit who can sign in",
           "granting roles to federated principals: principal://iam.googleapis.com/locations/global/workforcePools/POOL/subject/ID and principalSet:// for groups",
           "how users sign in: the console (federated) at console.cloud.google and gcloud with a login configuration file",
           "workforce (people) versus workload identity federation (code running outside Google Cloud, such as CI pipelines): different pools, different principals",
           "limits: some products don't support federated users yet; check the supported products list"],
          "a user signing in at an external IdP, the token passing through a workforce pool and provider with attribute mapping, and an IAM binding on a principalSet granting a role.", [S1, S4]),
        R("gcp-core.10", "Guardrails: organization policies, IAM conditions, deny policies and Privileged Access Manager", [S1, S4]),
    ],
    "labs": [],
    "quiz": {"focus": [
        "Where IAM policies and organization policies are inherited",
        "Folders versus projects versus a standalone organization",
        "Cloud Identity versus Google Workspace",
        "How an organization resource is created",
        "Automating users and groups with Google Cloud Directory Sync",
        "Granting roles to groups rather than individuals",
        "Workforce identity pools and providers",
        "Workforce versus workload identity federation",
        "Organization policy constraints and inheritance",
        "Protecting super administrator accounts",
    ]},
})

# ------------------------------------------------------------------------------------------------ 3
S.append({
    "title": "APIs, quotas, inventory and billing",
    "lessons": [
        R("gcp-core.01", "Google Cloud's global infrastructure: regions, zones and choosing a location", [S1]),
        N("gcp-ace.04", "Service APIs and quotas: enabling services, reading quotas and requesting increases", 6,
          "Enable the APIs a project needs, check product availability by location, and read and raise quotas before a launch hits them.",
          ["every product is an API that must be enabled per project: gcloud services enable, list --enabled and disable; what enabling does and does not cost",
           "checking product and machine availability by location: gcloud compute regions list, machine-types list --filter=zone, accelerator-types list, and the product's locations page",
           "quotas versus system limits: quotas can be raised, limits can't",
           "rate quotas (requests per minute) versus allocation quotas (CPUs, IP addresses, GPUs) and where each is enforced: project, region or zone",
           "reading quotas: IAM & Admin > Quotas & system limits, and gcloud with the Cloud Quotas API (gcloud beta quotas info list)",
           "requesting an increase: from the console or a quota preference with the Cloud Quotas API; approval can take time, so ask early; quota adjuster for automatic increases",
           "quota errors in practice: 'Quota CPUS exceeded' and 429 RESOURCE_EXHAUSTED, and alerting on quota usage with Cloud Monitoring"],
          "a project with APIs switching on, then a quotas table with a usage bar near its limit and an increase request being filed.", [S1]),
        N("gcp-ace.05", "Cloud Asset Inventory and Gemini Cloud Assist: finding and analysing your resources", 6,
          "Search, export and watch every resource and IAM policy across projects with Cloud Asset Inventory, and ask Gemini Cloud Assist about them.",
          ["what Cloud Asset Inventory holds: resource metadata and IAM policies (and org policies) with five weeks of history, across a project, folder or organization",
           "searching: gcloud asset search-all-resources and search-all-iam-policies with a scope and a query, e.g. every public bucket or every VM without labels",
           "exporting a snapshot to Cloud Storage or BigQuery for analysis, and asset feeds to Pub/Sub for real-time change notifications",
           "analysing who can access what: gcloud asset analyze-iam-policy (Policy Analyzer)",
           "Gemini Cloud Assist in the console: asking in plain language about resources ('which VMs in this project are idle?'), the resource map, and checking its answers before acting",
           "permissions: roles/cloudasset.viewer; enabling cloudasset.googleapis.com"],
          "a search across projects returning VMs and buckets, an export flowing to BigQuery, and the Gemini Cloud Assist panel answering a question about the same resources.", [S1, S3]),
        R("gcp-core.03", "Cloud Billing: billing accounts, linking projects and billing roles", [S1]),
        R("gcp-core.04", "Understanding your bill: reports, billing export to BigQuery and labels for cost", [S1]),
        R("gcp-core.05", "How Google Cloud pricing works: free tier, discounts, the pricing calculator, quotas and limits", [S1, S3]),
    ],
    "labs": [
        LAB("Lab: Check quotas, search your assets and export billing data", 6, 30,
            ["List the Compute Engine quotas for your region with gcloud compute regions describe us-central1 --format='table(quotas.metric,quotas.limit,quotas.usage)' and find the CPUS and IN_USE_ADDRESSES quotas.",
             "Open IAM & Admin > Quotas & system limits, filter on Compute Engine API and CPUs, and open the increase request form (cancel without sending).",
             "Enable the Cloud Asset API and run gcloud asset search-all-resources --scope=projects/PROJECT_ID --format='table(assetType,name)'.",
             "Run gcloud asset search-all-iam-policies --scope=projects/PROJECT_ID --query='policy:roles/owner' to see who holds Owner.",
             "Create a BigQuery dataset called billing_export and turn on the standard usage cost export to it in Billing > Billing export (data starts arriving within a day).",
             "Ask Gemini Cloud Assist in the console which APIs are enabled in the project, and compare its answer with gcloud services list --enabled."],
            "You can name your CPU quota in the region, the asset search lists your resources, the Owner search shows your account, and Billing export shows the dataset as the destination.",
            "Keep the billing export (it costs nothing to keep and later lessons use it). Nothing else was created."),
    ],
    "quiz": {"focus": [
        "Choosing regions and zones for availability and latency",
        "Enabling an API before using a product",
        "Quotas versus system limits",
        "Requesting a quota increase",
        "What Cloud Asset Inventory searches and exports",
        "Real-time change notifications with asset feeds",
        "Linking a project to a billing account",
        "Billing account roles",
        "Exporting billing data to BigQuery",
        "Budgets and alerts versus spending caps",
    ]},
})

# ------------------------------------------------------------------------------------------------ 4
S.append({
    "title": "Compute Engine: VMs, disks, images and access",
    "lessons": [
        R("gcp-core.26", "Choosing where code runs: Compute Engine, GKE, Cloud Run, Cloud Run functions and App Engine", [S2]),
        R("gcp-core.11", "Compute Engine: machine families, machine types and images", [S2]),
        R("gcp-core.12", "Storage for VMs: Persistent Disk, Hyperdisk and Local SSD, with snapshots and schedules", [S2, S3]),
        R("gcp-core.13", "Connecting to VMs: SSH, OS Login, IAP TCP forwarding, metadata and startup scripts", [S2, S3]),
        N("gcp-ace.06", "Images for Compute Engine: custom images, image families and machine images", 6,
          "Create, share, deprecate and delete custom images and machine images, and choose between images, snapshots and machine images.",
          ["public images (Debian, Ubuntu, Rocky Linux, Windows Server, Container-Optimized OS) and image families that always point to the latest image",
           "creating a custom image from a disk, snapshot or another image (gcloud compute images create --source-disk), ideally from a stopped VM",
           "your own image families: publish new versions into a family; roll back by deprecating the newest image",
           "image deprecation states: DEPRECATED, OBSOLETE and DELETED",
           "sharing images across projects with roles/compute.imageUser; storage locations (multi-regional or regional)",
           "machine images: the whole VM (all disks, machine type, metadata, network settings) for cloning and backup, versus a snapshot of one disk",
           "viewing and cleaning up: gcloud compute images list --no-standard-images, snapshots list, and deleting what is no longer used to save storage cost"],
          "a running VM producing three outputs side by side: a snapshot of one disk, a custom image in a family, and a machine image of the whole VM.", [S3],
          analogy="A snapshot is a photo of one drawer, an image is a template to build new desks, and a machine image is the whole office packed for a move."),
    ],
    "labs": [
        LAB("Lab: Launch a VM with OS Login, connect through IAP and snapshot its disk", 5, 35,
            ["Create a firewall rule that allows TCP 22 only from 35.235.240.0/20 (the IAP range) to instances with the tag 'iap-ssh' on the default network.",
             "Create an e2-small Debian VM 'ace-vm1' with no external IP (--no-address), the tag iap-ssh, the metadata enable-oslogin=TRUE and a 10 GB balanced persistent disk.",
             "Connect with gcloud compute ssh ace-vm1 --tunnel-through-iap and confirm your OS Login user name with whoami.",
             "Create a snapshot schedule (daily, keep 3 days) and attach it to the VM's boot disk; then take a manual snapshot with gcloud compute snapshots create.",
             "Stop the VM, create a custom image in the family 'ace-web' from its boot disk, and start the VM again.",
             "List what you made with gcloud compute instances list, gcloud compute snapshots list and gcloud compute images list --no-standard-images."],
            "SSH through IAP works with no external IP, the snapshot schedule is attached, and one snapshot and one image in family ace-web are listed.",
            "Keep ace-vm1 stopped for section 5 or delete it with gcloud compute instances delete ace-vm1. Delete the snapshot, the image and the snapshot schedule (detach it first) when you finish section 5."),
    ],
    "quiz": {"focus": [
        "Choosing between Compute Engine, GKE and Cloud Run",
        "Machine families and custom machine types",
        "Zonal versus regional Persistent Disk",
        "When to choose Hyperdisk",
        "Snapshot schedules",
        "Turning on OS Login",
        "SSH without an external IP through IAP",
        "Custom images and image families",
        "Machine images versus snapshots",
        "Sharing an image with another project",
    ]},
})

# ------------------------------------------------------------------------------------------------ 5
S.append({
    "title": "Scaling VMs, Spot VMs, VM Manager, GPUs and TPUs",
    "lessons": [
        R("gcp-core.14", "Instance templates and managed instance groups: autoscaling, autohealing and rolling updates", [S2]),
        R("gcp-core.15", "Spot VMs, availability policies, GPUs and TPUs, and VM Manager", [S2]),
        N("gcp-ace.07", "VM Manager in practice: OS patch management, OS inventory and OS policies", 6,
          "Turn on VM Manager for a project and use it to patch, inventory and configure fleets of VMs.",
          ["what VM Manager is: OS Config agent on the VM plus the OS Config API; enabled per project with the osconfig API and metadata enable-osconfig=TRUE",
           "OS inventory: installed packages and available updates per VM, viewed in the console or with gcloud compute os-config inventories",
           "patch management: patch jobs now or on a schedule (patch deployments), targeting by zone, label or name, with reboot settings, rollout options and pre/post scripts",
           "patch compliance reporting in the console",
           "OS policies and OS policy assignments: declare packages, repositories, files and scripts a VM must have; rolled out by zone with a rollout plan",
           "requirements: the agent (on most current Google images), a service account, and access to Google APIs (Private Google Access or Cloud NAT for VMs without external IPs)"],
          "a fleet of VMs reporting inventory to VM Manager, a scheduled patch deployment rolling across zones, and an OS policy assignment enforcing a package.", [S2, S3]),
        R("gcp-ai.10", "AI-optimised infrastructure: AI Hypercomputer, TPUs and GPUs", [S2]),
        N("gcp-ace.08", "Attaching GPUs and TPUs: VMs, GKE node pools and quotas", 6,
          "Attach GPUs to Compute Engine VMs and GKE node pools, request TPUs, and plan the quota, zone and maintenance settings they need.",
          ["GPU choices: accelerator-optimized machine types (A3, A4, G2, G4) with GPUs built in, or N1 VMs with attachable GPUs (e.g. NVIDIA T4)",
           "creating a GPU VM: gcloud compute instances create --machine-type=g2-standard-4 (or --accelerator=type=nvidia-tesla-t4,count=1 on N1), --maintenance-policy=TERMINATE, and installing drivers",
           "GPU and TPU availability is per zone: gcloud compute accelerator-types list --filter=zone; and GPU quotas are per region, often 0 until requested",
           "GKE: GPU node pools (gcloud container node-pools create --accelerator), automatic driver installation, and Autopilot GPU Pods with nodeSelector cloud.google.com/gke-accelerator",
           "TPUs: Cloud TPU VMs (gcloud compute tpus tpu-vm create) and TPU node pools on GKE; queued resources to wait for capacity",
           "saving money: Spot GPUs, Dynamic Workload Scheduler (flex-start) and committed use, and deleting idle accelerators quickly"],
          "a GPU VM and a GKE GPU node pool side by side, with a zone map showing where each accelerator type is available and a quota gauge.", [S2, S3]),
        R(f"{DEVOPS}.39", "Compute savings: committed-use and sustained-use discounts, Spot VMs and network tiers", [S2, S3]),
    ],
    "labs": [
        LAB("Lab: Build an autoscaled managed instance group from an instance template", 2, 35,
            ["Create an instance template 'ace-web-tpl' (e2-small, Debian, tag http-server) with a startup script that installs nginx and writes the host name into the default page.",
             "Create a firewall rule allowing TCP 80 to the http-server tag, and a health check on port 80.",
             "Create a regional managed instance group 'ace-web-mig' in your region from the template with 2 instances, autohealing on the health check, and an autoscaler (min 2, max 4, target CPU 60%).",
             "List the instances with gcloud compute instance-groups managed list-instances ace-web-mig --region=REGION and curl one VM's page from Cloud Shell through its external IP.",
             "Delete one VM by hand and watch the group recreate it.",
             "Create a second template that uses Spot VMs (--provisioning-model=SPOT) and start a rolling update to it with gcloud compute instance-groups managed rolling-action start-update."],
            "The group keeps 2 healthy instances, recreates a deleted VM, and after the rolling update its instances use the Spot template.",
            "Delete the group, both templates, the health check and the firewall rules (gcloud compute instance-groups managed delete, instance-templates delete, health-checks delete, firewall-rules delete). Delete the section 4 VM, snapshot, image and schedule if you kept them."),
    ],
    "quiz": {"focus": [
        "Instance templates and managed instance groups",
        "Autoscaling signals for a MIG",
        "Autohealing with a health check",
        "Rolling updates to a new template",
        "Spot VMs and preemption",
        "Availability policies: on host maintenance and automatic restart",
        "What VM Manager patch deployments do",
        "OS policies in VM Manager",
        "When to choose GPUs or TPUs",
        "GPU quotas and zone availability",
    ]},
})

# ------------------------------------------------------------------------------------------------ 6
S.append({
    "title": "Google Kubernetes Engine: clusters and apps",
    "lessons": [
        R("gcp-core.30", "Google Kubernetes Engine: Autopilot and Standard, regional and private clusters, node pools", [S2]),
        R("k8s-core.07", "Pods: the smallest unit you deploy", [S3]),
        R("k8s-core.12", "ReplicaSets and Deployments: keeping the right number of Pods running", [S2, S3]),
        R("k8s-core.18", "Services: ClusterIP, NodePort, LoadBalancer and headless", [S3]),
        N("gcp-ace.09", "kubectl for GKE: installing it, getting credentials and viewing cluster inventory", 6,
          "Install and authenticate kubectl for GKE, switch between clusters, and list a cluster's nodes, Pods and Services.",
          ["installing kubectl: gcloud components install kubectl, or the OS package; Cloud Shell has it",
           "the gke-gcloud-auth-plugin that kubectl needs for GKE authentication",
           "gcloud container clusters get-credentials NAME --location=LOCATION writes a context to ~/.kube/config; private clusters with the DNS-based endpoint or authorised networks",
           "contexts: kubectl config get-contexts and use-context; one context per cluster",
           "viewing inventory: kubectl get nodes -o wide, get pods -A, get services, get deployments, describe; the console's Workloads and Services pages",
           "gcloud versus kubectl: gcloud container manages the cluster and node pools (infrastructure); kubectl manages what runs inside it",
           "permissions: IAM roles such as roles/container.developer and Kubernetes RBAC together"],
          "a terminal installing the plugin, fetching credentials for two clusters, then kubectl get nodes, pods and services, matched to the console's Workloads page.", [S2, S3]),
        R("gcp-core.27", "Building and storing images: Cloud Build and Artifact Registry", [S3]),
        R("gcp-core.31", "Running apps on GKE: Artifact Registry, Services, Pod autoscaling and Workload Identity Federation for GKE", [S2, S3, S4]),
    ],
    "labs": [
        LAB("Lab: Deploy a container from Artifact Registry to a GKE Autopilot cluster", 7, 40,
            ["Enable the GKE and Artifact Registry APIs and create an Autopilot cluster 'ace-autopilot' in your region (it takes several minutes).",
             "Create a Docker repository 'ace-repo' in Artifact Registry and build a small sample web app into it with gcloud builds submit --tag REGION-docker.pkg.dev/PROJECT_ID/ace-repo/hello:v1.",
             "Get credentials with gcloud container clusters get-credentials ace-autopilot --location=REGION and check kubectl get nodes.",
             "Create a Deployment 'hello' with 2 replicas from your image, requesting 250m CPU and 512Mi memory, and expose it with a LoadBalancer Service on port 80.",
             "Wait for the external IP (kubectl get service hello -w) and curl it from Cloud Shell.",
             "List the cluster inventory: kubectl get pods,services,deployments and compare with the console's Workloads page."],
            "curl to the Service's external IP returns the app, and kubectl get deploy hello shows 2/2 ready.",
            "Delete the Service first (it removes the load balancer), then the cluster: gcloud container clusters delete ace-autopilot --location=REGION. Keep the Artifact Registry repository for section 7 or delete it."),
    ],
    "quiz": {"focus": [
        "Autopilot versus Standard clusters",
        "Regional versus zonal clusters",
        "Private clusters and the control plane endpoint",
        "Installing kubectl and the GKE auth plugin",
        "Getting credentials for a cluster",
        "gcloud container versus kubectl",
        "Pods versus Deployments",
        "Exposing an app with a LoadBalancer Service",
        "Letting GKE pull images from Artifact Registry",
        "Viewing nodes, Pods and Services",
    ]},
})

# ------------------------------------------------------------------------------------------------ 7
S.append({
    "title": "Operating GKE: node pools, stateful apps and autoscaling",
    "lessons": [
        N("gcp-ace.10", "GKE node pools in operation: add, change, autoscale, upgrade and remove", 6,
          "Manage the node pools of a Standard cluster: add a pool with the right machine type, resize it, autoscale it, upgrade it and remove it safely.",
          ["a node pool is a group of identical nodes (machine type, disk, image, labels, taints); a Standard cluster can have many, Autopilot manages nodes for you",
           "adding a pool: gcloud container node-pools create with --machine-type, --num-nodes, --node-labels, --node-taints and --spot",
           "resizing: gcloud container clusters resize --node-pool --num-nodes; editing labels, taints and some settings in place",
           "cluster autoscaler per pool: --enable-autoscaling --min-nodes --max-nodes (per zone) or --total-min/max-nodes; node auto-provisioning creates pools for you",
           "upgrades: release channels, maintenance windows and exclusions; surge upgrades (max-surge, max-unavailable) and blue-green node pool upgrades",
           "removing a pool safely: cordon and drain first (or let GKE drain), respect PodDisruptionBudgets, then gcloud container node-pools delete",
           "moving workloads between pools with nodeSelector or node affinity on the pool's label (cloud.google.com/gke-nodepool)"],
          "a cluster with a general pool and a new Spot pool; Pods moving over with a nodeSelector; the old pool draining and being deleted.", [S3]),
        R("k8s-core.16", "StatefulSets: stable names and storage for stateful apps", [S3]),
        N("gcp-ace.11", "Pod autoscaling on GKE: HPA, VPA and Autopilot resource requests", 6,
          "Configure Horizontal and Vertical Pod Autoscaling on GKE and set the resource requests Autopilot bills and schedules by.",
          ["Horizontal Pod Autoscaler: scale replicas on CPU, memory or custom and external metrics (Cloud Monitoring); kubectl autoscale and the autoscaling/v2 manifest",
           "Vertical Pod Autoscaler on GKE: enable it on the cluster, then a VerticalPodAutoscaler object with updateMode Off (recommendations only), Initial or Auto (Recreate); don't combine with an HPA on the same CPU or memory metric",
           "multidimensional Pod autoscaling and the GKE workload recommendations in the console",
           "Autopilot: you pay for Pod resource requests, not nodes; minimum and default requests, CPU to memory ratios, and what happens when you set none",
           "Autopilot compute classes (for example Scale-Out, Performance, Accelerator) selected with a nodeSelector",
           "how Pod autoscaling and node autoscaling work together: pending Pods trigger the cluster autoscaler on Standard",
           "checking it: kubectl get hpa, kubectl describe vpa, and events"],
          "a Deployment under load: the HPA adding replicas, the VPA recommending bigger requests, and an Autopilot bill line tied to requests.", [S3]),
        R(f"{DEVOPS}.17", "Canary, blue/green and traffic splitting on Cloud Run and GKE, with success metrics", [S3]),
    ],
    "labs": [
        LAB("Lab: Add a node pool, autoscale it and scale Pods with an HPA", 3, 40,
            ["Create a zonal Standard cluster 'ace-std' with one e2-medium node in the default pool (gcloud container clusters create ace-std --zone=ZONE --num-nodes=1 --machine-type=e2-medium).",
             "Add a node pool 'spot-pool' with Spot e2-medium nodes, the label pool=spot and autoscaling from 1 to 3 nodes.",
             "Deploy the sample web app (from section 6, or us-docker.pkg.dev/google-samples/containers/gke/hello-app:1.0) with a nodeSelector pool=spot and a 200m CPU request.",
             "Create a HorizontalPodAutoscaler for it (target 50% CPU, 1 to 8 replicas) with kubectl autoscale.",
             "Generate load from a busybox Pod looping wget against the Service, and watch kubectl get hpa,pods -w and kubectl get nodes as replicas and nodes grow.",
             "Stop the load and watch the replicas fall back."],
            "kubectl get hpa shows the replicas rising under load and falling after, and new Pods land on spot-pool nodes.",
            "Delete the cluster: gcloud container clusters delete ace-std --zone=ZONE. Delete the Artifact Registry repository from section 6 if you kept it."),
    ],
    "quiz": {"focus": [
        "Adding a node pool with a different machine type",
        "Cluster autoscaler limits per node pool",
        "Draining a node pool before deleting it",
        "Surge and blue-green node upgrades",
        "Release channels and maintenance windows",
        "StatefulSets versus Deployments",
        "Horizontal Pod Autoscaler targets",
        "Vertical Pod Autoscaler update modes",
        "Autopilot billing by Pod requests",
        "Splitting traffic between versions on GKE",
    ]},
})

# ------------------------------------------------------------------------------------------------ 8
S.append({
    "title": "Serverless: Cloud Run, Cloud Run functions and events",
    "lessons": [
        R("gcp-core.28", "Cloud Run services: deploy, revisions, traffic splitting and autoscaling", [S2, S3]),
        R("gcp-core.29", "Event-driven apps: Cloud Run functions, Cloud Run jobs, Pub/Sub and Eventarc", [S2]),
    ],
    "labs": [
        LAB("Lab: Deploy two Cloud Run revisions, split traffic and react to a Cloud Storage event", 2, 35,
            ["Deploy the sample container us-docker.pkg.dev/cloudrun/container/hello to Cloud Run as 'ace-hello' in your region, allowing unauthenticated access.",
             "Deploy a second revision with an environment variable change and --no-traffic, then tag it 'green' and open its tagged URL.",
             "Split traffic 90/10 between the old and new revisions with gcloud run services update-traffic ace-hello --to-revisions=OLD=90,NEW=10, then move to 100% new.",
             "Set autoscaling limits: --min-instances=0 --max-instances=3 and concurrency 50; read them back with gcloud run services describe.",
             "Create a bucket and deploy a Cloud Run function (Python or Node.js) triggered by google.cloud.storage.object.v1.finalized on that bucket that logs the object name.",
             "Upload a file with gcloud storage cp and find the function's log line in Logs Explorer."],
            "The service serves 100% from the new revision after the split, and the function's log shows the uploaded file's name.",
            "Delete the Cloud Run service, the function, its Eventarc trigger and the bucket (gcloud run services delete, gcloud functions delete, gcloud storage rm -r gs://BUCKET)."),
    ],
    "quiz": {"focus": [
        "Cloud Run services versus jobs",
        "Deploying a new revision without traffic",
        "Revision tags for testing",
        "Traffic splitting between revisions",
        "Minimum and maximum instances",
        "Concurrency per instance",
        "Cloud Run functions triggers",
        "Eventarc and Cloud Storage events",
        "Pub/Sub push versus Eventarc triggers",
        "Choosing Cloud Run functions or Cloud Run",
    ]},
})

# ------------------------------------------------------------------------------------------------ 9
S.append({
    "title": "AI workloads, notebooks and developer environments",
    "lessons": [
        R("gcp-ai.07", "Gemini Enterprise Agent Platform: Model Garden, Agent Studio, AutoML and MLOps", [S2]),
        R(f"{AGENTIC}.29", "Choosing a runtime for agents: Agent Runtime, Cloud Run or GKE", [S2]),
        R(f"{AGENTIC}.30", "Deploying an ADK agent to Agent Runtime and Cloud Run", [S3]),
        N("gcp-ace.12", "Notebooks on Google Cloud: Agent Platform Workbench, Colab Enterprise and BigQuery", 6,
          "Create, secure, stop and clean up managed notebooks in Agent Platform Workbench, Colab Enterprise and BigQuery Studio.",
          ["three places to run notebooks: Agent Platform Workbench instances (formerly Vertex AI Workbench; a JupyterLab VM you manage), Colab Enterprise (managed runtimes, shared notebooks) and BigQuery Studio notebooks (Colab Enterprise inside BigQuery)",
           "creating a Workbench instance: machine type, GPUs, disk, network without public IP, service account or single-user access, idle shutdown",
           "Colab Enterprise runtime templates set machine type, network and idle shutdown for everyone who uses them",
           "BigQuery notebooks: query results straight into DataFrames with BigQuery DataFrames; notebooks saved as code assets in the project",
           "IAM: roles/notebooks.admin or runner, roles/aiplatform.colabEnterpriseUser, and the data roles the notebook's identity needs",
           "managing cost: idle shutdown, stopping instances, scheduling notebook runs, and deleting instances and their disks",
           "upgrading and backing up Workbench instances (data disk persists)"],
          "the three notebook homes side by side, then an idle-shutdown timer stopping a Workbench VM.", [S3]),
        R(f"{DEVOPS}.10", "Cloud Workstations and Cloud Shell: secure developer environments", [S3]),
    ],
    "labs": [],
    "quiz": {"focus": [
        "Choosing Agent Runtime, Cloud Run or GKE for an agent",
        "Deploying an agent to Agent Runtime",
        "Model Garden and Agent Platform",
        "Workbench instances versus Colab Enterprise",
        "BigQuery notebooks",
        "Idle shutdown and notebook costs",
        "Runtime templates in Colab Enterprise",
        "Cloud Workstations configurations",
        "Cloud Shell limits",
        "Securing notebooks without public IPs",
    ]},
})

# ------------------------------------------------------------------------------------------------ 10
S.append({
    "title": "Storage: Cloud Storage, file storage and loading data",
    "lessons": [
        R("gcp-core.21", "Cloud Storage: buckets, objects, storage classes and locations", [S2]),
        R("gcp-core.22", "Protecting data in Cloud Storage: access control, versioning, soft delete, lifecycle rules and signed URLs", [S3]),
        N("gcp-ace.13", "File storage on Google Cloud: Filestore, NetApp Volumes and Managed Lustre", 6,
          "Choose and deploy managed file storage: Filestore, Google Cloud NetApp Volumes or Google Cloud Managed Lustre, and mount it from VMs and GKE.",
          ["when you need a file system (NFS or SMB, POSIX semantics) rather than object storage or block disks",
           "Filestore: managed NFS; tiers (Basic HDD/SSD, Zonal, Regional, Enterprise); capacity and performance scale together; backups and snapshots",
           "Google Cloud NetApp Volumes: NFS and SMB with NetApp ONTAP features, storage pools and service levels, snapshots, replication; good for Windows shares and lifted enterprise apps",
           "Google Cloud Managed Lustre: a parallel file system for AI training and HPC with very high throughput",
           "mounting: from a VM with mount -t nfs, and in GKE with the Filestore CSI driver (a PersistentVolumeClaim with a filestore StorageClass)",
           "networking: private services access or VPC peering on a VPC; choose the same region as the clients",
           "comparing cost and durability with Persistent Disk, Hyperdisk and Cloud Storage FUSE"],
          "a decision tree: object, block or file; then Filestore, NetApp Volumes and Managed Lustre as three branches with one example workload each.", [S2]),
        N("gcp-ace.14", "Loading data: gcloud storage, BigQuery loads and Storage Transfer Service", 6,
          "Move data into Google Cloud with the right tool: gcloud storage for files, bq load for tables, Storage Transfer Service and Transfer Appliance for big or scheduled moves.",
          ["gcloud storage cp, mv, rsync and ls (gsutil is legacy): parallel composite uploads, -r for folders, setting storage class on upload",
           "loading into BigQuery: bq load (CSV, JSON, Avro, Parquet) with a schema or --autodetect, loading from Cloud Storage URIs and wildcards, external tables and BigLake",
           "load jobs versus streaming (Storage Write API) versus query results, and that batch loads from Cloud Storage are free",
           "Storage Transfer Service: scheduled or one-off transfers from other clouds, HTTP lists, on-premises file systems (with agents) or between buckets",
           "Transfer Appliance for many terabytes over a slow link; the rule of thumb from transfer time",
           "BigQuery Data Transfer Service for SaaS sources and scheduled queries",
           "checking a transfer: job runs, logs and bq show -j for load jobs"],
          "a map of sources (laptop, on-premises, another cloud, SaaS) with arrows labelled by tool into Cloud Storage and BigQuery.", [S2]),
        R("gcp-security.01", "Cloud KMS: key rings, keys, rotation and CMEK", [S3, S4]),
    ],
    "labs": [
        LAB("Lab: Secure a bucket, add lifecycle rules and load a CSV into BigQuery", 4, 35,
            ["Create a bucket in your region with uniform bucket-level access and public access prevention: gcloud storage buckets create gs://BUCKET --location=REGION --uniform-bucket-level-access --public-access-prevention.",
             "Turn on object versioning, upload a small CSV file twice with gcloud storage cp, and list both generations with gcloud storage ls -a.",
             "Add a lifecycle configuration (JSON) that moves objects to Nearline after 30 days and deletes noncurrent versions after 7 days; read it back with gcloud storage buckets describe.",
             "Create a signed URL valid for 10 minutes for the CSV and open it from a browser.",
             "Create a BigQuery dataset 'ace_lab' and load the CSV from the bucket with bq load --autodetect --source_format=CSV ace_lab.sample gs://BUCKET/FILE.csv; then run a SELECT COUNT(*) on it.",
             "Check the load job with bq ls -j and bq show -j JOB_ID."],
            "The bucket shows two generations of the file, the lifecycle rules are set, the signed URL downloads the file, and the table returns its row count.",
            "Delete the bucket with all versions (gcloud storage rm -r gs://BUCKET) and the dataset (bq rm -r -f ace_lab)."),
    ],
    "quiz": {"focus": [
        "Storage classes and minimum storage durations",
        "Bucket location types",
        "Uniform bucket-level access",
        "Signed URLs",
        "Lifecycle rules and noncurrent versions",
        "Choosing Filestore, NetApp Volumes or Managed Lustre",
        "Uploading with gcloud storage",
        "Loading into BigQuery from Cloud Storage",
        "Storage Transfer Service versus Transfer Appliance",
        "CMEK for buckets",
    ]},
})

# ------------------------------------------------------------------------------------------------ 11
S.append({
    "title": "Databases and data processing",
    "lessons": [
        R("gcp-core.23", "Choosing a database and storage service: Cloud SQL, AlloyDB, Spanner, Firestore, Bigtable, Memorystore and Filestore", [S2]),
        R("gcp-core.24", "Cloud SQL in practice: create, connect, back up, high availability and read replicas", [S2, S3]),
        N("gcp-ace.15", "AlloyDB, Spanner, Firestore and Bigtable: querying, backing up and restoring", 7,
          "Run queries and handle backups and restores on AlloyDB, Spanner, Firestore and Bigtable from the console and the command line.",
          ["AlloyDB for PostgreSQL: clusters with a primary and read pool instances; connect with psql through the Auth Proxy; continuous backup and point-in-time recovery plus on-demand and scheduled backups; restore creates a new cluster",
           "Spanner: instances, compute capacity (nodes or processing units) and editions; GoogleSQL or PostgreSQL dialect; gcloud spanner databases execute-sql; backups and point-in-time recovery (version retention); restore to a new database",
           "Firestore: Native mode documents and collections, queries with indexes; scheduled backups and point-in-time recovery; managed export and import to Cloud Storage",
           "Bigtable: instances, clusters and tables; row keys decide performance; the cbt CLI and Bigtable Studio for reads; backups and restore to a new table; replication with app profiles",
           "the pattern they share: restores create a new database, cluster or table, so plan names and connection changes",
           "querying from BigQuery with federated queries where supported"],
          "four database icons each showing a query running, a backup being taken and a restore landing in a new resource.", [S3]),
        N("gcp-ace.16", "BigQuery and Dataflow jobs: running queries, checking job status and estimating cost", 6,
          "Run and inspect BigQuery and Dataflow jobs, and estimate query and storage costs before they surprise you.",
          ["BigQuery jobs: query, load, extract and copy; bq query --use_legacy_sql=false, bq ls -j, bq show -j, INFORMATION_SCHEMA.JOBS",
           "estimating query cost: the console's bytes-processed estimate and bq query --dry_run; on-demand per TiB scanned versus capacity (editions with slots and reservations)",
           "cutting cost: select only needed columns, partitioning and clustering, maximum bytes billed, and query caching",
           "BigQuery storage pricing: active versus long-term (after 90 days unchanged), logical versus physical billing",
           "Dataflow jobs: templates (Google-provided and Flex), launching with gcloud dataflow flex-template run, job states (Running, Done, Failed, Cancelled, Drained), the job graph and worker logs",
           "stopping a streaming job: drain versus cancel",
           "the Pricing Calculator for storage and database estimates"],
          "a query editor showing the 'will process 2.1 GB' estimate, then the Dataflow job graph with step metrics and a Drain button.", [S3]),
        R("gcp-core.25", "Data and analytics services: BigQuery, Pub/Sub, Dataflow and loading data", [S2]),
        N("gcp-ace.17", "Managed Service for Apache Kafka and Memorystore: deploying managed streaming and caching", 6,
          "Choose between Pub/Sub and Google Cloud Managed Service for Apache Kafka, deploy a Kafka cluster, and deploy Memorystore for a cache.",
          ["Pub/Sub versus Managed Kafka: serverless global messaging versus Kafka-compatible clusters for apps and tools that already speak Kafka",
           "Managed Kafka: clusters sized by vCPU and memory, topics and partitions, consumer groups, connecting from a VPC with subnets you choose, IAM authentication, Kafka Connect clusters",
           "creating one: gcloud managed-kafka clusters create and topics create",
           "Memorystore: Memorystore for Valkey (the open-source Redis fork), Memorystore for Redis Cluster, Memorystore for Redis and Memcached; private connectivity with Private Service Connect or private services access",
           "high availability: replicas across zones, and persistence (RDB and AOF) where offered",
           "cache patterns: cache-aside and session storage; never the only copy of data"],
          "a producer app writing to Kafka topics in Managed Kafka and an app reading through a Memorystore cache in front of Cloud SQL.", [S2]),
        N("gcp-ace.18", "Database Center and multi-region redundancy across data services", 6,
          "Watch the whole database fleet from Database Center and plan multi-region redundancy for each data service.",
          ["Database Center: one view of Cloud SQL, AlloyDB, Spanner, Bigtable, Firestore and Memorystore across projects, with health issues and recommendations (no backups, outdated versions, public IPs, high availability off)",
           "asking Gemini in Database Center about the fleet in natural language",
           "redundancy options by service: Cloud Storage dual-region and multi-region (turbo replication), Spanner multi-region configurations, Firestore multi-region locations, Bigtable replication, Cloud SQL cross-region read replicas and promotion, AlloyDB cross-region secondary clusters, BigQuery multi-region datasets and cross-region replication",
           "RPO and RTO in plain words, and matching them to the options",
           "testing failover and restore, not just configuring it"],
          "the Database Center dashboard with fleet health tiles, then a world map showing each service's replication across regions.", [S2, S3]),
    ],
    "labs": [
        LAB("Lab: Create a Cloud SQL instance, back it up, restore it and run BigQuery jobs", 4, 45,
            ["Create a small Cloud SQL for PostgreSQL instance 'ace-sql' (Enterprise edition, 1 vCPU shared-core or the smallest tier, zonal, 10 GB) in your region.",
             "Connect with gcloud sql connect ace-sql --user=postgres, create a database and a table, and insert three rows.",
             "Take an on-demand backup with gcloud sql backups create --instance=ace-sql and list it.",
             "Delete one row, then restore the backup to the same instance with gcloud sql backups restore and check that the row is back.",
             "In BigQuery, run a dry run of a query on a public dataset (bq query --dry_run --use_legacy_sql=false) to see the bytes it would process, then run it and inspect the job with bq show -j.",
             "Open Database Center and find ace-sql and its health issues."],
            "The deleted row is back after the restore, and you can state the bytes processed by your BigQuery query.",
            "Delete the instance (gcloud sql instances delete ace-sql); its automatic and on-demand backups are deleted with it."),
    ],
    "quiz": {"focus": [
        "Choosing Cloud SQL, AlloyDB or Spanner",
        "Choosing Firestore or Bigtable",
        "Cloud SQL high availability and read replicas",
        "Backups and point-in-time recovery",
        "Restoring creates a new resource",
        "Estimating BigQuery query cost",
        "Dataflow job states and drain",
        "Pub/Sub versus Managed Service for Apache Kafka",
        "Memorystore choices",
        "Database Center recommendations",
    ]},
})

# ------------------------------------------------------------------------------------------------ 12
S.append({
    "title": "Networking: VPCs, firewalls, connectivity and load balancing",
    "lessons": [
        R("gcp-core.16", "VPC networks: global networks, regional subnets, IP ranges and routes", [S2]),
        R("gcp-core.17", "Firewall rules and Cloud NGFW policies: targets, network tags, secure tags and service accounts", [S2, S3]),
        R("gcp-core.18", "Private and outbound access: static IPs, Cloud NAT, Private Google Access and Cloud DNS", [S3]),
        N("gcp-ace.19", "Network operations: expanding subnets, reserving IP addresses and adding custom routes", 6,
          "Carry out everyday VPC changes: expand a subnet's range, reserve static internal and external addresses, and add custom static routes.",
          ["expanding a subnet's primary IPv4 range: gcloud compute networks subnets expand-ip-range --prefix-length; ranges can only grow, can't overlap, and can't shrink; plan for secondary ranges used by GKE",
           "reserving addresses: static external (regional or global) with gcloud compute addresses create, promoting an ephemeral address to static, and static internal addresses with --subnet and --addresses",
           "unused static external addresses cost money; list them and release them",
           "routes: system-generated (subnet and default internet) versus custom static routes; gcloud compute routes create with --destination-range, --next-hop-instance, -ilb, -vpn-tunnel or -gateway, --priority and --tags",
           "dynamic routes learned by Cloud Router over BGP, and the VPC's dynamic routing mode (regional or global)",
           "checking reachability with Connectivity Tests in Network Intelligence Center"],
          "a VPC diagram where a subnet grows from /24 to /22, a static IP is pinned to a VM, and a custom route sends traffic for 10.50.0.0/16 to an appliance VM.", [S3]),
        R("gcp-core.20", "Connecting networks: VPC Network Peering, Shared VPC, Cloud VPN and Cloud Interconnect", [S2]),
        R("gcp-core.19", "Cloud Load Balancing: choosing a load balancer, and Network Service Tiers", [S2]),
    ],
    "labs": [
        LAB("Lab: Build a custom VPC with a firewall policy, Cloud NAT and a growing subnet", 4, 40,
            ["Create a custom-mode VPC 'ace-vpc' with a subnet 'ace-sub' 10.10.0.0/24 in your region and Private Google Access on.",
             "Create a global network firewall policy 'ace-fw', add a rule allowing TCP 22 from 35.235.240.0/20 to all instances and a rule denying egress to 0.0.0.0/0 on TCP 25, and associate the policy with ace-vpc.",
             "Create a VM with no external IP in ace-sub and reach it with gcloud compute ssh --tunnel-through-iap.",
             "From the VM, try curl -I https://www.debian.org (it fails); then add a Cloud Router and Cloud NAT for the region and try again (it works).",
             "Expand ace-sub to /22 with gcloud compute networks subnets expand-ip-range and reserve the static internal address 10.10.1.10 in it.",
             "Run a Connectivity Test from the VM to 8.8.8.8 on TCP 443 and read the result."],
            "The VM reaches the internet only after Cloud NAT is added, the subnet shows 10.10.0.0/22, and the reserved internal address is listed.",
            "Delete the VM, the Connectivity Test, the NAT and router, the reserved address, the firewall policy association and policy, the subnet and the VPC, in that order."),
    ],
    "quiz": {"focus": [
        "Custom-mode versus auto-mode VPCs",
        "Expanding a subnet's IP range",
        "VPC firewall rules versus Cloud NGFW policies",
        "Secure tags and service accounts as firewall targets",
        "Rule priority and implied rules",
        "Cloud NAT for VMs without external IPs",
        "Reserving static external and internal IPs",
        "Custom static routes and next hops",
        "Cloud VPN versus Cloud Interconnect versus peering",
        "Choosing a load balancer and network tier",
    ]},
})

# ------------------------------------------------------------------------------------------------ 13
S.append({
    "title": "Infrastructure as code and AI-assisted tooling",
    "lessons": [
        R("gcp-core.34", "Infrastructure as code on Google Cloud: Terraform, Infrastructure Manager and Config Connector", [S2]),
        R(f"{DEVOPS}.05", "Infrastructure as code on Google Cloud: Terraform, Infrastructure Manager, Config Connector, Helm and Application Design Center", [S2]),
        N("gcp-ace.20", "Cloud Foundation Fabric and FAST: a landing zone from ready-made Terraform", 6,
          "Explain what Cloud Foundation Fabric and its FAST stages provide, and how to use them to stand up an organization's foundation with Terraform.",
          ["Cloud Foundation Fabric: an open-source collection of Terraform modules and blueprints maintained by Google Cloud engineers (projects, VPCs, IAM, GKE and more)",
           "FAST (Fabric FAST): a staged landing zone: bootstrap (organization, billing, automation service accounts and state buckets), resource management (folders and project factory), security, networking, then project and application stages",
           "why stages: each stage has its own service account and state, so permissions stay small",
           "what you need first: an organization, a billing account and an administrator who runs the bootstrap once",
           "using a single Fabric module in your own Terraform (module source pointing to a version tag)",
           "where it sits next to Google Cloud Setup in the console and Infrastructure Manager, which can run the Terraform for you"],
          "a staircase of FAST stages from bootstrap to applications, each step owning its own service account and state bucket.", [S2]),
        R(f"{DEVOPS}.11", "AI for DevOps: Gemini Cloud Assist, Antigravity, the Gemini CLI and MCP servers", [S2, S3]),
    ],
    "labs": [
        LAB("Lab: Create and change resources with Terraform in Cloud Shell", 1, 35,
            ["In Cloud Shell, make a folder with main.tf that uses the google provider (project and region as variables) and creates a Cloud Storage bucket and a custom VPC with one subnet.",
             "Run terraform init, terraform plan and terraform apply; confirm the resources in the console.",
             "Add a label to the bucket in main.tf, run terraform plan to see an in-place update, and apply it.",
             "Create a VM by hand in the console in that subnet, then run terraform plan and notice Terraform doesn't know about it.",
             "Ask the Gemini CLI (or Gemini Cloud Assist) to explain your main.tf and suggest one improvement; review the suggestion before using it."],
            "terraform apply finishes with the bucket and VPC created and updated, and terraform state list shows both.",
            "Delete the hand-made VM, then run terraform destroy and confirm the bucket and VPC are gone."),
    ],
    "quiz": {"focus": [
        "Declarative infrastructure as code",
        "terraform plan versus apply",
        "Terraform state and remote state buckets",
        "Infrastructure Manager",
        "Config Connector and Kubernetes-style resources",
        "Helm for applications on GKE",
        "Cloud Foundation Fabric and FAST stages",
        "Application Design Center",
        "Gemini CLI and Antigravity",
        "Reviewing AI-generated changes before applying",
    ]},
})

# ------------------------------------------------------------------------------------------------ 14
S.append({
    "title": "Logging: audit logs, Logs Explorer and log routing",
    "lessons": [
        R(f"{DEVOPS}.04", "Monitoring and logging across many projects: metrics scopes, log buckets and aggregated sinks", [S1, S3]),
        R("gcp-ops.04", "Collecting logs: Ops Agent, OpenTelemetry, Cloud Audit Logs and VPC Flow Logs", [S3]),
        R("gcp-ops.05", "Logs Explorer and the Logging query language, with AI-assisted analysis", [S3]),
        R("gcp-core.33", "Routing logs: the Log Router, sinks, log buckets and Observability Analytics", [S3]),
    ],
    "labs": [
        LAB("Lab: Install the Ops Agent, turn on Data Access logs and route logs to BigQuery", 4, 35,
            ["Create an e2-small Debian VM and install the Ops Agent with the agent policy or the install script; confirm it with sudo systemctl status google-cloud-ops-agent.",
             "In IAM & Admin > Audit Logs, turn on Data Read and Data Write logs for Cloud Storage; then read an object in a bucket and find the Data Access entry in Logs Explorer.",
             "Write a Logs Explorer query for the VM's syslog entries with severity >= WARNING and open one entry's details (resource, labels, jsonPayload or textPayload).",
             "Create a BigQuery dataset 'ace_logs' and a sink that routes logs with resource.type=\"gce_instance\" to it; grant the sink's writer identity BigQuery Data Editor on the dataset.",
             "Create a user-defined log bucket with Observability Analytics on and a 30-day retention, and run a SQL query on it in Observability Analytics."],
            "The Ops Agent is active, a Data Access log entry is visible, and VM log entries appear in the ace_logs dataset.",
            "Delete the sink, the log bucket, the dataset, the VM and the test bucket, and turn the Cloud Storage Data Access logs off again (they can be costly)."),
    ],
    "quiz": {"focus": [
        "Admin Activity versus Data Access audit logs",
        "Turning on Data Access logs",
        "VPC Flow Logs and firewall rules logging",
        "The Ops Agent",
        "Logging query language basics",
        "Log Router sinks and destinations",
        "Exporting logs to BigQuery or an external system",
        "Log buckets and retention",
        "Observability Analytics with SQL",
        "Metrics scopes across projects",
    ]},
})

# ------------------------------------------------------------------------------------------------ 15
S.append({
    "title": "Monitoring, diagnostics and platform health",
    "lessons": [
        R("gcp-core.32", "Cloud Monitoring: dashboards, uptime checks and alerting policies", [S3]),
        R("gcp-ops.06", "Cloud Monitoring metrics: custom, log-based and Managed Service for Prometheus", [S3]),
        R("gcp-ops.07", "Cloud Trace and OpenTelemetry: spans, waterfalls and correlating logs", [S3]),
        N("gcp-ace.21", "Diagnosing applications: Cloud Profiler, Query Insights and index advisor", 6,
          "Use Cloud Profiler, Query Insights and index advisor alongside Cloud Trace to find why an application or database is slow.",
          ["a diagnosis path: symptom in a dashboard or alert, then trace (where time goes), profile (which code burns CPU or memory), database insights (which queries)",
           "Cloud Profiler: a low-overhead continuous profiler; add the agent to Java, Go, Node.js or Python apps; flame graphs for CPU time, heap and wall time; compare versions",
           "Query Insights for Cloud SQL and AlloyDB: top queries by load, query plans, tags from application frameworks, wait events and lock analysis",
           "index advisor: recommended indexes for slow queries in Cloud SQL and AlloyDB (and BigQuery's index and partitioning recommendations)",
           "Spanner's query insights and lock insights; BigQuery's execution graph",
           "acting on findings safely: test the index or code change, then measure again"],
          "a slow-request alert leading to a trace waterfall, a flame graph with one wide function, and Query Insights pointing at one query with an index suggestion.", [S3]),
        R(f"{DEVOPS}.35", "Investigating with Gemini Cloud Assist", [S3]),
        R("gcp-core.35", "Help from the platform: Gemini Cloud Assist, Cloud Hub, Personalized Service Health and Active Assist", [S3]),
    ],
    "labs": [
        LAB("Lab: Create an alerting policy, a log-based metric and an uptime check", 3, 30,
            ["Deploy the sample container us-docker.pkg.dev/cloudrun/container/hello to Cloud Run as 'ace-watch' (unauthenticated).",
             "Create an email notification channel for yourself in Monitoring > Alerting.",
             "Create an uptime check on the service URL every minute from three regions, with an alert to your channel.",
             "Create a counter log-based metric 'ace_errors' for Cloud Run logs with severity>=ERROR, and an alerting policy that fires when it is above 0 for 5 minutes.",
             "Create a dashboard with the request count and latency of the service and your log-based metric.",
             "Open Personalized Service Health and Cloud Hub and note any active events for your project's products."],
            "The uptime check shows passing results from three regions, and the alerting policies are listed as enabled.",
            "Delete the alerting policies, the uptime check, the log-based metric, the dashboard and the Cloud Run service."),
    ],
    "quiz": {"focus": [
        "Alerting on a resource metric",
        "Custom metrics from an application",
        "Log-based metrics",
        "Managed Service for Prometheus",
        "Uptime checks",
        "Cloud Trace versus Cloud Profiler",
        "Query Insights and index advisor",
        "Personalized Service Health",
        "Active Assist recommendations",
        "Cloud Hub and Gemini Cloud Assist",
    ]},
})

# ------------------------------------------------------------------------------------------------ 16
S.append({
    "title": "IAM and service accounts",
    "lessons": [
        R("gcp-core.07", "IAM policies: principals, roles, bindings and inheritance", [S4]),
        R("gcp-core.08", "Basic, predefined and custom roles, and right-sizing access with IAM recommendations", [S4]),
        N("gcp-ace.22", "IAM in practice: reading policies with gcloud and troubleshooting access", 6,
          "View, change and troubleshoot IAM policies with gcloud, Policy Troubleshooter and Policy Analyzer.",
          ["reading a policy: gcloud projects get-iam-policy (and folders, organizations, resources such as buckets) with --format and --flatten to list member and role",
           "changing it safely: add-iam-policy-binding and remove-iam-policy-binding (with --condition) rather than set-iam-policy, and why etags prevent lost updates",
           "effective access is the union of bindings up the hierarchy, minus deny policies and principal access boundaries",
           "Policy Troubleshooter: why a principal can or cannot use a permission on a resource, including deny and conditions",
           "Policy Analyzer: who has a permission on what, across the organization",
           "custom roles in practice: gcloud iam roles create from a YAML file or by copying a predefined role, launch stages, and permissions that can't be in custom roles",
           "testing with a second account or by impersonating a service account"],
          "a terminal flattening a project policy into a member/role table, then Policy Troubleshooter showing which binding grants (or denies) access.", [S4]),
        R("gcp-core.09", "Service accounts: create, attach and grant, without keys", [S4]),
        N("gcp-ace.23", "Google-managed service accounts and service agents, and managing who can use a service account", 6,
          "Recognise default and Google-managed service accounts, grant service agents what they need, and control who can use or impersonate a service account.",
          ["three kinds: user-managed service accounts you create, default service accounts (Compute Engine default with Editor in older projects), and Google-managed service agents that products use",
           "service agents: names like service-PROJECT_NUMBER@gcp-sa-*.iam.gserviceaccount.com, roles such as roles/run.serviceAgent; granting them access, for example to a CMEK key or another project's Artifact Registry",
           "the iam.automaticIamGrantsForDefaultServiceAccounts org policy and replacing default service accounts with dedicated ones",
           "a service account is also a resource: its own IAM policy decides who can use it (roles/iam.serviceAccountUser to attach it, roles/iam.serviceAccountTokenCreator to impersonate it)",
           "gcloud iam service-accounts get-iam-policy and add-iam-policy-binding on the service account itself",
           "disabling, deleting and undeleting service accounts; keys disabled by policy (iam.disableServiceAccountKeyCreation)"],
          "a project with three badges: a custom service account, a default one with a warning, and a Google service agent; then the service account's own policy granting one engineer the right to impersonate it.", [S4]),
        R("gcp-iam.01", "Service accounts done right: impersonation, short-lived tokens and Workload Identity Federation", [S4]),
    ],
    "labs": [
        LAB("Lab: Create a custom role, a least-privilege service account and use impersonation", 6, 30,
            ["Create a custom role 'aceBucketReader' from a YAML file with storage.buckets.list, storage.objects.get and storage.objects.list.",
             "Create a service account 'ace-reader' and grant it the custom role on the project (gcloud projects add-iam-policy-binding).",
             "Grant your own account roles/iam.serviceAccountTokenCreator on ace-reader only (gcloud iam service-accounts add-iam-policy-binding).",
             "Create a bucket with one object and list it while impersonating: gcloud storage ls gs://BUCKET --impersonate-service-account=ace-reader@PROJECT_ID.iam.gserviceaccount.com.",
             "Try to delete the object with impersonation and read the permission-denied error; then check the same access in Policy Troubleshooter.",
             "Print the project policy as a table with gcloud projects get-iam-policy PROJECT_ID --flatten='bindings[].members' --format='table(bindings.role,bindings.members)'."],
            "Listing works and deleting fails while impersonating ace-reader, and Policy Troubleshooter explains both results.",
            "Remove the bindings, delete the service account, the custom role (gcloud iam roles delete) and the bucket."),
    ],
    "quiz": {"focus": [
        "Basic, predefined and custom roles",
        "Policy inheritance down the hierarchy",
        "add-iam-policy-binding versus set-iam-policy",
        "Policy Troubleshooter",
        "IAM conditions",
        "Service account user versus token creator",
        "Service agents",
        "Default service accounts and their risks",
        "Short-lived credentials instead of keys",
        "Workload Identity Federation for GKE and external workloads",
    ]},
})

# ------------------------------------------------------------------------------------------------ 17
S.append({
    "title": "Final review and exam strategy",
    "lessons": [
        L("Final review: setting up the environment and planning a solution", 8,
          "Recall the most-tested facts and decisions of the first two exam sections and spot the traps in their questions.",
          ["setting up: hierarchy and inheritance, organization policies, Cloud Identity and groups, Workforce Identity Federation, APIs, quotas, Cloud Asset Inventory, billing accounts, budgets and billing export",
           "compute choices: Compute Engine, MIGs, Spot, custom machine types, GKE Autopilot or Standard, Cloud Run, Cloud Run functions, Agent Runtime; GPUs or TPUs",
           "storage and data choices: storage classes, file storage, Cloud SQL, AlloyDB, Spanner, Firestore, Bigtable, BigQuery, Pub/Sub, Kafka, Memorystore; loading data",
           "networking: custom VPCs, firewalls and Cloud NGFW, peering, Shared VPC, VPN and Interconnect, load balancers and network tiers",
           "tooling: Terraform, Fabric FAST, Config Connector, Helm, Gemini CLI, Antigravity, Gemini Cloud Assist, Application Design Center",
           "traps: picking the most managed option that meets the need, the least privilege, the cheapest storage class that fits access patterns"],
          "a checklist that ticks through the two sections with one example question per topic.", [S1, S2]),
        L("Final review: operating the solution and configuring access", 8,
          "Recall the most-tested operations, monitoring and IAM tasks and the commands behind them.",
          ["compute operations: SSH and IAP, snapshots and images, node pools, HPA and VPA, Autopilot requests, Cloud Run revisions and traffic, GPUs, Agent Runtime, notebooks, Cloud Workstations",
           "data operations: lifecycle rules, signed URLs, queries, backups and restores, job status, Database Center, CMEK, cost estimates",
           "network operations: expanding subnets, static IPs, routes, Cloud DNS, Cloud NAT, firewall changes",
           "monitoring and logging: alerts, custom and log-based metrics, audit logs, sinks and log buckets, Profiler, Trace, Query Insights, Personalized Service Health, Active Assist, Cloud Hub",
           "access: viewing and changing IAM policies, custom roles, service accounts, impersonation, short-lived credentials, Workload Identity Federation",
           "the gcloud command groups to recognise: compute, container, run, functions, storage, sql, iam, projects, logging, monitoring"],
          "a checklist that ticks through the last two sections with the matching gcloud command group beside each topic.", [S3, S4]),
        R("core-exam.04", "Answering scenario questions: keywords and elimination"),
        R("core-exam.06", "Using mock tests well: review, gap list and retake"),
        R("core-exam.07", "Exam day: online proctoring checklist and time management"),
    ],
    "labs": [],
    "quiz": {"focus": [
        "Choosing the most managed service that fits",
        "Least privilege with predefined roles",
        "Storage class by access pattern",
        "Compute choice for a stateless container",
        "Billing export and budgets",
        "Log routing for compliance",
        "Traffic splitting for a safe release",
        "Network connectivity choice",
        "Service account impersonation",
        "Exam-day time management",
    ]},
})

for s in S:
    s["lessons"] = [l for l in s["lessons"] if l is not None]


OUTLINE = {
    "slug": SLUG,
    "title": "Google Cloud Associate Cloud Engineer Exam Prep",
    "subtitle": "Set up, deploy, run and secure solutions on Google Cloud with gcloud, the console and AI tooling, and prepare for the Associate Cloud Engineer certification",
    "level": "beginner to intermediate",
    "project": "Your own Google Cloud lab project, set up with a budget and gcloud configurations, then used for VMs with "
               "OS Login and snapshots, an autoscaled managed instance group, GKE Autopilot and Standard clusters with "
               "node pools and autoscaling, Cloud Run revisions and an event-driven function, a secured bucket and "
               "BigQuery loads, a Cloud SQL backup and restore, a custom VPC with Cloud NGFW and Cloud NAT, Terraform, "
               "logging and monitoring, and least-privilege IAM, each cleaned up after the lab",
    "prerequisites": ["google-cloud-foundation"],
    "exam": {"code": "Associate Cloud Engineer", "domains": [
        {"tag": S1, "name": "Setting up a cloud solution environment", "weight": "~20%"},
        {"tag": S2, "name": "Planning and implementing a cloud solution", "weight": "~30%"},
        {"tag": S3, "name": "Ensuring successful operation of a cloud solution", "weight": "~30%"},
        {"tag": S4, "name": "Configuring access and security", "weight": "~20%"},
    ]},
    "page": {
        "description": (
            "<p>Prepare for the <strong>Google Cloud Associate Cloud Engineer</strong> certification with short video "
            "lessons that explain, in plain English, how cloud engineers set up, deploy, run and secure solutions on "
            "Google Cloud. You set up projects, identities, organization policies, quotas and billing; launch and scale "
            "VMs; run apps on GKE, Cloud Run and Cloud Run functions; choose and operate storage, databases and data "
            "services; build VPCs with Cloud NGFW, Cloud NAT and load balancers; and use Terraform and AI tools such as "
            "Gemini Cloud Assist and the Gemini CLI.</p>"
            "<p>The course follows the current exam guide section by section, including what it added recently: Agent "
            "Runtime and notebooks, Workforce Identity Federation, Hyperdisk, AlloyDB and Managed Kafka, Database "
            "Center, Cloud Hub and Personalized Service Health. Every section ends with a quiz, most with a hands-on lab "
            "in your own project with clean-up steps, and two full practice exams test you at the end.</p>"
        ),
        "highlights": [
            "Follows the four sections and weights of the current Associate Cloud Engineer exam guide",
            "Hands-on labs in your own Google Cloud project, each with clean-up so costs stay small",
            "gcloud and kubectl commands you'll recognise in exam questions",
            "The AI tooling the exam now expects: Gemini Cloud Assist, the Gemini CLI and Antigravity",
            "A 10-question quiz with explained answers after every section",
            "Two full practice exams weighted like the real one",
        ],
        "who_this_is_for": [
            "Anyone preparing for the Google Cloud Associate Cloud Engineer exam",
            "Engineers and administrators who deploy and run workloads on Google Cloud",
            "Cloud, DevOps and support engineers moving to Google Cloud from another cloud or on-premises",
        ],
        "prerequisites": [
            "Basic IT knowledge: networks, Linux commands and what a VM is",
            "Our Google Cloud Foundation course helps but isn't required; the course reuses its lessons where needed",
            "A Google Cloud account with the free trial or a small budget for the labs",
        ],
        "learning_outcomes": [
            "Set up projects, the resource hierarchy, identities, organization policies, quotas and billing",
            "Launch, connect to, scale and patch Compute Engine VMs, and attach GPUs",
            "Deploy and operate apps on GKE, Cloud Run and Cloud Run functions",
            "Choose, load, query, back up and restore storage and database services",
            "Build and run VPCs, firewalls, Cloud NAT, DNS, hybrid connections and load balancers",
            "Provision with Terraform and use AI tools such as Gemini Cloud Assist and the Gemini CLI",
            "Monitor, log and diagnose solutions with Google Cloud Observability",
            "Manage IAM roles, custom roles and service accounts with least privilege",
        ],
        "seo_title": "Google Cloud Associate Cloud Engineer Exam Prep Course",
        "seo_description": "Prepare for the Google Cloud Associate Cloud Engineer exam with hands-on labs: gcloud, Compute Engine, GKE, Cloud Run, storage, databases, VPCs, IAM and monitoring.",
        "tools": ["Google Cloud", "gcloud CLI", "Compute Engine", "Google Kubernetes Engine", "Cloud Run", "Cloud Storage",
                  "Cloud SQL", "BigQuery", "Cloud Monitoring", "Cloud Logging", "Terraform", "Gemini Cloud Assist"],
    },
    "sections": S,
    "notes": [
        "Built from the official Associate Cloud Engineer exam guide (generator/inputs/exam-guides/google-cloud-associate-cloud-engineer.md, read 24 Dec 2026): setting up ~20%, planning and implementing ~30%, ensuring successful operation ~30%, access and security ~20%. Questions are scenario multiple choice: show the gcloud command group, the console path and the decision rule.",
        "Labs run in the learner's own project (free trial or a small budget) from Cloud Shell; each lab ends with clean-up. Organization-level steps (organization policies, Cloud Identity, Workforce Identity Federation) are taught but not required in labs: older personal accounts have no organization, and new free-trial accounts get a standalone organization the learner may not want to change.",
        "New shared lessons gcp-ace.01-.23 (course-neutral; registered in gcp-shared.md). Reused as written: gcp-core.* (CB38), gcp-start.*, gcp-iam.01, gcp-security.01, gcp-ops.04-.07, gcp-ai.07/.10, k8s-core.*, core-exam.*, and CB2/CB11 lessons. Course lessons are google-cloud-associate-cloud-engineer.NN.",
    ],
    "source": "planned in a Claude session from the official Associate Cloud Engineer exam guide; content written in Claude sessions",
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
