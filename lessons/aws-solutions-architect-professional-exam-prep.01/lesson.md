# The SAP-C03 exam: five domains, 75 questions, 180 minutes

The **AWS Certified Solutions Architect – Professional** exam tests whether you can design and improve complex solutions across many applications and many AWS accounts. Its current version is **SAP-C03**. This lesson covers how the exam works, what changed from SAP-C02, and how this course maps to it.

## Who the exam is for

The target candidate has **two or more years** of experience designing and deploying solutions on AWS, and guides architecture decisions across an organization: multi-account structures, hybrid networks, migrations, security controls, cost and operations. It is the professional step after the Associate-level architect exam, although that exam is not a formal prerequisite.

## Format and scoring

- **75 questions**: 65 scored and **10 unscored** questions that AWS is testing for future use. Unscored questions are not marked, so treat every question as if it counts.
- **Multiple choice** (one correct answer) and **multiple response** (two or more correct answers; the question says how many).
- **180 minutes**, which is about **2 minutes 24 seconds per question**. Professional questions are long, so pacing matters.
- A **scaled score from 100 to 1,000**; **750 passes**.
- **Compensatory scoring**: you pass on the overall score, not on each domain.
- **No penalty for guessing**, so never leave a question blank.
- The fee is **US$300**, and the certification is valid for **three years**. Check the official certification page before you book, because fees and policies can change.

## What changed from SAP-C02

**SAP-C03 replaced SAP-C02 on 17 November 2026.** SAP-C02 had four domains organized around the kind of work (new solutions, existing solutions, migration). SAP-C03 has **five domains organized around the Well-Architected pillars**:

| Domain | Weight |
|---|---|
| 1. Architecture Design and Implementation Built for the Cloud | 25% |
| 2. Security, Compliance, and Governance | 25% |
| 3. Cost-Optimized Architecture Design | 15% |
| 4. Resilience, Migration, and Business Continuity | 15% |
| 5. Operational Excellence and Automation | 20% |

New or much stronger topics include **AI and ML integration** (Amazon Bedrock, Amazon Bedrock AgentCore, SageMaker AI endpoints) with **responsible AI controls**, **Amazon VPC Lattice**, **IPv6**, **lakehouse** data designs, **post-quantum cryptography**, **data residency**, **chaos engineering**, **policy as code** and **service level objectives**.

Out of scope: deep operating-system knowledge, model training and data science, forensic investigation, and writing or debugging application code.

## How to read a professional question

Several answers will look valid. The deciding detail is usually a **constraint word**: *LEAST operational overhead*, *MOST cost-effective*, *fewest changes*, *without downtime*. Read the last sentence first, underline the constraints, then read the scenario, then remove answers that break any constraint.

## How this course maps to the domains

- **Domain 1**: containers, event-driven and serverless design, data and lakehouses, AI integration, and VPC Lattice and IPv6 networking.
- **Domain 2**: identity across accounts, governance and guardrails, encryption and post-quantum cryptography, data perimeters.
- **Domain 3**: cost visibility, purchase options and chargeback.
- **Domain 4**: migration, disaster recovery and resilience testing.
- **Domain 5**: infrastructure as code, pipelines, observability and SLOs, and safe automation.

Each section ends with a quiz, many have a hands-on lab, and the course ends with **two full practice exams of 75 questions** weighted like the real one.

## A worked example

A learner with three weeks left plans like this: one section a day with its quiz, labs on weekends, the first practice exam at the end of week two, a gap list from every wrong answer, and the second practice exam three days before the real one.

## Try it

1. Open the official exam guide for SAP-C03 and find the five domains and their weights.
2. Rate yourself from 1 to 5 on each domain.
3. Write your exam date and work back one section a day.

## Exam tips

- 75 questions in 180 minutes: about **2 minutes 24 seconds** each. Flag long questions and come back.
- **750** passes, scoring is **compensatory**, and there is **no penalty for guessing**.
- Read the **constraint words** before the scenario.

## Key terms

- **Unscored question:** a question AWS is trying out; it doesn't count and isn't marked.
- **Compensatory scoring:** passing depends on the total score, not each domain.
- **Constraint word:** the phrase in a question, such as LEAST operational overhead, that decides between valid designs.
