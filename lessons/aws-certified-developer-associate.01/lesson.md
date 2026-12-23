# The DVA-C03 exam: four domains, 65 questions, 130 minutes

You build things on AWS: a Lambda function behind an API, a queue, a DynamoDB table, a pipeline that deploys it all. The **AWS Certified Developer – Associate** exam checks that you can do that well: pick the right service and feature for a developer task, secure it, deploy it, and fix it when it breaks. Since **1 December 2026** the exam is **DVA-C03**. Knowing exactly how it works lets you plan your study and your time on the day.

## Who it's for

The exam is for developers with about **one year of hands-on experience** building and maintaining applications on AWS, in at least one high-level programming language. The current version also expects you to use **AI-assisted development tools** sensibly, and to build applications that call AI services such as Amazon Bedrock.

## The format

| Item | Detail |
|---|---|
| Questions | 65: 50 scored and 15 unscored (you can't tell which) |
| Time | 130 minutes |
| Question types | Multiple choice (one correct answer) and multiple response (two or more correct; you must pick every correct option to score) |
| Score | Scaled 100 to 1,000; **720** to pass |
| Scoring | Compensatory: you pass on your total, not per domain |
| Guessing | No penalty, so answer every question |

## The four domains

| Domain | Weight |
|---|---|
| 1. Development with AWS Services | 30% |
| 2. Security | 26% |
| 3. Testing and Deployment | 22% |
| 4. Troubleshooting and Optimization | 22% |

Domain 1 covers Lambda, API Gateway, messaging (SQS, SNS, EventBridge, Step Functions, Kinesis), DynamoDB and other data stores, SDKs and application patterns, and AI services in applications. Domain 2 covers authentication and authorization, encryption, secrets and sensitive data, and securing AI. Domain 3 covers packaging, configuration, testing and CI/CD. Domain 4 covers logging, metrics, tracing, root cause analysis and performance.

## What changed from DVA-C02

DVA-C02 was retired on **30 November 2026**. DVA-C03 adds:

- a new Security task on **securing applications that use AI services** (access to models, data privacy, agent permissions, AI logs);
- **AI-assisted development**, testing and troubleshooting skills;
- more on **presigned URLs**, **container images** and **container deployments**.

## Out of scope

The exam doesn't ask you to design full architectures or CI/CD pipelines, administer IAM users, servers or networks, choose between foundation models, or design RAG or guardrail frameworks. Those belong to other certifications.

## Booking

- Fee: **US$150** at the time of writing (check the official certification page for your country's price and any taxes).
- At a **Pearson VUE** test centre or **online** with a proctor.
- Offered in English, Japanese, Korean, Portuguese (Brazil), Simplified Chinese and Spanish (Latin America).
- Valid for **3 years**.

## How to use the material

Each section follows the domains: development topics first (Lambda, APIs, messaging, data), then identity, encryption and AI security, then packaging, testing and CI/CD, and finally monitoring, troubleshooting and optimization. Each section ends with a 10-question quiz, most have a hands-on lab, and there are **two full practice exams** of 65 questions weighted like the real one.

## Worked example

A learner has 6 weeks. With the weights, they plan roughly 2 weeks for Domain 1, 1.5 for Domain 2, and a week each for Domains 3 and 4, leaving the last half week for the two practice exams and their weak areas. They book the exam for the end of week 6 so the date is fixed.

## Try it

1. Open the official DVA-C03 exam guide and find the task statements for Domain 2.
2. Mark each task 1 to 3 for how confident you feel today.
3. Nothing to clean up; keep the list and update it after each section's quiz.

## Exam tips

- Answer every question: there is no penalty for guessing.
- In multiple response questions, the stem says how many to pick; you need all of them.
- Expect scenario questions with words such as **least operational overhead** or **most cost-effective**; they decide between two valid answers.
- 130 minutes for 65 questions is 2 minutes each; flag long ones and come back.

## Key terms

- **Scaled score**: a score from 100 to 1,000 that adjusts for question difficulty.
- **Compensatory scoring**: strong domains can make up for weaker ones.
- **Unscored question**: a trial question that doesn't count.
- **Multiple response**: a question with two or more correct answers.
