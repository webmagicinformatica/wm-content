# The Professional Agentic Architect exam: two parts, five domains

You open the exam guide for a new certification and find a long list of products. Some of them you know. Others have names you have never seen, because they are new or were recently renamed. Before you study any single product, you need the shape of the exam: who it is for, how it is delivered, and which areas carry the most weight. That shape tells you where to spend your time.

## Who the certification is for

The Google Cloud Professional Agentic Architect certification is for an experienced developer or architect who designs and manages agentic workflows on Google Cloud.

An **agentic workflow** is one where an AI model plans steps and calls tools to reach a goal, rather than only answering a question. The exam guide expects you to:

- build agentic solutions with reliability, performance, cost, security and scalability in mind
- have real experience with large language models (LLMs), agent design patterns, writing code and integrating data sources on Google Cloud

The certification page lists a recommended amount of experience. It is a recommendation, not a prerequisite. Check the current wording on the official page.

## How the exam is delivered

The exam has two parts, taken in order.

| Stage | What it is | Who takes it |
|---|---|---|
| Multiple-choice exam | A proctored exam on concepts, design choices and architectural standards | Every candidate |
| Hands-on labs | A set of practical lab tasks in a real environment | Only candidates who pass the multiple-choice exam |

**Proctored** means someone supervises you while you take the exam, either online or at a test centre.

Details such as the exam length, number of questions, fee, available languages and how long the certification stays valid can change. Check them on the official certification page (cloud.google.com/learn/certification/agentic-architect) before you book. Do not rely on numbers you read in a forum post or an older blog.

## The five domains and their weights

The exam guide splits the content into five domains. Each has an approximate weight, which is the share of the exam it covers.

| Domain | Approximate weight |
|---|---|
| Building agents using low-code tools | ~13% |
| Using coding agents for application development | ~17% |
| Developing custom agents | ~33% |
| Evaluating and deploying agentic workflows | ~22% |
| Securing and governing agentic workflows | ~15% |

Two things stand out:

- **Developing custom agents** is the largest domain, at about a third of the exam.
- Custom agents plus evaluating and deploying make up more than half of the exam together. Most of your study time should go there.

The smaller domains still matter. A weak area worth 13% can cost you the pass if you ignore it.

## Tools in scope and renamed products

The guide lists the tools in scope. They include the Agent Development Kit (ADK), Gemini models, Model Garden, Agent Runtime, Agent Search, Agent Retrieval and Vector Search, RAG Engine, Agent Identity, Agent Registry, Skill Registry, Agent Gateway, Model Armor, Gemini Enterprise, Workflow Builder, Antigravity, Agents CLI, MCP servers, BigQuery, Cloud Run, GKE, Cloud SQL, Firestore, Cloud Storage, Memorystore for Redis, Sensitive Data Protection and Google Cloud Observability (Cloud Logging and Cloud Trace).

Several products were renamed:

| Name in the guide | Former name |
|---|---|
| Agent Runtime | Agent Engine |
| Agent Search | Vertex AI Search |
| Workflow Builder | Agent Designer |

Older documentation, blog posts and samples may still use the old names. Learn both, but think in the names the exam guide uses. Because these products change quickly, check the current documentation for console paths and commands.

## Worked example: how the sections map to the domains

Here is how the sections ahead line up with the five domains.

| Section topic | Domain it prepares you for |
|---|---|
| Start here: the exam and your lab project | Orientation and lab setup |
| Building agents with low-code tools | Low-code agents (~13%) |
| Coding agents for application development | Coding agents (~17%) |
| Building custom agents with the Agent Development Kit | Custom agents (~33%) |
| Enterprise knowledge, tools and agent permissions | Custom agents (~33%) |
| Orchestrating multi-agent systems | Custom agents (~33%) |
| Evaluating agents in development and production | Evaluating and deploying (~22%) |
| Deploying, monitoring and troubleshooting agents | Evaluating and deploying (~22%) |
| Securing and governing agentic workflows | Securing and governing (~15%) |
| Exam strategy and final review | All domains |

Notice that the largest domain gets three sections and the second largest gets two. The time you spend follows the weights.

Every section ends with a 10-question quiz, and most sections have a guided lab.

## The project you build across the labs

The labs run in one Google Cloud lab project of your own, with a budget alert. Across them you build a single support-desk agent with the Agent Development Kit. Each lab adds to the same agent:

- function tools, session state and memory
- document retrieval with BigQuery vector search
- its own identity with least-privilege roles
- a multi-agent triage pipeline
- an evalset that tests its answers and tool calls
- a Cloud Run deployment with tracing
- Model Armor screening and a human approval step for refunds

This gives you practice doing tasks in a real Google Cloud project, not just reading about them. That matters for the hands-on labs part of the exam.

## Try it

1. Open the official certification page for the Professional Agentic Architect exam.
2. Write down the current exam length, number of questions, fee, languages and validity period.
3. Download the exam guide from the same page and find the five domains and their weights.
4. Copy the domain table above into your own notes and add a column: your confidence in each domain from 1 (new to me) to 5 (I use it daily).
5. Circle the domain with the highest weight and the lowest confidence. Plan to start your study there.

Nothing was created, so there is nothing to clean up.

## Common mistakes

- **Trusting old exam facts.** Length, fee and languages change. Always check the official certification page.
- **Studying by product instead of by domain.** The weights tell you where questions come from. Custom agents alone is about a third of the exam.
- **Missing renamed products.** A search for Agent Engine or Vertex AI Search finds older material. Map it to Agent Runtime and Agent Search.
- **Ignoring the hands-on labs part.** Passing the multiple-choice exam is not the end. Practise real tasks in your own project.

## Key terms

- **Agentic workflow**: a process where an AI model plans steps and calls tools to reach a goal.
- **Proctored exam**: an exam supervised by a person, online or at a test centre.
- **Domain**: one of the five content areas in the exam guide.
- **Weight**: the approximate share of the exam a domain covers.
- **Agent Development Kit (ADK)**: an open-source framework for building agents in code.
- **Agent Runtime**: managed hosting for agents on Google Cloud, formerly Agent Engine.
