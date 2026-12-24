"""The planned outline of Azure AI Cloud Developer (AI-200) Exam Prep (wm-lms BLUEPRINT v74, CB37-02).

The course was AZ-204 (Developing Solutions for Microsoft Azure). AZ-204 and its certification are retired; AI-200
("Developing AI Cloud Solutions on Azure", Microsoft Certified: Azure AI Cloud Developer Associate) replaces it. The
slug stays so links and enrolments keep working.

Planned in a Claude session from the official study guide (generator/inputs/exam-guides/<slug>.md: page updated
30 Nov 2026, read 24 Dec 2026). The owner chose (22 Dec) to have the content written in Claude Code sessions, not by
the paid API. Run once to write courses/<slug>.yaml and the lesson and lab meta files (re-running keeps keys by title;
written work is never retitled):

    python3 generator/inputs/outlines/microsoft-certified-azure-developer-associate.py

Shared lessons (generator/inputs/azure-shared.md): this course writes the developer-depth lessons az-dev.01-.31,
course-neutral, for later Azure developer and AI courses to reuse, and lists existing az-core, az-admin, az-devops,
az-arch, k8s, core-ai, core-obs and core-exam lessons as written.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tools.curriculum.core import validate_outline  # noqa: E402
from tools.curriculum.library import save_outline  # noqa: E402

SLUG = "microsoft-certified-azure-developer-associate"

SHELL = "your own Azure subscription: the Azure portal and Azure Cloud Shell (Bash, with Python 3) in your browser"


def L(title, minutes, after, covers, show, exam, *, kind="course", ref=None, analogy=""):
    item = {"ref": ref, "kind": kind, "title": title, "minutes": minutes, "after": after, "covers": covers, "show": show, "exam": exam}
    if analogy:
        item["analogy"] = analogy
    return item


def N(ref, title, minutes, after, covers, show, exam, analogy=""):
    """A new shared az-dev lesson: written course-neutral so other Azure courses can reuse it."""
    return L(title, minutes, after, covers, show, exam, kind="new", ref=ref, analogy=analogy)


def R(ref, title=None, exam=()):
    """A shared library lesson reused as written: its title, length and brief are the library's; only the exam
    tags are this course's. It keeps its one existing video (which must name no course: wm-lms P10-41)."""
    meta = json.loads((ROOT / "lessons" / ref / "meta.json").read_text(encoding="utf-8"))
    if title:
        assert meta["title"] == title, (ref, meta["title"])
    brief = meta.get("brief") or {}
    item = {"ref": ref, "kind": "reuse", "title": meta["title"], "minutes": meta["minutes"],
            **{k: brief[k] for k in ("after", "covers", "show", "analogy") if k in brief}, "exam": list(exam)}
    item.setdefault("after", meta["title"])
    return item


def LAB(title, after_lesson, minutes, steps, done_when, cleanup, *, where=SHELL, ui="40%", env="cloudshell"):
    return {"title": title, "env": env, "where": where, "ui_share": ui, "minutes": minutes, "after_lesson": after_lesson,
            "steps": steps, "done_when": done_when, "cleanup": cleanup}


S = []

# ------------------------------------------------------------------------------------------------ 1
S.append({
    "title": "Start here: the AI-200 exam, Azure SDKs for Python and a lab subscription",
    "lessons": [
        L("The AI-200 exam: four skill areas, question types and how to pass", 6,
          "Explain how the Azure AI Cloud Developer Associate exam is delivered, scored and weighted, how it replaced AZ-204, and how the course maps to it.",
          ["AI-200 'Developing AI Cloud Solutions on Azure' earns Microsoft Certified: Azure AI Cloud Developer Associate; it replaces AZ-204, whose certification and renewal are retired",
           "who it is for: a back-end developer who builds AI solutions on Azure with Python, Azure SDKs, data services, messaging, containers and monitoring",
           "format: 120 minutes, proctored, about 40 to 60 questions; multiple choice, drag and drop, hot area, case studies and series you cannot go back to; may include interactive components",
           "scaled score 1 to 1,000 with 700 to pass; no penalty for a wrong answer, so answer every question",
           "the four skill areas and weights: containers 20-25%, AI solutions with Azure data services 25-30%, connect to and consume Azure services 20-25%, secure, monitor and troubleshoot 20-25%",
           "what is new against AZ-204: vector search in Cosmos DB, pgvector and RAG in PostgreSQL, Azure Managed Redis, KEDA, AKS manifests, OpenTelemetry; what left: Blob SDK, API Management, Event Hubs, MSAL and Microsoft Graph",
           "price depends on the country; retake after 24 hours; free yearly renewal online; Practice Assessment and exam sandbox",
           "how the sections, labs, quizzes and the two full practice exams map to the four skill areas"],
          "the four skill areas as a bar chart of weight ranges, then the course path with each section lighting up its area.", []),
        R("core-exam.01", "How certification exams work: formats, scoring and booking"),
        R("core-exam.02", "Reading an exam guide: domains, weights and objectives"),
        R("az-core.01", exam=["D1"]),
        R("az-core.28", exam=["D1", "D3"]),
        N("az-dev.01", "Azure SDKs for Python: client libraries, DefaultAzureCredential and retries", 7,
          "Connect Python code to any Azure service with the azure-* client libraries and Microsoft Entra credentials instead of keys.",
          ["the Azure SDK for Python: one package per service (azure-cosmos, azure-servicebus, azure-keyvault-secrets, azure-appconfiguration, azure-monitor-opentelemetry), installed with pip; management (azure-mgmt-*) vs data-plane libraries",
           "the client pattern: create a client with an endpoint and a credential, call methods, close it or use it as a context manager; sync and async (aio) clients",
           "azure-identity: DefaultAzureCredential tries environment variables, workload identity, managed identity, Azure CLI and developer tools in order; ManagedIdentityCredential for a user-assigned identity (client_id); why the same code runs on a laptop and in Azure",
           "keys and connection strings still exist but are the fallback; data-plane RBAC roles (for example Cosmos DB Built-in Data Contributor, Azure Service Bus Data Sender, Key Vault Secrets User) must be assigned to the identity",
           "retries and timeouts: the SDKs retry transient errors (429, 503) with exponential back-off; retry_total and timeouts are configurable; respect Retry-After",
           "errors: azure.core.exceptions such as ResourceNotFoundError and HttpResponseError; logging with the azure logger",
           "third-party SDKs used with Azure services: psycopg for PostgreSQL, redis-py for Azure Managed Redis, with Entra tokens"],
          "a laptop and a container app both calling one service: DefaultAzureCredential's chain lighting up Azure CLI on the laptop and managed identity in Azure; then a short Python client snippet.",
          ["D3", "D4"],
          analogy="DefaultAzureCredential is a key ring that tries each key in turn until one opens the door."),
    ],
    "labs": [
        LAB("Lab: Prepare your lab subscription and call Azure from Python", 6, 15,
            ["Sign in to the Azure portal with an account that owns a personal or sandbox subscription (never a production subscription).",
             "Create a monthly budget of a small amount (for example US$10) on the subscription with email alerts at 50%, 80% and 100% of actual cost.",
             "Open Azure Cloud Shell in Bash and run python3 --version and az account show --output table.",
             "Create the lab resource group: az group create --name rg-ai200-labs --location eastus.",
             "Create a virtual environment (python3 -m venv ~/ai200 && source ~/ai200/bin/activate) and install azure-identity and azure-mgmt-resource with pip.",
             "Write list_groups.py that uses DefaultAzureCredential and ResourceManagementClient to print the names of the resource groups in your subscription, and run it."],
            "The budget shows three alerts and list_groups.py prints rg-ai200-labs among your resource groups.",
            "Keep the budget, the virtual environment and the empty resource group for the next labs; an empty resource group costs nothing."),
    ],
    "quiz": {"focus": [
        "The passing score and length of AI-200",
        "Which skill area carries the most weight",
        "Which exam AI-200 replaced",
        "Why to answer every question",
        "The order DefaultAzureCredential tries credentials in",
        "When to use ManagedIdentityCredential with a client_id",
        "Why a data-plane RBAC role is needed after switching from keys",
        "How the Azure SDKs handle a 429 response",
        "Management libraries vs data-plane client libraries",
        "Why a budget alert does not stop spending",
    ]},
})

# ------------------------------------------------------------------------------------------------ 2
S.append({
    "title": "Container images and Azure Container Registry",
    "lessons": [
        R("k8s-dev.02", exam=["D1"]),
        R("az-admin.25", exam=["D1"]),
        N("az-dev.02", "ACR Tasks: quick builds, quick runs, automatic triggers and multi-step tasks", 7,
          "Build and run container images in Azure with ACR Tasks, and rebuild them automatically when source or base images change.",
          ["quick task: az acr build uploads the build context and Dockerfile, builds in Azure and pushes; --platform, --file, build arguments; no local Docker needed",
           "quick run: az acr run --cmd to run a command in a container from the registry",
           "triggered tasks with az acr task create: source code commit and pull request triggers (with a GitHub token), base image update triggers, and timer (cron) triggers",
           "base image update triggers: the task tracks the base image in the same or another registry and rebuilds when it changes (patching OS and runtime)",
           "multi-step tasks: an acr-task.yaml file with build, push and cmd steps, run with az acr run -f or a task; {{.Run.ID}} as a unique tag",
           "task identity: a system or user-assigned managed identity to reach another registry or Key Vault; az acr task logs and az acr task list-runs",
           "agent pools and network-restricted registries in brief; check the current documentation for limits (ACR Tasks may be unavailable on some free and trial subscriptions)"],
          "a timeline: commit pushed, base image patched and a nightly timer each starting a task that builds and pushes a new tag; then a short acr-task.yaml.",
          ["D1"]),
        N("az-dev.03", "Versioning container images: tags, digests, immutable tags, import and purge", 6,
          "Version and manage images in Azure Container Registry so deployments are repeatable and the registry stays clean.",
          ["stable tags (web:1, latest) move; unique tags (web:1.4.2, web:build-123, a git SHA) never should; deploy unique tags",
           "digests (sha256:...) identify one exact manifest; pull by digest for a guaranteed image; az acr repository show-manifests",
           "locking: az acr repository update --write-enabled false makes a tag or image immutable; --delete-enabled false prevents deletion",
           "importing images from Docker Hub or another registry with az acr import (no local Docker, avoids rate limits)",
           "deleting by tag vs by manifest; untagged manifests still use storage; acr purge in a scheduled task with --ago and --untagged; retention policy for untagged manifests on Premium",
           "multi-architecture images and OCI artifacts such as Helm charts in the same registry"],
          "a tag pointing at one digest, then moving to a new digest while a unique tag and a digest stay fixed; then a purge task removing old untagged manifests.",
          ["D1"]),
    ],
    "labs": [
        LAB("Lab: Build, tag and lock an image with ACR Tasks", 4, 20,
            ["In Cloud Shell create a Basic registry with a unique name in rg-ai200-labs (az acr create --sku Basic).",
             "Make a folder with a three-line Python web app (Flask or http.server) and a Dockerfile based on a slim Python image.",
             "Build it in Azure with az acr build --registry <name> --image hello:v1 . and watch the streamed log.",
             "Build again with --image hello:{{.Run.ID}} and list the tags and digests with az acr repository show-tags and show-manifests.",
             "Lock hello:v1 with az acr repository update --image hello:v1 --write-enabled false, then try to build hello:v1 again and read the error.",
             "Import a public image with az acr import --source mcr.microsoft.com/k8se/quickstart:latest --image quickstart:latest."],
            "The registry holds hello:v1 (locked), a run-ID tag and quickstart:latest, and rebuilding hello:v1 is refused.",
            "Keep the registry for the next labs (Basic costs a few cents a day); you'll delete the resource group at the end of the course labs."),
    ],
    "quiz": {"focus": [
        "What az acr build does without local Docker",
        "Which trigger rebuilds an image when its base image is patched",
        "What a multi-step task file contains",
        "Stable tags vs unique tags for deployments",
        "Pulling by digest",
        "Making an image immutable",
        "Importing an image from Docker Hub",
        "What happens to untagged manifests",
        "acr purge in a scheduled task",
        "Which role lets a pipeline push images",
    ]},
})

# ------------------------------------------------------------------------------------------------ 3
S.append({
    "title": "Containers on Azure App Service",
    "lessons": [
        R("az-admin.28", exam=["D1"]),
        N("az-dev.04", "Deploying a container to Azure App Service: image pull, app settings and secrets", 7,
          "Run a container image on App Service, pull it with a managed identity and supply environment variables and secrets the safe way.",
          ["Web App for Containers: Linux App Service plan, image from Azure Container Registry, Docker Hub or another registry; WEBSITES_PORT when the container listens on a port other than 80 or 8080",
           "pulling from ACR with a managed identity: acrUseManagedIdentityCreds and the AcrPull role, instead of the registry admin user",
           "app settings become environment variables in the container; connection strings; slot settings that stay with a deployment slot",
           "secrets: Key Vault references (@Microsoft.KeyVault(SecretUri=...)) resolved by the app's managed identity with Key Vault Secrets User; no secret in the image or the repository",
           "continuous deployment: webhook from ACR or a pipeline that updates the image tag; az webapp config container set",
           "sidecar containers on Linux App Service (for example an OpenTelemetry collector) in brief",
           "troubleshooting: container logs (az webapp log tail, log stream), the Kudu/SCM site, startup timeout WEBSITES_CONTAINER_START_TIME_LIMIT"],
          "an App Service app pulling an image from ACR with a managed identity, app settings flowing into the container as environment variables and a Key Vault reference resolving to a secret.",
          ["D1", "D4"]),
        R("az-admin.29", exam=["D1"]),
    ],
    "labs": [
        LAB("Lab: Run your image on App Service with a managed identity and app settings", 2, 25,
            ["Create a Linux App Service plan on the B1 tier in rg-ai200-labs.",
             "Create a web app from your registry's hello:v1 image, with a system-assigned managed identity.",
             "Give the identity AcrPull on the registry and set acrUseManagedIdentityCreds to true; set WEBSITES_PORT if your app listens on another port.",
             "Add an app setting GREETING=Hello from App Service, restart, and change the app to print it; rebuild as hello:v2 and point the web app at it.",
             "Open the site URL and tail the logs with az webapp log tail."],
            "The site shows the greeting from the app setting, served by hello:v2 pulled with the managed identity.",
            "Delete the web app and the App Service plan (B1 is billed by the hour): az appservice plan delete."),
    ],
    "quiz": {"focus": [
        "Which plan Web App for Containers needs",
        "What WEBSITES_PORT is for",
        "Pulling from ACR without the admin user",
        "How app settings reach a container",
        "What a slot setting does",
        "Key Vault reference syntax and the role it needs",
        "Updating the image a web app runs",
        "Where to read container start-up errors",
        "Deployment slots and swap",
        "Scale up vs scale out",
    ]},
})

# ------------------------------------------------------------------------------------------------ 4
S.append({
    "title": "Azure Container Apps: revisions and KEDA scaling",
    "lessons": [
        R("az-admin.27", exam=["D1"]),
        N("az-dev.05", "Container Apps in practice: environments, revisions, traffic splitting and secrets", 7,
          "Deploy and update an app on Azure Container Apps, manage revisions and traffic, and supply configuration and secrets.",
          ["environments: the secure boundary with its own virtual network and Log Analytics workspace; workload profiles (Consumption and Dedicated)",
           "az containerapp create and up; image from ACR with a managed identity (--registry-identity)",
           "revisions are immutable snapshots of the template; revision-scope changes (image, env, scale) create a new revision; application-scope changes (ingress, secrets) don't",
           "single vs multiple revision mode; traffic splitting by weight and revision labels for blue-green and canary",
           "environment variables, secrets stored in the app or as Key Vault references (secretref:), and mounting secrets as volumes",
           "Dapr in brief; jobs (manual, scheduled, event-driven) for run-to-completion work"],
          "two revisions of one container app side by side with an 80/20 traffic split, then a label pointing at the new revision for testing.",
          ["D1"]),
        N("az-dev.06", "Event-driven scaling with KEDA in Azure Container Apps", 7,
          "Scale a container app on events with KEDA scale rules, including to zero, and authenticate the scaler with a managed identity.",
          ["the scale model: min and max replicas, scale to zero, polling interval and cool-down; replicas vs revisions",
           "built-in rules: HTTP (concurrent requests), TCP, CPU and memory (no scale to zero on CPU or memory)",
           "custom KEDA scalers: any ScaledObject scaler by type and metadata, for example azure-servicebus (queueName, messageCount), azure-queue, redis, postgresql",
           "authentication for scalers: secrets (connection strings) or a managed identity (--scale-rule-identity) where supported",
           "az containerapp update --scale-rule-name --scale-rule-type --scale-rule-metadata --min-replicas 0 --max-replicas 10",
           "watching scaling: replica count, system logs (ContainerAppSystemLogs) and the revision's replicas list"],
          "a Service Bus queue filling with messages, KEDA reading its length and the replica count stepping from zero up to five and back down.",
          ["D1", "D3"],
          analogy="KEDA is a shift manager who watches the queue at the counter and calls in more staff when it grows."),
    ],
    "labs": [
        LAB("Lab: Deploy a container app, split traffic between revisions and scale on HTTP", 3, 25,
            ["Create a Container Apps environment in rg-ai200-labs (Consumption profile).",
             "Create a container app from mcr.microsoft.com/k8se/quickstart:latest with external ingress on port 80, min replicas 0 and max 3.",
             "Switch to multiple revision mode, deploy a new revision with an environment variable change and a revision suffix, and split traffic 50/50.",
             "Add an HTTP scale rule with concurrent requests 10 and send a burst of requests with a short loop of curl calls.",
             "List the revisions and replicas with az containerapp revision list and az containerapp replica list."],
            "Two active revisions share traffic and the replica count rose under load and returns to zero when idle.",
            "Delete the container app and the environment (az containerapp env delete) to stop the Log Analytics charges."),
    ],
    "quiz": {"focus": [
        "What creates a new revision",
        "Single vs multiple revision mode",
        "Traffic splitting and revision labels",
        "Container Apps secrets and secretref",
        "Pulling from ACR with a managed identity",
        "Scale rules that allow scale to zero",
        "A KEDA azure-servicebus rule's metadata",
        "Authenticating a scale rule with a managed identity",
        "Min and max replicas",
        "Container Apps jobs vs apps",
    ]},
})

# ------------------------------------------------------------------------------------------------ 5
S.append({
    "title": "Azure Kubernetes Service with manifest files",
    "lessons": [
        R("k8s-core.04", exam=["D1"]),
        N("az-dev.07", "Deploying to AKS with manifest files: clusters, ACR integration and kubectl apply", 7,
          "Create an AKS cluster that pulls from Azure Container Registry and deploy and update an application with Kubernetes manifests.",
          ["AKS: Azure runs the control plane; Free, Standard and Premium tiers; node pools (system and user); AKS Automatic in brief",
           "az aks create with --attach-acr (gives the kubelet identity AcrPull); az aks get-credentials; kubectl",
           "a Deployment and a Service manifest for a container from ACR; LoadBalancer Service for a public IP; namespaces",
           "configuration: ConfigMaps and Secrets as environment variables; the Azure Key Vault provider for the Secrets Store CSI Driver and workload identity in brief",
           "kubectl apply -f, rollout status, rollout undo; changing the image tag in the manifest to update; kubectl diff",
           "requests and limits, readiness and liveness probes; the cluster autoscaler and KEDA add-on in brief"],
          "a manifest file applied to an AKS cluster: a Deployment of three Pods pulling from ACR, a LoadBalancer Service with a public IP, then a rolling update to a new tag.",
          ["D1"]),
        N("az-dev.08", "Troubleshooting AKS and Container Apps: logs, events and end-to-end connectivity", 7,
          "Find why a containerized app on AKS or Container Apps is failing by reading logs, events and metrics and testing connectivity end to end.",
          ["AKS: kubectl get pods, describe (events), logs (--previous), get events --sort-by; ImagePullBackOff (AcrPull, tag), CrashLoopBackOff, Pending (resources)",
           "Container insights and Azure Monitor managed service for Prometheus; ContainerLogV2 and KubeEvents tables in Log Analytics",
           "Container Apps: log stream, az containerapp logs show (console and system), ContainerAppConsoleLogs_CL / ContainerAppConsoleLogs and ContainerAppSystemLogs tables; revision provisioning and running status; az containerapp exec",
           "end-to-end connectivity: ingress enabled and target port, Service selector and endpoints, DNS inside the cluster, network policies and NSGs, private endpoints to data services",
           "testing from inside: kubectl run a debug Pod with curl or nslookup; kubectl port-forward; Container Apps console",
           "a step-by-step checklist from the client to the Pod and from the Pod to the database"],
          "a request travelling from a client through ingress, Service and Pod to a database, with a checkpoint at each hop showing the command that tests it.",
          ["D1", "D4"]),
        R("k8s-core.32", exam=["D1"]),
    ],
    "labs": [
        LAB("Lab: Deploy and update an app on AKS from manifest files", 2, 30,
            ["Create an AKS cluster on the Free tier with one Standard_B2s node and --attach-acr <your registry> in rg-ai200-labs (takes about 5 minutes).",
             "Run az aks get-credentials and kubectl get nodes.",
             "Write app.yaml with a Deployment (2 replicas of <registry>.azurecr.io/hello:v2, readiness probe) and a LoadBalancer Service; kubectl apply -f app.yaml.",
             "Wait for the external IP with kubectl get service --watch and open it.",
             "Change the image to a tag that doesn't exist, apply, and find the ImagePullBackOff with kubectl describe pod and kubectl get events; then kubectl rollout undo."],
            "The app answers on the Service's public IP, and you found and undid the failed rollout.",
            "Delete the cluster now (az aks delete --yes --no-wait): a running node is billed by the hour."),
    ],
    "quiz": {"focus": [
        "What --attach-acr does",
        "Which manifest object gives a public IP",
        "kubectl apply vs create",
        "Rolling back a deployment",
        "Reading the cause of ImagePullBackOff",
        "Where container logs go in Log Analytics",
        "Container Apps console vs system logs",
        "Testing DNS from inside a cluster",
        "A Pending Pod",
        "A Service with no endpoints",
    ]},
})

# ------------------------------------------------------------------------------------------------ 6
S.append({
    "title": "Azure Cosmos DB for NoSQL from code",
    "lessons": [
        N("az-dev.09", "Azure Cosmos DB for NoSQL with the Python SDK: accounts, containers, items and queries", 7,
          "Connect to Azure Cosmos DB for NoSQL from Python and create, read, update and query items efficiently.",
          ["resource model: account, database, container, item; partition key chosen at container creation; logical and physical partitions",
           "CosmosClient with DefaultAzureCredential and the Cosmos DB Built-in Data Contributor data-plane role (control plane can't create items); keys as fallback",
           "create_item, upsert_item, read_item (point read by id and partition key: the cheapest operation), replace_item, patch_item, delete_item",
           "query_items with parameters (@name), SELECT ... FROM c WHERE c.category = @cat; single-partition vs cross-partition queries (enable_cross_partition_query); pagination with continuation tokens",
           "optimistic concurrency with the _etag and if-match; TTL on items; system properties (_ts, _etag)",
           "transactional batch within one logical partition; bulk in brief",
           "capacity modes: provisioned throughput (manual or autoscale) vs serverless; the free tier"],
          "the resource hierarchy from account to item, then a point read going straight to one partition while a cross-partition query fans out to all of them.",
          ["D2"]),
        N("az-dev.10", "Request units, indexing policies and consistency levels in Azure Cosmos DB", 7,
          "Cut RU consumption and query latency with the right indexing policy, query shape and consistency level.",
          ["request units: every operation costs RUs (a 1 KB point read is 1 RU); the x-ms-request-charge header and response headers in the SDK; 429 rate limiting and retry-after",
           "the default indexing policy indexes every path; excluding paths you never filter on cuts write RUs; included and excluded paths, /* and /?",
           "composite indexes for ORDER BY on several properties and for filters plus ORDER BY; range vs spatial indexes; consistent vs none indexing mode",
           "query tuning: filter on the partition key, project only needed properties, avoid cross-partition fan-out, use query metrics and index metrics",
           "the five consistency levels: strong, bounded staleness, session (default), consistent prefix, eventual; latency, availability and RU trade-offs; reads at strong and bounded staleness cost twice the RUs",
           "overriding consistency per client or request to a weaker level; session tokens for read-your-writes across clients"],
          "an RU meter beside a query as the indexing policy changes, then the five consistency levels on a slider from strong to eventual with latency and cost rising the other way.",
          ["D2"],
          analogy="Request units are the fare a query pays; a good index is the express lane."),
        R("core-ai.07", exam=["D2"]),
    ],
    "labs": [],
    "quiz": {"focus": [
        "The cheapest Cosmos DB read",
        "The data-plane role for item operations",
        "Parameterised queries",
        "Cross-partition queries",
        "Optimistic concurrency with _etag",
        "Excluding paths from indexing",
        "Composite indexes for ORDER BY",
        "Reading the request charge",
        "The default consistency level",
        "Which consistency levels double read RUs",
    ]},
})

# ------------------------------------------------------------------------------------------------ 7
S.append({
    "title": "Vector search and the change feed in Azure Cosmos DB",
    "lessons": [
        N("az-dev.11", "Vector search in Azure Cosmos DB for NoSQL: vector policies, indexes and VectorDistance", 7,
          "Store embeddings in Cosmos DB for NoSQL and run vector similarity search for semantic retrieval.",
          ["enable the vector search capability on the account; the container vector embedding policy: path, dataType (float32, int8, uint8), dimensions, distanceFunction (cosine, dotproduct, euclidean)",
           "vector indexes in the indexing policy: flat (up to 505 dimensions), quantizedFlat and diskANN (larger dimensions, approximate, lower RU and latency); exclude the vector path from the regular index",
           "storing embeddings: get the vector from an embeddings model (for example text-embedding-3-small in Microsoft Foundry) and save it as an array property next to the text and metadata",
           "querying: SELECT TOP 5 c.text, VectorDistance(c.embedding, @q) AS score FROM c ORDER BY VectorDistance(c.embedding, @q); TOP is required",
           "filters with WHERE to narrow results (category, tenant), hybrid search with full-text search and RRF in brief",
           "the dimensions and distance function must match the embedding model; policies are set when the container is created",
           "where Cosmos DB fits in a RAG app: the operational data and its vectors in one place"],
          "documents flowing through an embeddings model into vectors stored beside each item, then a question's vector finding its nearest neighbours by cosine distance.",
          ["D2"]),
        N("az-dev.12", "The Azure Cosmos DB change feed and the change feed processor", 6,
          "React to new and updated items in Cosmos DB with the change feed, for example to create embeddings or sync data.",
          ["the change feed: a persistent, ordered (per partition key) log of inserts and updates; deletes aren't included in latest-version mode (use a soft-delete flag with TTL); all versions and deletes mode in brief",
           "ways to read it: Azure Functions Cosmos DB trigger, the change feed processor (.NET and Java SDKs), the pull model (Python and others) with continuation tokens",
           "the change feed processor: monitored container, lease container, a host name per instance, and a delegate that handles batches; leases spread partitions across instances",
           "start points: now, the beginning, or a point in time; at-least-once delivery, so handlers must be idempotent",
           "typical uses: generate embeddings for new documents, update a cache, write to a search index, trigger downstream events",
           "the Functions trigger: leases container (CreateLeaseContainerIfNotExists), connection settings with a managed identity"],
          "items being written to a container, the change feed log beside it, and two processor instances sharing partitions through the lease container.",
          ["D2", "D3"]),
    ],
    "labs": [
        LAB("Lab: Store embeddings and run a vector search in Cosmos DB from Python", 1, 30,
            ["Create a serverless Azure Cosmos DB for NoSQL account in rg-ai200-labs and enable the vector search feature (az cosmosdb update --capabilities EnableNoSQLVectorSearch).",
             "Assign yourself Cosmos DB Built-in Data Contributor on the account with az cosmosdb sql role assignment create.",
             "In Cloud Shell install azure-cosmos and azure-identity, and create a database and a container with partition key /category, a vector embedding policy (path /embedding, float32, 3 dimensions, cosine) and a flat vector index.",
             "Insert six small items with hand-made three-number embeddings (so no model is needed) and read one back with read_item.",
             "Run a VectorDistance query with TOP 3 for a query vector, then the same query with a WHERE filter on category, and print each request charge."],
            "The query returns the three nearest items with their scores, the filtered query returns only matching categories, and you can see each RU charge.",
            "Delete the Cosmos DB account (serverless bills only for use and storage, but remove it when done)."),
    ],
    "quiz": {"focus": [
        "What a container vector embedding policy holds",
        "flat vs quantizedFlat vs diskANN",
        "Why TOP is needed with VectorDistance",
        "Matching dimensions to the embedding model",
        "Filtering a vector search",
        "What the change feed contains and leaves out",
        "The lease container's job",
        "Idempotent change feed handlers",
        "Reading the change feed from Python",
        "Generating embeddings from the change feed",
    ]},
})

# ------------------------------------------------------------------------------------------------ 8
S.append({
    "title": "Azure Database for PostgreSQL and pgvector",
    "lessons": [
        N("az-dev.13", "Connecting to Azure Database for PostgreSQL flexible server from Python", 7,
          "Connect to PostgreSQL flexible server from Python with Microsoft Entra authentication and run safe, parameterised queries.",
          ["flexible server: compute tiers (Burstable, General Purpose, Memory Optimized), public access with firewall rules vs private access in a virtual network or private endpoint; single server is retired",
           "psycopg (psycopg 3) or psycopg2: host <server>.postgres.database.azure.com, port 5432, sslmode=require, database and user",
           "Microsoft Entra authentication: an Entra admin, a database role mapped to a managed identity (pgaadauth_create_principal), and an access token from DefaultAzureCredential for scope https://ossrdbms-aad.database.windows.net/.default used as the password; refresh before it expires",
           "password authentication as fallback; never build SQL with string formatting: use parameters (%s) to avoid SQL injection",
           "transactions, autocommit, executemany and COPY for bulk loads; server-side cursors for large results",
           "allow-listing extensions (azure.extensions) before CREATE EXTENSION, for example vector"],
          "a Python app getting an Entra token from DefaultAzureCredential and using it as the password over TLS to the flexible server.",
          ["D2"]),
        N("az-dev.14", "Modelling PostgreSQL schemas for AI workloads: tables, data types and indexes", 7,
          "Design tables, data types and indexes for an AI application's documents, chunks, metadata and embeddings in PostgreSQL.",
          ["a documents-and-chunks schema: documents (id, title, source, created_at) and chunks (id, document_id foreign key, chunk_index, content, embedding, metadata)",
           "data types: bigint identity or uuid keys, text vs varchar, timestamptz, jsonb for flexible metadata, arrays, vector(n) from pgvector with n matching the model's dimensions; halfvec to halve storage",
           "constraints: primary keys, foreign keys with ON DELETE CASCADE, NOT NULL, CHECK",
           "B-tree indexes for equality and ranges, GIN indexes for jsonb containment and full-text search (tsvector), partial and composite indexes; reading EXPLAIN ANALYZE",
           "normalisation vs denormalising metadata onto chunks for filtered retrieval",
           "partitioning large tables (by tenant or date) in brief"],
          "the two tables with their columns and types, arrows for the foreign key, and markers showing which column each index serves.",
          ["D2"]),
        N("az-dev.15", "pgvector indexes: HNSW, IVFFlat, DiskANN and cutting query latency", 7,
          "Choose and tune vector indexes in PostgreSQL to make similarity search fast without wasting compute.",
          ["CREATE EXTENSION vector; distance operators: <-> (L2), <=> (cosine), <#> (negative inner product); ORDER BY embedding <=> $1 LIMIT k",
           "without an index the search is exact but scans every row; approximate indexes trade a little recall for big speed",
           "HNSW (m, ef_construction; hnsw.ef_search at query time): best recall and speed, slower to build, more memory; IVFFlat (lists; ivfflat.probes): faster to build, build after data is loaded",
           "DiskANN on Azure (the pg_diskann extension): graph index kept mostly on disk, good for large sets and memory limits",
           "the operator class must match the query's distance (vector_cosine_ops with <=>); halfvec and binary quantization to reduce memory and compute",
           "measuring: EXPLAIN ANALYZE to see Index Scan vs Seq Scan, recall checks against exact search, maintenance_work_mem and parallel workers for faster builds"],
          "a table of embeddings searched first by a full scan, then through an HNSW graph hopping toward the nearest neighbours, with latency figures dropping.",
          ["D2"]),
        N("az-dev.16", "Sizing PostgreSQL flexible server for vector workloads: compute, memory and storage", 6,
          "Choose compute, memory and storage settings for a PostgreSQL server that runs vector search well.",
          ["vector indexes perform best when they fit in memory: estimate size from rows x dimensions x bytes plus graph overhead; Memory Optimized tiers for large indexes",
           "compute tiers: Burstable for development, General Purpose for most production, Memory Optimized for large indexes; scaling compute needs a restart",
           "server parameters: shared_buffers, work_mem, maintenance_work_mem (index builds), max_parallel_maintenance_workers, max_connections",
           "storage: Premium SSD with size-linked IOPS, storage autogrow, Premium SSD v2 for independent IOPS and throughput; storage can grow but not shrink",
           "read replicas to offload search queries; high availability (zone-redundant) in brief",
           "watching it: CPU, memory, IOPS, connections metrics and Query Store / pg_stat_statements"],
          "three servers (Burstable, General Purpose, Memory Optimized) with an index-size gauge showing when the index spills out of memory and latency jumps.",
          ["D2"]),
        R("core-ai.08", exam=["D2"]),
        N("az-dev.17", "RAG with PostgreSQL: semantic retrieval with metadata filters", 7,
          "Build the retrieval step of a RAG application on PostgreSQL, combining vector similarity with metadata filters.",
          ["the flow: chunk documents, embed each chunk, store with metadata; at question time embed the question, retrieve top k, put the chunks in the prompt, generate the answer with citations",
           "SQL: SELECT content, metadata FROM chunks WHERE metadata @> '{\"product\": \"x\"}' AND tenant_id = $2 ORDER BY embedding <=> $1 LIMIT 5",
           "filters and approximate indexes: post-filtering can return fewer than k rows; hnsw.iterative_scan in pgvector 0.8, partial indexes or partitioning per tenant",
           "hybrid search: full-text search (tsvector, ts_rank) combined with vector results using reciprocal rank fusion",
           "the azure_ai extension in brief: calling Azure OpenAI embeddings from SQL (azure_openai.create_embeddings) to embed in the database",
           "security: per-tenant filters on every query, row-level security in brief; keep the prompt to retrieved text only"],
          "a question entering, being embedded, a filtered vector query returning five chunks, and those chunks going into the prompt for the model's grounded answer.",
          ["D2"]),
        N("az-dev.18", "Connection optimization for PostgreSQL: pooling, PgBouncer and latency", 6,
          "Raise throughput and cut latency for PostgreSQL clients with connection pooling and good connection habits.",
          ["each PostgreSQL connection is a process with memory: opening one per request is slow (TLS handshake, authentication) and max_connections is limited",
           "application-side pooling: psycopg_pool ConnectionPool with min_size and max_size; reuse connections; return them promptly",
           "built-in PgBouncer on flexible server: enable it, connect on port 6432, transaction pooling mode, default_pool_size; prepared statements and session features in transaction mode",
           "latency: put the app in the same region (and zone) as the server, private networking, accelerated networking; batch queries; avoid chatty N+1 patterns",
           "resilience: retry transient errors with back-off; refresh Entra tokens for new connections; idle connection timeouts",
           "monitoring active connections and waits (pg_stat_activity, metrics)"],
          "many app instances each opening connections that overwhelm the server, then the same instances sharing a small pool through PgBouncer.",
          ["D2"],
          analogy="A connection pool is a taxi rank: cars wait ready instead of being built for every trip."),
    ],
    "labs": [
        LAB("Lab: Store embeddings in PostgreSQL with pgvector and query them with a filter", 4, 35,
            ["Create a PostgreSQL flexible server on Burstable B1ms with public access limited to your Cloud Shell IP in rg-ai200-labs, and allow-list the vector extension (az postgres flexible-server parameter set --name azure.extensions --value vector).",
             "Connect with psql and run CREATE EXTENSION vector; create a chunks table with content text, category text and embedding vector(3).",
             "Insert eight rows with hand-made three-number embeddings and two categories.",
             "Create an HNSW index with vector_cosine_ops and run SELECT ... ORDER BY embedding <=> '[...]' LIMIT 3, with and without WHERE category = 'x'.",
             "Run EXPLAIN ANALYZE on the query and note whether the index was used (on a tiny table the planner may prefer a scan: SET enable_seqscan = off to see the index plan).",
             "From Python with psycopg, run the same query with parameters."],
            "Both queries return the three nearest rows (the filtered one only from its category), and you saw an index scan in the plan.",
            "Delete the PostgreSQL server (az postgres flexible-server delete --yes): it's billed by the hour while it exists."),
    ],
    "quiz": {"focus": [
        "Entra authentication to PostgreSQL from Python",
        "Allow-listing an extension",
        "Choosing a data type for embeddings and metadata",
        "The cosine distance operator in pgvector",
        "HNSW vs IVFFlat",
        "Matching the operator class to the query",
        "Why a filtered approximate search can return fewer rows",
        "Sizing memory for vector indexes",
        "The built-in PgBouncer port and mode",
        "Why open-per-request connections are slow",
    ]},
})

# ------------------------------------------------------------------------------------------------ 9
S.append({
    "title": "Azure Managed Redis for caching and vector search",
    "lessons": [
        N("az-dev.19", "Azure Managed Redis: caching patterns, expiration and invalidation", 7,
          "Use Azure Managed Redis from Python to cache data with the right expiry and invalidation strategy.",
          ["Azure Managed Redis replaces Azure Cache for Redis (Basic, Standard and Premium retire 30 Sep 2028; Enterprise tiers 31 Mar 2027); tiers: Memory Optimized, Balanced, Compute Optimized, Flash Optimized; clustering policy",
           "connecting with redis-py over TLS on port 10000; Microsoft Entra authentication (redis-entraid credential provider) or access keys",
           "cache-aside: read the cache, on a miss read the database and SET with an expiry; write-through and write-behind in brief",
           "expiration: SET key value EX seconds, EXPIRE, TTL; eviction policies when memory is full (volatile-lru, allkeys-lru, noeviction)",
           "invalidation: delete or overwrite on update, versioned keys, short TTLs, pub/sub or the change feed to invalidate across instances; avoiding a stampede with locks or jittered TTLs",
           "data structures: strings, hashes, lists, sets, sorted sets; JSON with the RedisJSON module",
           "session state, rate limiting and caching LLM responses as uses"],
          "an app asking Redis first, a miss going to the database and filling the cache with a TTL, then an update invalidating the key.",
          ["D2"]),
        N("az-dev.20", "Vector similarity search in Azure Managed Redis: indexes and semantic caching", 6,
          "Create a vector index in Azure Managed Redis with the RediSearch module and use it for similarity search and semantic caching.",
          ["modules: RediSearch must be enabled when the cache is created (with the Enterprise clustering policy); RedisJSON for JSON documents",
           "FT.CREATE with a schema: TEXT, TAG and NUMERIC fields plus a VECTOR field with FLAT or HNSW, TYPE FLOAT32, DIM and DISTANCE_METRIC (COSINE, L2, IP)",
           "storing vectors as hash fields (bytes) or JSON arrays; KNN queries: FT.SEARCH idx '(@category:{docs})=>[KNN 5 @embedding $vec AS score]' PARAMS 2 vec <bytes> DIALECT 2",
           "semantic caching: embed the prompt, look for a cached answer within a distance threshold, return it instead of calling the model; TTLs on cache entries",
           "redis-py's search commands and the RedisVL library in brief",
           "when to use Redis vectors (low-latency cache, short-lived data) vs Cosmos DB or PostgreSQL (system of record)"],
          "two similar prompts landing close together in vector space, the second hitting the semantic cache and skipping the model call.",
          ["D2"]),
    ],
    "labs": [],
    "quiz": {"focus": [
        "What replaces Azure Cache for Redis",
        "The cache-aside pattern",
        "Setting a key with an expiry",
        "Eviction policies",
        "Invalidation strategies",
        "Avoiding a cache stampede",
        "Enabling RediSearch",
        "The parts of a VECTOR field definition",
        "A KNN query with a filter",
        "How semantic caching saves model calls",
    ]},
})

# ------------------------------------------------------------------------------------------------ 10
S.append({
    "title": "Messaging with Azure Service Bus",
    "lessons": [
        R("az-arch.05", exam=["D3"]),
        N("az-dev.21", "Azure Service Bus queues from Python: sending, receiving, peek-lock and settlement", 7,
          "Queue back-end work with Azure Service Bus and process messages reliably from Python.",
          ["namespace, queues and tiers (Basic: queues only; Standard: topics; Premium: isolation, larger messages, private endpoints)",
           "ServiceBusClient with the fully qualified namespace and DefaultAzureCredential; Azure Service Bus Data Sender and Data Receiver roles",
           "sending: ServiceBusMessage with body, application_properties, subject, message_id, session_id, time_to_live, scheduled_enqueue_time; batches",
           "receive modes: peek-lock (complete, abandon, defer, dead-letter) vs receive-and-delete; lock duration and renewing locks (AutoLockRenewer) for long work",
           "max delivery count; duplicate detection with message_id; sessions for ordered, grouped processing (FIFO per session)",
           "competing consumers and idempotent handlers"],
          "a producer sending messages to a queue, two workers each peek-locking one, one completing and one abandoning so the message returns for another try.",
          ["D3"]),
        N("az-dev.22", "Service Bus topics, subscriptions, filters and dead-letter queues", 7,
          "Fan messages out with topics and filtered subscriptions, and find and handle messages in dead-letter queues.",
          ["topics and subscriptions: each subscription gets its own copy; up to 2,000 subscriptions per topic (Standard)",
           "rules and filters: SQL filters on application properties, correlation filters (cheaper, exact matches), the default TrueFilter; actions that modify properties",
           "dead-letter queues: every queue and subscription has one (path /$deadletterqueue); reasons: MaxDeliveryCountExceeded, TTLExpiredException (if dead-lettering on expiry is enabled), filter evaluation errors, explicit dead_letter_message with a reason",
           "reading and repairing: get_queue_receiver(sub_queue=ServiceBusSubQueue.DEAD_LETTER), DeadLetterReason and DeadLetterErrorDescription, resubmit after a fix",
           "auto-forwarding between entities; forward dead-lettered messages to a central queue",
           "monitoring: active, dead-lettered and scheduled message counts in metrics"],
          "an order topic with three subscriptions, each with a filter taking only its orders, and a poison message falling into a subscription's dead-letter queue after max delivery count.",
          ["D3"]),
    ],
    "labs": [
        LAB("Lab: Send, receive and dead-letter Service Bus messages from Python", 3, 25,
            ["Create a Standard Service Bus namespace in rg-ai200-labs, a queue jobs (max delivery count 3) and a topic orders with subscriptions eu (SQL filter region = 'eu') and all.",
             "Assign yourself Azure Service Bus Data Owner on the namespace.",
             "In Cloud Shell install azure-servicebus and azure-identity; write send.py that sends five messages to jobs and three to orders with an application property region.",
             "Write receive.py that receives from jobs in peek-lock mode, completes good messages and abandons one marked bad until it is dead-lettered.",
             "Read the dead-letter queue and print each message's DeadLetterReason; check that eu received only the eu orders."],
            "The bad message is in the jobs dead-letter queue with MaxDeliveryCountExceeded, and the eu subscription holds only eu orders.",
            "Delete the Service Bus namespace (Standard has a base charge)."),
    ],
    "quiz": {"focus": [
        "Which tier is needed for topics",
        "Peek-lock vs receive-and-delete",
        "What abandon does",
        "Renewing a message lock",
        "Sessions for ordered processing",
        "Duplicate detection",
        "Correlation vs SQL filters",
        "Reasons a message is dead-lettered",
        "Reading a dead-letter queue from Python",
        "The data-plane roles for sending and receiving",
    ]},
})

# ------------------------------------------------------------------------------------------------ 11
S.append({
    "title": "Event-driven workflows with Azure Event Grid",
    "lessons": [
        N("az-dev.23", "Azure Event Grid: system topics, custom topics, event schemas and filters", 7,
          "Publish and subscribe to events with Azure Event Grid, using custom events, the CloudEvents schema and subscription filters.",
          ["events vs messages: Event Grid pushes small notifications that something happened; publishers, topics, event subscriptions and handlers",
           "system topics (Blob Storage, Key Vault, resource groups, Container Registry) vs custom topics you publish to; namespaces with MQTT and pull delivery in brief",
           "schemas: CloudEvents 1.0 (recommended) and the Event Grid schema; id, source, type, subject, time, data",
           "publishing custom events from Python with EventGridPublisherClient and DefaultAzureCredential (EventGrid Data Sender role) or an access key",
           "subscription filters: included event types, subject begins with and ends with, advanced filters on data (StringIn, NumberGreaterThan, and so on)",
           "handlers: Azure Functions, webhooks, Service Bus queues and topics, Storage queues, Event Hubs; managed identity delivery"],
          "a blob upload and a custom app both publishing events, Event Grid routing them through filtered subscriptions to a function and a Service Bus queue.",
          ["D3"]),
        N("az-dev.24", "Event Grid delivery: retries, dead-lettering, validation and idempotent handlers", 6,
          "Make Event Grid delivery reliable with the retry policy, dead-lettering and handlers that cope with duplicates.",
          ["at-least-once delivery: success codes, retry with exponential back-off for up to 24 hours by default; max delivery attempts (1-30) and event time-to-live (1-1440 minutes) are configurable",
           "errors that aren't retried (for example 400 Bad Request, 413) go straight to dead-letter or are dropped",
           "dead-lettering to a Blob Storage container (needs a storage account, optionally with a managed identity); reading dead-lettered events",
           "webhook endpoint validation: the SubscriptionValidationEvent handshake (validationCode) or the CloudEvents OPTIONS abuse-protection handshake; Functions handle it for you",
           "batching and delivery properties (custom headers); output batching and preferred batch size",
           "idempotent handlers: use the event id to skip duplicates; ordering isn't guaranteed"],
          "an event failing delivery to a handler, retrying on a growing back-off, then landing in a dead-letter blob container after the last attempt.",
          ["D3"]),
    ],
    "labs": [
        LAB("Lab: Publish custom events and route them to a Service Bus queue with filters", 2, 25,
            ["Create a Standard Service Bus namespace and a queue events in rg-ai200-labs.",
             "Create an Event Grid custom topic with the CloudEvents 1.0 input schema.",
             "Create an event subscription that delivers to the queue, filtered to event type com.contoso.order.created and subject beginning with /orders/eu.",
             "Assign yourself EventGrid Data Sender on the topic; in Cloud Shell install azure-eventgrid and publish four CloudEvents of different types and subjects from Python.",
             "Read the queue with a short Python receiver and confirm only the matching events arrived."],
            "Only order.created events with subjects under /orders/eu reach the queue.",
            "Delete the Event Grid topic and the Service Bus namespace."),
    ],
    "quiz": {"focus": [
        "Events vs messages",
        "System topics vs custom topics",
        "The CloudEvents fields",
        "The role needed to publish events",
        "Subject and advanced filters",
        "Default retry duration and limits",
        "Where dead-lettered events go",
        "The webhook validation handshake",
        "Errors that aren't retried",
        "Handling duplicate deliveries",
    ]},
})

# ------------------------------------------------------------------------------------------------ 12
S.append({
    "title": "Azure Functions: serverless APIs, triggers and bindings",
    "lessons": [
        N("az-dev.25", "Azure Functions in Python: the v2 programming model, triggers and bindings", 7,
          "Write Azure Functions in Python with the v2 programming model, using triggers and input and output bindings.",
          ["a function app hosts functions; one trigger per function; bindings connect to data without client code",
           "the Python v2 model: function_app.py with func.FunctionApp() and decorators (@app.route, @app.service_bus_queue_trigger, @app.cosmos_db_trigger, @app.event_grid_trigger, @app.timer_trigger), blueprints to split code",
           "input and output bindings: @app.cosmos_db_input, @app.service_bus_queue_output, @app.blob_output; func.Out to set an output",
           "trigger and binding settings come from app settings (connection names), not literal strings; identity-based connections with __fullyQualifiedNamespace or __accountEndpoint",
           "host.json (extension bundles, retry, logging) and local.settings.json (never committed); Azure Functions Core Tools: func init, func new, func start",
           "Durable Functions in brief for long-running orchestrations"],
          "a single function_app.py with three decorated functions: an HTTP API, a queue trigger writing to Cosmos DB through an output binding, and a timer.",
          ["D3"]),
        N("az-dev.26", "Building serverless APIs with HTTP-triggered functions", 6,
          "Build a secure serverless HTTP API with Azure Functions: routes, methods, authorization levels and responses.",
          ["@app.route(route='items/{id}', methods=['GET']); req.route_params, req.params, req.get_json(); func.HttpResponse with status and mimetype",
           "authorization levels: anonymous, function (function key), admin (master key); keys aren't user authentication",
           "user authentication with App Service authentication (Easy Auth) and Microsoft Entra ID; API Management in front for policies in brief",
           "calling other services from the API with bindings or SDK clients created once at module level (connection reuse)",
           "streaming responses and ASGI/WSGI frameworks (FastAPI) on Functions in brief; CORS settings",
           "error handling and status codes; idempotent POSTs"],
          "an HTTP request hitting a route with a function key, the function reading a Cosmos DB item through an input binding and returning JSON.",
          ["D3"]),
        N("az-dev.27", "Configuring and deploying function apps: hosting plans, settings and identity-based connections", 7,
          "Choose a hosting plan, configure and deploy a Python function app with identity-based connections.",
          ["hosting plans: Flex Consumption (recommended serverless: per-function scaling, always-ready instances, virtual network integration, Linux only), Premium (Elastic Premium, pre-warmed), Dedicated (App Service plan), Container Apps hosting; Linux Consumption retires 30 Sep 2028",
           "the storage account the host needs (AzureWebJobsStorage) and identity-based host storage; FUNCTIONS_EXTENSION_VERSION ~4; Python version",
           "app settings and Key Vault references; identity-based connections: <CONNECTION>__fullyQualifiedNamespace plus a role assignment for the app's managed identity",
           "deploying: func azure functionapp publish, az functionapp deployment source config-zip, azd up, GitHub Actions; one deploy package; deployment slots on Premium and Dedicated",
           "scale settings: maximum instance count, instance memory, concurrency (Flex Consumption); timeouts per plan",
           "monitoring with Application Insights (APPLICATIONINSIGHTS_CONNECTION_STRING) and log streaming"],
          "the hosting plans side by side by scale, cold start, networking and cost, then a deployment from Core Tools to a Flex Consumption app with a managed identity reaching Service Bus.",
          ["D3", "D4"]),
    ],
    "labs": [
        LAB("Lab: Build and deploy a Python HTTP API on Flex Consumption", 3, 30,
            ["In Cloud Shell install Azure Functions Core Tools if needed (check func --version) and run func init api --python and func new --name items --template \"HTTP trigger\".",
             "Edit function_app.py so GET /api/items/{id} returns JSON with the id, and POST /api/items validates a JSON body and returns 201.",
             "Create a storage account and a Flex Consumption function app (Python, az functionapp create --flexconsumption-location eastus) in rg-ai200-labs.",
             "Publish with func azure functionapp publish <app> and call both routes with curl and the function key.",
             "Change the auth level of the GET route to ANONYMOUS, publish again and call it without a key; open the log stream."],
            "GET returns your JSON, POST returns 201, and the anonymous route works without a key while the POST route still needs one.",
            "Delete the function app and its storage account."),
    ],
    "quiz": {"focus": [
        "The Python v2 programming model",
        "Where binding connection settings live",
        "Identity-based connection setting names",
        "Output bindings with func.Out",
        "Function, admin and anonymous authorization levels",
        "Function keys vs user authentication",
        "Flex Consumption vs Premium",
        "The Linux Consumption retirement",
        "AzureWebJobsStorage",
        "Deploying with Core Tools",
    ]},
})

# ------------------------------------------------------------------------------------------------ 13
S.append({
    "title": "Secrets and configuration: Azure Key Vault and App Configuration",
    "lessons": [
        R("az-devops.25", exam=["D4"]),
        R("az-devops.26", exam=["D4"]),
        N("az-dev.28", "Azure Key Vault from code: retrieving secrets, caching and rotation", 7,
          "Retrieve secrets, keys and certificates from Key Vault in Python and rotate secrets without downtime.",
          ["SecretClient(vault_url, DefaultAzureCredential()); get_secret(name) and get_secret(name, version); set_secret; list properties; soft delete and purge protection",
           "Azure RBAC for data access (Key Vault Secrets User to read, Secrets Officer to manage) vs legacy access policies",
           "cache secrets in the app with a refresh interval; don't call Key Vault per request (throttling limits)",
           "rotation: secret versions; expiry and activation dates; near-expiry events (SecretNearExpiry) through Event Grid to a function that rotates; the two-credential (dual key) pattern for zero downtime",
           "automatic key rotation policies for keys; certificate auto-renewal with issuers",
           "Key Vault references in App Service, Functions and Container Apps pick up new versions when no version is pinned (refresh up to every 24 hours or on restart)"],
          "a secret with versions v1 and v2, an Event Grid near-expiry event triggering a rotation function, and the app's cached value refreshing to v2.",
          ["D4"]),
        R("az-devops.29", exam=["D4"]),
        N("az-dev.29", "Azure App Configuration from code: keys, labels, Key Vault references and dynamic refresh", 7,
          "Load application settings from Azure App Configuration in Python, with labels per environment, Key Vault references and refresh without restarts.",
          ["key-values with keys like app:settings:color, labels for environments (dev, prod), content types; snapshots",
           "the azure-appconfiguration-provider package: load(endpoint, credential, selects=[SettingSelector(key_filter='app:*', label_filter='prod')], trim_prefixes)",
           "Key Vault references: the provider resolves them with keyvault_credential; the app's identity needs App Configuration Data Reader and Key Vault Secrets User",
           "dynamic refresh: a sentinel key with refresh_on and refresh_interval; call refresh() to update without restarting",
           "feature flags (feature_flag_enabled) in brief; read-only keys and soft delete; private endpoints",
           "App Configuration vs app settings vs Key Vault: what belongs where"],
          "settings in App Configuration with dev and prod labels, a Key Vault reference resolved through to Key Vault, and a sentinel key change triggering the app to refresh.",
          ["D4"]),
    ],
    "labs": [
        LAB("Lab: Read a rotated secret and labelled settings from Python", 5, 25,
            ["Create a Key Vault with Azure RBAC in rg-ai200-labs and give yourself Key Vault Secrets Officer.",
             "Set a secret db-password, then set it again to make a second version; list its versions.",
             "Create an App Configuration store (Free tier), give yourself App Configuration Data Owner, and add app:color with labels dev and prod, a sentinel key and a Key Vault reference app:db-password.",
             "In Cloud Shell install azure-appconfiguration-provider, azure-keyvault-secrets and azure-identity; write a script that loads the prod settings (resolving the Key Vault reference) and prints them.",
             "Change app:color (prod) and the sentinel, call refresh() in a loop and watch the new value appear."],
            "The script prints the prod colour and the latest secret value, and shows the new colour after you change the sentinel.",
            "Delete the App Configuration store and the Key Vault, then purge the vault (az keyvault purge) so its name is free."),
    ],
    "quiz": {"focus": [
        "The role an app needs to read secrets",
        "Getting a specific secret version",
        "Why to cache secrets",
        "Rotating with near-expiry events",
        "The two-credential rotation pattern",
        "Key Vault references and pinned versions",
        "Labels in App Configuration",
        "Resolving Key Vault references in the provider",
        "Dynamic refresh with a sentinel key",
        "What belongs in App Configuration vs Key Vault",
    ]},
})

# ------------------------------------------------------------------------------------------------ 14
S.append({
    "title": "Monitoring and troubleshooting: OpenTelemetry and KQL",
    "lessons": [
        R("core-obs.04", exam=["D4"]),
        N("az-dev.30", "Tracing Python apps with OpenTelemetry and the Azure Monitor OpenTelemetry Distro", 7,
          "Instrument a Python service with OpenTelemetry so requests, dependencies and custom spans appear as distributed traces in Application Insights.",
          ["configure_azure_monitor() from azure-monitor-opentelemetry with APPLICATIONINSIGHTS_CONNECTION_STRING; automatic instrumentation for requests, Django, Flask, FastAPI, psycopg2, urllib, the Azure SDKs",
           "traces, spans, span kinds, attributes and status; trace context (W3C traceparent) propagating across HTTP calls and Service Bus messages",
           "custom spans: tracer = trace.get_tracer(__name__); with tracer.start_as_current_span('embed-and-search') as span: span.set_attribute(...)",
           "metrics with the OpenTelemetry meter (counters, histograms) and logs through the logging module",
           "cloud role name (OTEL_SERVICE_NAME / service.name) so each service is a node on the application map; sampling to control cost",
           "Microsoft Entra authentication for ingestion in brief; the classic Application Insights SDKs are legacy"],
          "a request flowing from a front-end container through a function to Cosmos DB, each hop a span under one trace ID, shown as the end-to-end transaction view.",
          ["D4"]),
        R("az-devops.28", exam=["D4"]),
        R("az-admin.43", exam=["D4"]),
        N("az-dev.31", "KQL for application telemetry: requests, dependencies, traces, exceptions and metrics", 7,
          "Write KQL queries that find slow requests, failing dependencies and errors in Application Insights and Log Analytics.",
          ["the tables: requests, dependencies, traces, exceptions, customMetrics in Application Insights; AppRequests, AppDependencies, AppTraces, AppExceptions in workspace-based Log Analytics",
           "where, project, extend, summarize count() and percentiles(duration, 50, 95, 99) by bin(timestamp, 5m), render timechart",
           "failure rate: summarize failed = countif(success == false), total = count() by name; top N slowest operations",
           "joining by operation_Id to follow one transaction across requests, dependencies and exceptions",
           "metrics: Azure Monitor metrics vs log-based metrics; querying the AzureMetrics table and customMetrics; make-series for trends",
           "turning a query into a log search alert; workbooks in brief"],
          "a KQL query built up line by line, the result changing from raw rows to a percentile time chart, then a join across requests and dependencies by operation_Id.",
          ["D4"]),
    ],
    "labs": [
        LAB("Lab: Trace a Python app with OpenTelemetry and query it with KQL", 2, 30,
            ["Create a workspace-based Application Insights resource in rg-ai200-labs and copy its connection string into an environment variable in Cloud Shell.",
             "Install azure-monitor-opentelemetry and requests; write app.py that calls configure_azure_monitor(), wraps three steps in custom spans with attributes, makes an outgoing HTTP call and logs a warning.",
             "Run it several times, including once with a deliberate exception.",
             "After a few minutes open Transaction search and the end-to-end transaction view to see the spans.",
             "In Logs, run KQL on dependencies and exceptions: percentiles of duration by name, count of exceptions by type, and a join on operation_Id."],
            "The custom spans appear in one transaction, and your KQL queries return durations, the exception and the joined rows.",
            "Delete the Application Insights resource and its Log Analytics workspace, then delete the resource group rg-ai200-labs to remove anything left from the course labs."),
    ],
    "quiz": {"focus": [
        "What configure_azure_monitor sets up",
        "Creating a custom span",
        "How trace context crosses services",
        "Setting the cloud role name",
        "Sampling",
        "The Application Insights tables",
        "Percentiles of request duration in KQL",
        "Failure rate with countif",
        "Joining telemetry by operation_Id",
        "Turning a query into an alert",
    ]},
})

# ------------------------------------------------------------------------------------------------ 15
S.append({
    "title": "Exam review and practice",
    "lessons": [
        L("Scenario review: containers and AI data services", 7,
          "Answer scenario questions on container hosting, orchestration, Cosmos DB, PostgreSQL and Azure Managed Redis by spotting the clue words.",
          ["containers: ACR Tasks triggers, immutable tags, App Service app settings and Key Vault references, Container Apps revisions and KEDA rules, AKS manifests and troubleshooting",
           "Cosmos DB: point reads, partition keys, indexing policy and composite indexes, consistency levels, vector policies and VectorDistance, change feed processor",
           "PostgreSQL: Entra authentication, data types, HNSW vs IVFFlat vs DiskANN, sizing memory for indexes, RAG with metadata filters, PgBouncer",
           "Redis: cache-aside, TTLs, invalidation, RediSearch vector indexes, semantic caching",
           "eight worked scenarios with the clue words and the wrong-answer traps"],
          "scenario cards with the clue words highlighted, each flipping to the answer and the trap.", ["D1", "D2"]),
        L("Scenario review: messaging, Functions, security and monitoring", 7,
          "Answer scenario questions on Service Bus, Event Grid, Azure Functions, Key Vault, App Configuration, OpenTelemetry and KQL by spotting the clue words.",
          ["Service Bus vs Event Grid; peek-lock, sessions, duplicate detection, filters and dead-letter queues",
           "Event Grid filters, CloudEvents, retries, dead-lettering and validation",
           "Functions triggers and bindings, the v2 model, authorization levels, Flex Consumption, identity-based connections",
           "Key Vault roles, rotation and references; App Configuration labels, Key Vault references and refresh",
           "OpenTelemetry distro, custom spans, KQL percentiles, joins and alerts",
           "eight worked scenarios with the clue words and the wrong-answer traps"],
          "scenario cards with the clue words highlighted, each flipping to the answer and the trap.", ["D3", "D4"]),
        R("core-exam.04", "Answering scenario questions: keywords and elimination"),
        R("core-exam.06", "Using mock tests well: review, gap list and retake"),
        R("core-exam.07", "Exam day: online proctoring checklist and time management"),
    ],
    "labs": [],
    "quiz": {"focus": [
        "Choosing a container host for a scenario",
        "Fixing an image pull failure",
        "Reducing Cosmos DB RU cost",
        "Choosing a pgvector index",
        "Caching LLM responses",
        "Service Bus vs Event Grid",
        "A function that must reach Service Bus without secrets",
        "Rotating a secret without downtime",
        "Following one request across services",
        "Finding the slowest dependency in KQL",
    ]},
})


OUTLINE = {
    "slug": SLUG,
    "title": "Azure AI Cloud Developer (AI-200) Exam Prep",
    "subtitle": "Build AI back ends on Azure with containers, vector databases, messaging, Functions and OpenTelemetry, and pass AI-200",
    "level": "Intermediate",
    "project": "A Python AI back end built lab by lab in your own subscription: an image built with ACR Tasks running on "
               "App Service, Container Apps and AKS, embeddings searched in Cosmos DB and PostgreSQL, Service Bus and Event "
               "Grid messaging, a Functions API, Key Vault and App Configuration, and OpenTelemetry traces queried with KQL, "
               "all cleaned up at the end",
    "prerequisites": [],
    "exam": {"code": "AI-200", "domains": [
        {"tag": "D1", "name": "Develop containerized solutions on Azure", "weight": "20-25%"},
        {"tag": "D2", "name": "Develop AI solutions by using Azure data management services", "weight": "25-30%"},
        {"tag": "D3", "name": "Connect to and consume Azure services", "weight": "20-25%"},
        {"tag": "D4", "name": "Secure, monitor, and troubleshoot Azure solutions", "weight": "20-25%"},
    ]},
    "page": {
        "description": (
            "<p>Prepare for the <strong>Microsoft Azure AI Cloud Developer Associate (AI-200)</strong> exam, which "
            "replaced AZ-204, with short video lessons that explain in plain English how to build the back end of an AI "
            "application on Azure with Python: container images with Azure Container Registry and ACR Tasks, App Service, "
            "Azure Container Apps with KEDA scaling and AKS; embeddings and vector search in Azure Cosmos DB for NoSQL, "
            "PostgreSQL with pgvector and Azure Managed Redis; Service Bus, Event Grid and Azure Functions; Key Vault, "
            "App Configuration, OpenTelemetry and KQL.</p>"
            "<p>Every section follows the official AI-200 study guide, with each lesson tagged by skill area, a "
            "10-question quiz with explained answers and short guided labs in your own Azure subscription, each with a "
            "cost note and clean-up steps. The course ends with scenario reviews of all four skill areas and exam-day "
            "strategy, and pairs with the AI-200 mock tests.</p>"
        ),
        "highlights": [
            "Follows the four skill areas and weights of the official AI-200 study guide",
            "Short video lessons, each tagged with its skill area",
            "Vector search in Cosmos DB, pgvector in PostgreSQL and Azure Managed Redis",
            "A 10-question quiz with explained answers after every section",
            "Hands-on Python labs in your own Azure subscription, with cost notes and clean-up steps",
            "Scenario reviews of every skill area and full-length mock exams",
        ],
        "who_this_is_for": [
            "Anyone preparing for the Microsoft AI-200 exam (Azure AI Cloud Developer Associate)",
            "Back-end and cloud developers building AI applications on Azure",
            "Developers who studied for AZ-204 and need the AI-200 topics",
        ],
        "prerequisites": [
            "Comfortable writing Python",
            "Basic Azure knowledge: the Azure Fundamentals level is enough",
            "An Azure subscription for the labs (most labs cost cents; every lab has clean-up steps)",
        ],
        "learning_outcomes": [
            "Build, version and run container images with Azure Container Registry and ACR Tasks",
            "Deploy containers to App Service, Azure Container Apps with KEDA scaling, and AKS with manifest files",
            "Query Azure Cosmos DB for NoSQL efficiently and run vector search and the change feed",
            "Model PostgreSQL for AI, tune pgvector indexes and build RAG retrieval with metadata filters",
            "Cache and run vector search with Azure Managed Redis",
            "Process messages and events with Service Bus, Event Grid and Azure Functions",
            "Secure secrets and settings with Key Vault and App Configuration",
            "Trace services with OpenTelemetry and analyse logs and metrics with KQL",
        ],
        "seo_title": "Azure AI Cloud Developer AI-200 Exam Prep Course",
        "seo_description": "Prepare for Microsoft AI-200: containers, Cosmos DB and PostgreSQL vector search, Redis, Service Bus, Event Grid, Functions, Key Vault and OpenTelemetry.",
        "tools": ["Azure Container Apps", "Azure Kubernetes Service", "Azure Cosmos DB", "Azure Database for PostgreSQL", "Azure Functions", "Azure Key Vault"],
    },
    "sections": S,
    "notes": [
        "Built from the official study guide (generator/inputs/exam-guides/microsoft-certified-azure-developer-associate.md, page updated 30 Nov 2026, read 24 Dec 2026): four skill areas, 20-25/25-30/20-25/20-25%. AI-200 replaced AZ-204 (retired). Use current names and states (Azure Managed Redis, Flex Consumption, the Python v2 programming model, PostgreSQL flexible server, the Azure Monitor OpenTelemetry Distro, Microsoft Entra ID) and say 'check the current documentation' for prices, quotas, limits and preview features.",
        "The exam is associate level for back-end developers using Python: scenario questions on which service, setting, SDK call or query to use, often 'what should you do' or 'which code completes this', with case studies. Lessons explain how a feature works, show short Python or CLI snippets, and name the traps.",
        "Code is Python 3 with the current Azure SDKs (azure-identity, azure-cosmos, azure-servicebus, azure-eventgrid, azure-keyvault-secrets, azure-appconfiguration-provider, azure-monitor-opentelemetry, azure-functions v2 model) and psycopg for PostgreSQL, redis-py for Redis. Prefer DefaultAzureCredential and data-plane RBAC roles over keys and connection strings.",
        "Labs run in the learner's own Azure subscription in East US (eastus), in Azure Cloud Shell (Bash, Python 3) and the portal, in the resource group rg-ai200-labs. Every lab states its cost and ends with clean-up. Cheapest options only: ACR Basic, App Service B1 deleted at the end, Container Apps Consumption, AKS Free tier with one Standard_B2s node deleted at the end, Cosmos DB serverless, PostgreSQL Burstable B1ms, Service Bus Standard, Functions Flex Consumption, App Configuration Free. No Azure Managed Redis lab (no low-cost tier). Never promise a free allowance.",
        "New shared lessons az-dev.01-.31 (registered in generator/inputs/azure-shared.md) are written course-neutral: no 'in this course', no exam code or skill-area names in the script or the reading text; they may mention the exam only in the Exam tips section of the reading text, in general terms ('in the exam'). Reused as written: core-exam.01, .02, .04, .06, .07; az-core.01, .28; k8s-dev.02; k8s-core.04, .32; az-admin.25, .27, .28, .29, .43; az-devops.25, .26, .28, .29; az-arch.05; core-ai.07, .08; core-obs.04. The az-dev lessons go deeper and must not repeat those basics at length.",
    ],
    "source": "planned in a Claude session from the official study guide; content written in Claude Code sessions (owner, 22 Dec)",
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
