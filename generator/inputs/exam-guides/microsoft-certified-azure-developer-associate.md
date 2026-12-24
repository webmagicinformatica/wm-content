# Azure AI Cloud Developer Associate (AI-200): exam guide

Source: Microsoft Learn, "Study guide for Exam AI-200: Developing AI Cloud Solutions on Azure"
(learn.microsoft.com/credentials/certifications/resources/study-guides/ai-200, page updated 30 Nov 2026) and the
certification page "Microsoft Certified: Azure AI Cloud Developer Associate"
(learn.microsoft.com/credentials/certifications/azure-ai-cloud-developer-associate, updated 3 Nov 2026). Read on
24 Dec 2026. The skill areas, weights and skills below are transcribed from the study guide. Exam facts change, so
lessons tell learners to check them on the exam page.

**What changed:** AI-200 replaces **AZ-204 (Developing Solutions for Microsoft Azure)**. The Azure Developer Associate
certification and its renewal assessment are **retired** (the AZ-204 certification page says so). AI-200 keeps the
back-end developer core of AZ-204 (containers, Functions, messaging, Key Vault, App Configuration, monitoring) and adds
AI data work: **vector search** in Azure Cosmos DB for NoSQL, **pgvector** and RAG in Azure Database for PostgreSQL,
and **Azure Managed Redis** with vector indexing. Python is the language named in the audience profile. Dropped from
the AZ-204 outline: Blob Storage SDK work, API Management, Event Hubs, Queue Storage, user authentication with MSAL
and Microsoft Graph, and Azure Container Instances as a skill (the study guide's resource list still links some of
them). **Current names and states to teach (Dec 2026):** Azure Managed Redis (Azure Cache for Redis Basic, Standard
and Premium retire on 30 Sep 2028; Enterprise and Enterprise Flash on 31 Mar 2027); Azure Functions **Flex
Consumption** (the Linux Consumption plan retires on 30 Sep 2028 and gets no new features or language versions);
the Python v2 programming model for Functions; Azure Database for PostgreSQL **flexible server** (single server is
retired); the **Azure Monitor OpenTelemetry Distro** (the classic Application Insights SDKs are legacy);
Microsoft Entra ID; KEDA scale rules in Azure Container Apps.

**Exam facts (24 Dec 2026):** associate (intermediate) level; 120 minutes; passing score 700 (scaled, 1 to 1,000);
proctored; may include interactive components; most questions cover generally available (GA) features, some may cover
commonly used Preview features. Languages: English, Arabic (Saudi Arabia), Chinese (Simplified), Chinese
(Traditional), French, German, Indonesian, Italian, Japanese, Korean, Portuguese (Brazil), Russian, Spanish;
localized versions are updated about eight weeks after English, and 30 extra minutes can be requested when the exam
isn't in your language. Price depends on the country where it is taken. Retake after 24 hours (longer for later
retakes). A Practice Assessment (AI Skills Navigator) and an exam sandbox are available. The certification expires
after 12 months and is renewed free with an online assessment on Microsoft Learn.

**Audience profile:** contributes to all phases of implementing AI solutions on Azure, with an emphasis on back-end
services and components, and supports the whole development lifecycle: requirements gathering, design, development,
deployment, security and monitoring. Proficient in Azure SDKs and third-party SDKs used in Azure, Azure data
management services, Azure monitoring and troubleshooting, Azure messaging and eventing, vector databases, Python
programming, and implementing containerized applications on Azure.

## Skills at a glance

| Tag | Skill area | Weight |
|---|---|---|
| D1 | Develop containerized solutions on Azure | 20-25% |
| D2 | Develop AI solutions by using Azure data management services | 25-30% |
| D3 | Connect to and consume Azure services | 20-25% |
| D4 | Secure, monitor, and troubleshoot Azure solutions | 20-25% |

## D1 Develop containerized solutions on Azure (20-25%)

### Implement container application hosting
- Build, store, version, and manage container images by using Azure Container Registry
- Build and run images by using Azure Container Registry Tasks
- Deploy containers to Azure App Service, including configuring App Service to supply environment variables and secrets

### Implement container-orchestrated solutions
- Deploy applications to Azure Container Apps, including environment configuration and revision management
- Implement event-driven scaling by using Kubernetes Event-driven Autoscaling (KEDA) in Container Apps
- Deploy and manage applications to Azure Kubernetes Service (AKS) by using manifest files
- Monitor and troubleshoot solutions on AKS and Container Apps by inspecting logs, events, and end-to-end connectivity

## D2 Develop AI solutions by using Azure data management services (25-30%)

### Develop AI solutions by using Azure Cosmos DB for NoSQL
- Connect to Azure Cosmos DB for NoSQL by using the SDK and run queries
- Optimize query performance and Request Units (RUs) consumption by using indexing policies and consistency levels
- Store and retrieve embeddings and execute vector similarity search for semantic retrieval
- Implement a change feed processor to detect and handle new or updated items

### Develop AI solutions by using Azure Database for PostgreSQL
- Connect and query Azure Database for PostgreSQL by using SDKs
- Model schemas and implement indexing strategies, including designing tables and choosing appropriate data types
- Implement indexing strategies, including optimizing query latency and reducing pgvector compute overhead
- Configure compute, memory, and storage resources to support vector workloads
- Run vector similarity search, including storing embeddings, semantic retrieval, and implementing retrieval-augmented generation (RAG) patterns by using metadata filter
- Implement connection optimization to improve throughput and minimize latency

### Integrate Azure Managed Redis in AI solutions
- Implement Azure Managed Redis data operations, including caching, expiration, and invalidation
- Implement vector indexing to enable similarity search

## D3 Connect to and consume Azure services (20-25%)

### Develop event- and message-based AI solutions
- Queue and process back-end operations by using Azure Service Bus, including dead-letter queue handling, messages, topics, and subscriptions
- Implement event-driven workflows by using Azure Event Grid, including filters, custom events, and retries

### Develop and implement Azure Functions
- Build serverless APIs, including implementing triggers and bindings
- Configure and deploy function apps

## D4 Secure, monitor, and troubleshoot Azure solutions (20-25%)

### Implement secure Azure solutions
- Secure secrets by using Azure Key Vault, including rotation and retrieval
- Store and retrieve app configuration information by using Azure App Configuration

### Monitor and troubleshoot Azure solutions
- Trace distributed systems by using OpenTelemetry SDKs
- Write KQL queries to analyze logs and metrics
