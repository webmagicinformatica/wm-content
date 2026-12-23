# The AI-901 exam: two domains, what changed from AI-900 and how to pass

Imagine you search for "Azure AI Fundamentals" and find two sets of study notes. One talks about regression, clustering and Azure Machine Learning. The other talks about prompts, agents and Microsoft Foundry. Both claim to prepare you for the same certification. Only one of them is current. This page explains what the AI-901 exam measures today, how it differs from the exam it replaced, and how to plan your preparation.

## Who the exam is for

AI-901, Microsoft Azure AI Fundamentals, is for people at the start of a career in AI solution development. Microsoft expects you to have:

- conceptual knowledge of AI solutions on Azure;
- basic Python syntax and programming techniques (you will read and complete short scripts);
- familiarity with Azure resources, such as subscriptions, resource groups and regions.

You don't need to be a data scientist, but you should be comfortable reading a few lines of Python.

## Two domains and their weights

The study guide groups the skills into two functional groups (skills measured as of 15 April 2026):

| Domain | Weight | What it covers |
|---|---|---|
| Identify AI concepts and capabilities | 40–45% | Responsible AI principles, how generative models work, choosing and configuring models, and the common AI workloads |
| Implement AI solutions by using Microsoft Foundry | 55–60% | Prompts, the Foundry portal and SDK, agents, text and speech, vision and image generation, and information extraction |

The weights tell you where the marks are. More than half the exam is about building small solutions, so reading alone is not enough. You need hands-on time in Microsoft Foundry.

## What changed from AI-900

AI-901 replaced AI-900. The AI-900 exam and its renewal assessment retired on 30 June 2026, and AI-901 is now the only exam for the Azure AI Fundamentals certification. The main differences:

- **More hands-on.** Over half the exam is about Microsoft Foundry: writing system and user prompts, calling a model with the Foundry SDK, building and calling an agent, using Azure Speech, sending images to multimodal models, and extracting fields with Azure Content Understanding.
- **Classic machine learning is gone.** Regression, classification, clustering and Azure Machine Learning are no longer listed skills. If your study material spends most of its time on them, it was written for AI-900.
- **Generative and agentic AI are central.** Agents, tools, guardrails and multimodal models appear across both domains.

## Renamed products you will meet

Older material uses older names. The exam uses the current ones:

| Older name | Current name |
|---|---|
| Azure AI Studio, then Azure AI Foundry | Microsoft Foundry |
| Cognitive Services, then Azure AI services | Foundry Tools |
| Speech service, Language service | Azure Speech and Azure Language in Foundry Tools |
| Azure AI Vision | Azure Vision in Foundry Tools |
| (new) | Azure Content Understanding in Foundry Tools |

When a question says "Foundry Tools", think of the ready-made AI services: Azure Language, Azure Speech, Azure Vision, Azure Content Understanding and others.

## Exam facts

These facts change, so confirm them on the official exam page before you book:

- **Passing score:** 700 on a scaled score from 1 to 1,000.
- **Feature status:** most questions cover generally available (GA) features, but commonly used preview features can appear.
- **Tools:** you should be familiar with REST APIs, SDKs and command-line tools (CLIs).
- **Price:** depends on the country where you take the exam. At the time of writing it was US$99 in the United States. Check the exam page for your country.
- **Validity:** Microsoft fundamentals certifications don't expire, so there is no renewal assessment.
- **Practice:** a free Practice Assessment and an exam sandbox that shows the exam interface are both available from the exam page.

## How the material maps to the domains

The sections follow the two domains:

- **Domain 1:** AI workloads and Microsoft Foundry; how generative AI models work and how to choose and configure one; and responsible AI.
- **Domain 2:** prompts and chat apps with the Foundry SDK; agents; text analysis; speech; computer vision and image generation; and information extraction with Azure Content Understanding.

Each section ends with a 10-question quiz, and most have a guided lab in your own Azure subscription. A final review covers both domains, and two full practice exams let you test yourself under exam conditions.

## Worked example: turning one skill into a plan

Take one skill from domain 2: "Create a lightweight chat client application by using the Foundry SDK." Break it into what you must be able to do:

1. Deploy a model in a Foundry project and note its deployment name.
2. Find the project endpoint on the project's Home page.
3. Connect from Python with `AIProjectClient` and `DefaultAzureCredential`.
4. Send a prompt with the Responses API and read `output_text`.
5. Keep context across turns.

Each of those is a small task you can practise and tick off. Do the same for every bullet in the study guide, and you have a study plan that matches the exam.

## Try it

1. Open the AI-901 exam page on Microsoft Learn and note the current price for your country and the available languages.
2. Open the AI-901 study guide and find the "Skills measured" list.
3. Copy the two domains and their bullets into a notebook or spreadsheet, one row per skill.
4. Take the free Practice Assessment once, before studying, and note your weakest areas.

Nothing is created in Azure, so there is nothing to clean up.

## Exam tips

- Learn the weights: concepts 40–45%, implementation with Microsoft Foundry 55–60%. Spend your time to match.
- Expect current names in questions: Microsoft Foundry, Foundry Tools, Azure Language, Azure Speech, Azure Content Understanding.
- Don't revise classic machine learning topics in depth; they are not listed skills for AI-901.
- Practise in the Foundry portal and in Python; many questions ask which setting, tool or SDK call solves a scenario.
- Check the exam page shortly before you book, because details such as price and languages change.

## Key terms

- **Functional group (domain):** a group of related skills in the study guide, with a weight.
- **Microsoft Foundry:** Azure's platform for building AI apps and agents (formerly Azure AI Foundry).
- **Foundry Tools:** Azure's ready-made AI services, such as Azure Language and Azure Speech (formerly Azure AI services).
- **Scaled score:** a score from 1 to 1,000 where 700 passes, adjusted for question difficulty.
