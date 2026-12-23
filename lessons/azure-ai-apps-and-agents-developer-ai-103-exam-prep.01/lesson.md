# The AI-103 exam: five domains, what replaced AI-102 and how to pass

Imagine you are an Azure developer at a bike shop chain. Your manager asks for a support agent that answers questions from the shop's manuals, reads photos of damaged parts and logs every answer for review. If you can plan, build, secure and run that kind of solution on Microsoft Foundry, you are the person the AI-103 exam is written for.

## Who the exam is for

AI-103, "Developing AI Apps and Agents on Azure", earns the **Microsoft Certified: Azure AI Apps and Agents Developer Associate** certification. The audience is an Azure AI engineer who builds, manages and deploys AI apps and agents on **Microsoft Foundry**. Microsoft expects:

- experience developing apps in **Python**, the expected language for code questions;
- familiarity with general AI, generative AI and core Azure services;
- the habit of working with business stakeholders, solution architects, data scientists, DevOps engineers and security engineers.

## The five domains

The study guide groups the skills measured (as of 16 April 2026) into five functional groups, each with a weight:

| Domain | Weight |
|---|---|
| D1 Plan and manage an Azure AI solution | 25–30% |
| D2 Implement generative AI and agentic solutions | 30–35% |
| D3 Implement computer vision solutions | 10–15% |
| D4 Implement text analysis solutions | 10–15% |
| D5 Implement information extraction solutions | 10–15% |

Read the weights as a study budget. Domains 1 and 2 together are well over half the exam. Planning, operating, securing and governing AI solutions is about a quarter or more on its own, so it deserves as much time as the coding topics.

## What changed from AI-102

AI-103 replaced **AI-102** (Microsoft Certified: Azure AI Engineer Associate), which retired on 30 June 2026. The new exam is not AI-102 with new names. Its centre of gravity has moved:

- **AI-102** was built around separate single-purpose services: vision, language, speech, search and document processing, each called on its own.
- **AI-103** is built around **Microsoft Foundry**: generative AI apps and agents, retrieval-augmented generation (RAG), evaluation, observability, security and responsible AI. Vision, language, speech and extraction are still there, but done through **Foundry Tools** and multimodal models.

You will also meet new names. If you study older material, translate as you read:

| Current name | Former name or predecessor |
|---|---|
| Microsoft Foundry | Azure AI Foundry (before that, Azure AI Studio) |
| Foundry Tools | Azure AI services |
| Foundry IQ (Azure AI Search) | Azure AI Search |
| Foundry Agent Service | Azure AI Agent Service |
| Microsoft Agent Framework | Semantic Kernel agents and AutoGen |

## Exam facts

These are the facts as published on the exam page in December 2026. Exam details change, so check the official exam page before you book.

- **Length**: 100 minutes.
- **Passing score**: 700 on a scaled score from 1 to 1,000. A scaled score is not a percentage.
- **Delivery**: proctored, online or at a test centre, and it may include interactive components.
- **Features covered**: mostly generally available (GA) features, with some commonly used preview features.
- **Price**: depends on the country where you take it; check the exam page.
- **Renewal**: associate certifications expire after one year and are renewed free with an online assessment on Microsoft Learn.
- **Practice**: a free Practice Assessment and an exam sandbox that shows the interface.

## How your study path maps to the domains

The path ahead follows the exam guide in order:

1. **Domain 1 first**: choosing models and Foundry services, setting up infrastructure, deployments and CI/CD, then quotas, monitoring, security and responsible AI.
2. **Domain 2 next**: generative apps with RAG and evaluation, agents with tools and approvals, and multi-agent workflows with Microsoft Agent Framework.
3. **Domains 3 to 5**: vision with multimodal models and Azure Content Understanding, text and speech, and retrieval and document extraction.
4. **Finish**: a final review and two full practice exams.

Each block ends with a 10-question quiz, and most have guided labs that run in your own Azure subscription, in one resource group you delete at the end.

## A worked example: turning weights into a plan

Say you have six weeks. A simple split by weight might look like this:

- Weeks 1 and 2: domain 1, because it is broad and touches every other domain.
- Weeks 3 and 4: domain 2, with the most hands-on lab time.
- Week 5: domains 3, 4 and 5 together.
- Week 6: practice exams, then review only the objectives you missed.

The point is not the exact weeks. It is that you spend time where the marks are, and you measure your weak areas instead of guessing.

## Try it

1. Open the official AI-103 study guide on Microsoft Learn.
2. Copy the five domains and their weights into a note or spreadsheet.
3. Under each domain, list its objectives and mark each one green (confident), amber (some idea) or red (new to you).
4. Count the red items in domains 1 and 2. Those are where your first study weeks go.
5. Nothing is created in Azure, so there is nothing to clean up.

## Exam tips

- Domains 1 and 2 carry the most weight; expect many scenario questions about planning, security and agents, not just code.
- Learn the current names (Microsoft Foundry, Foundry Tools, Foundry IQ), and recognise the former ones when older material uses them.
- Python is the expected language, so read code questions with the Python SDKs in mind.
- Expect mostly GA features; when a question mentions a preview feature, it is likely a commonly used one.
- Check the exam page shortly before you book: price, languages and rules can change.

## Key terms

- **Functional group (domain)**: a weighted area of the skills measured.
- **Scaled score**: a score from 1 to 1,000 where 700 passes; it is not a percentage.
- **Microsoft Foundry**: Microsoft's platform for building AI apps and agents, formerly Azure AI Foundry.
- **Foundry Tools**: the purpose-built AI services, such as Azure Speech and Azure Language, formerly Azure AI services.
- **Renewal assessment**: the free online test that keeps an associate certification active for another year.
