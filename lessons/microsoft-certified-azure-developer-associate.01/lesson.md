# The AI-200 exam: four skill areas, question types and how to pass

You have built a few Python services on Azure, and now you want a certification that shows you can build AI solutions there too. For Azure developers, that certification now starts with exam **AI-200, Developing AI Cloud Solutions on Azure**. Passing it earns **Microsoft Certified: Azure AI Cloud Developer Associate**.

## Who it's for

AI-200 is written for a **back-end developer** who builds AI solutions on Azure and takes part in the whole development lifecycle: requirements, design, development, deployment, security and monitoring. Microsoft expects you to be comfortable with:

- **Python** programming
- the **Azure SDKs** and third-party SDKs used on Azure
- Azure **data management services** and **vector databases**
- Azure **messaging and eventing**
- **containerized applications** on Azure
- Azure **monitoring and troubleshooting**

You don't need all of that on day one. Each topic has its own lessons and a hands-on lab.

## Format and scoring

- **120 minutes**, proctored.
- Microsoft doesn't publish a fixed number of questions. Typically there are about 40 to 60; check the exam page.
- The exam **may include interactive components**.
- Most questions cover **generally available (GA)** features; some may cover commonly used **Preview** features.
- A **scaled score from 1 to 1,000**; you need **700** to pass. That is not 70 percent of the questions, because items carry different weights.
- There is **no penalty for a wrong answer**, so answer every question.

## Question types

- **Multiple choice**: one answer or several.
- **Drag and drop**: put steps in order or match items.
- **Hot area**: choose values inside a picture, a command or a block of code.
- **Case studies**: one company described in detail, with several questions about it. They take time.
- **Question series**: several items share one scenario with different proposed solutions. Once you answer one, you **can't go back** to it.

## The four skill areas

| Skill area | Weight |
|---|---|
| Develop containerized solutions on Azure | 20-25% |
| Develop AI solutions by using Azure data management services | 25-30% |
| Connect to and consume Azure services | 20-25% |
| Secure, monitor, and troubleshoot Azure solutions | 20-25% |

AI data services is the largest area: Azure Cosmos DB for NoSQL (indexing, consistency, vector search, change feed), Azure Database for PostgreSQL flexible server (pgvector indexes, sizing, RAG, connection pooling) and Azure Managed Redis (caching and vector indexes).

## What changed from AZ-204

AI-200 **replaced AZ-204, Developing Solutions for Microsoft Azure**. The Azure Developer Associate certification and its renewal assessment are **retired**. AI-200 keeps the back-end core (containers, Functions, messaging, Key Vault, App Configuration, monitoring) and changes the rest:

| New in AI-200 | Gone from the AZ-204 outline |
|---|---|
| Vector search in Azure Cosmos DB | Blob Storage SDK work |
| pgvector and RAG in PostgreSQL | API Management |
| Azure Managed Redis | Event Hubs and Queue Storage |
| KEDA scaling and AKS manifests | MSAL and Microsoft Graph |
| OpenTelemetry tracing | Azure Container Instances as a skill |

If you studied for AZ-204, spend less time on storage SDKs and gateways, and more on vector data, containers and telemetry.

## Booking, retakes and renewal

- The **price depends on the country** where you take the exam; check the exam page.
- If you don't pass, you can **retake after 24 hours**. Later retakes have longer waits.
- The certification lasts **12 months**. You **renew it free** each year with an online assessment on Microsoft Learn.
- A **Practice Assessment** on AI Skills Navigator and an **exam sandbox** let you try questions and the exam interface.
- Exam details change, so check the official exam page before you book.

## How the course maps to the exam

1. **Start here**: the exam, the Azure SDKs for Python and a lab subscription.
2. **Containers**: Azure Container Registry, App Service, Container Apps and AKS.
3. **AI data services**: Cosmos DB, PostgreSQL with pgvector, and Azure Managed Redis.
4. **Connect and consume**: Service Bus, Event Grid and Azure Functions.
5. **Secure and monitor**: Key Vault, App Configuration, OpenTelemetry and KQL.
6. **Exam review and practice**: worked scenarios, exam technique and two full practice exams that follow the exam's weights.

Every section ends with a 10-question quiz, and most have a guided lab in your own subscription.

## Try it

1. Open the official AI-200 study guide on Microsoft Learn and tick the skills you already know.
2. Take the Practice Assessment once, before you study, and note your weakest skill area.
3. Open the exam sandbox and try a hot area, a drag and drop and a question series.
4. Write down a target exam date a few weeks after you expect to finish both practice exams.

## Exam tips

- Answer every question; a wrong answer costs nothing.
- Case studies take longer, so keep an eye on the clock.
- In a question series you can't go back, so decide before you move on.
- Expect current names: Azure Managed Redis, Microsoft Entra ID, Flex Consumption, the Azure Monitor OpenTelemetry Distro.
- Book when you score well above the pass mark on both practice exams.

## Key terms

- **Scaled score**: the 1 to 1,000 score; 700 passes.
- **Hot area**: a question where you select values in a picture or code.
- **Question series**: linked items you can't return to.
- **Renewal assessment**: the free online test that extends the certification by a year.
