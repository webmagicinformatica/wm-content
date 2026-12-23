# The AIP-C01 exam: five domains, 75 questions, 180 minutes

Imagine a question like this: a support chatbot built on Amazon Bedrock is slow at peak times, some answers are wrong, and finance wants to know what each team spends. Which two changes fix the most for the least effort? That is the style of the AWS Certified Generative AI Developer - Professional exam, code **AIP-C01**. It does not ask you to recite definitions. It gives you a situation with constraints and asks you to pick the design that balances cost, latency, quality, security and operational effort.

Before you study a single service, it pays to know exactly how the exam is built.

## Who the exam is for

AWS writes the exam for people who already work as generative AI developers and integrate foundation models (FMs) into applications and business workflows. The guide describes the target candidate as someone with:

- 2 or more years of building production-grade applications on AWS or with open-source technologies
- general AI/ML or data engineering experience
- 1 year of hands-on experience implementing generative AI solutions

That is a recommendation, not an entry rule. Earlier certifications such as AWS Certified AI Practitioner help, but none is required.

## Format and scoring

| Item | What to expect |
|---|---|
| Questions | 75 in total: 65 scored and 10 unscored |
| Unscored questions | Not marked, so treat every question as if it counts |
| Time | 180 minutes |
| Question types | Multiple choice (one correct answer of four) and multiple response (two or more correct of five or more options) |
| Score | Scaled from 100 to 1,000; 750 is a pass |
| Scoring model | Compensatory: you need the total, not a pass in each domain |
| Guessing | No penalty; an unanswered question counts as wrong |

Two rules matter most on the day. First, a **multiple response** question only scores when you choose **all** the correct options and nothing else; there is no partial credit. Second, because there is no penalty for guessing, never leave a question blank.

## The five domains

The scored content is split into five domains with fixed weights:

| Domain | Name | Weight |
|---|---|---|
| D1 | Foundation Model Integration, Data Management, and Compliance | 31% |
| D2 | Implementation and Integration | 26% |
| D3 | AI Safety, Security, and Governance | 20% |
| D4 | Operational Efficiency and Optimization for GenAI Applications | 12% |
| D5 | Testing, Validation, and Troubleshooting | 11% |

Domains 1 and 2 together are more than half the exam.

## What is out of scope

The guide states that the candidate is **not** expected to do model development and training, advanced ML techniques, or data and feature engineering. You will see fine-tuning and customization as deployment and lifecycle decisions, but you will not be asked to design a training algorithm. If an answer option drifts into building your own model from scratch, it is usually a distractor.

## A 2025 exam in a 2026 world

The exam guide was written in 2025, and AWS has moved since then. Some services it names are now closed to new customers, while existing customers keep them:

- **Amazon Bedrock Agents** is now Amazon Bedrock Agents Classic; AWS recommends Amazon Bedrock AgentCore for new work.
- **Amazon Q Business** and **Amazon Kendra** are in maintenance; the path forward is Amazon Quick.
- **SageMaker Clarify**, SageMaker Model Monitor, SageMaker Ground Truth and Amazon Augmented AI are in maintenance.

Questions can still describe these services, because the ideas they test (action groups, enterprise search, bias metrics, human review) have not changed. You will learn the tested idea first, then today's status.

## Booking the exam

At the time of writing the fee is US$300 (see the AWS exam pricing page for your local currency). You take it at a Pearson VUE test centre or online with a remote proctor, in English, Japanese, Korean or Simplified Chinese. The certification is valid for 3 years. Fees, languages and policies change, so check the official certification page before you book.

## How the study path maps to the domains

- **Domain 1**: foundation models on Amazon Bedrock, preparing data, embeddings and vector stores, retrieval with Knowledge Bases, and prompt engineering.
- **Domain 2**: inference and deployment options, agentic AI with tools and MCP, and enterprise integration.
- **Domain 3**: guardrails and defence in depth, data security, privacy and governance.
- **Domain 4**: cost and performance optimization, monitoring and observability.
- **Domain 5**: evaluating GenAI systems and troubleshooting.

Each topic area ends with a 10-question quiz, most have a short hands-on lab in your own AWS account, and the exam strategy review ends with two full practice exams that follow the domain weights.

## Worked example: a time and question budget

180 minutes for 75 questions is 2.4 minutes per question. A sensible plan: a first pass at about 2 minutes each, flagging anything that takes longer, which leaves around 30 minutes to return to flagged questions. With 65 scored questions, Domain 1 at 31% is roughly 20 scored questions, and Domain 5 at 11% is roughly 7. That is why study time should follow the weights, not your favourite topics.

## Try it

1. Open the official AWS Certified Generative AI Developer - Professional certification page and download the exam guide.
2. Find the five domain weights and check them against the table above.
3. Read the task statements of Domain 1 and mark each one as "know it", "heard of it" or "new to me".
4. Keep that list; you will use it to plan your study.

## Exam tips

- Multiple response questions score only when every correct option is chosen; read the prompt for "choose two" or "choose three".
- Answer every question: there is no penalty for guessing and blanks count as wrong.
- Scoring is compensatory, so a weak domain can be balanced by a strong one, but Domains 1 and 2 decide most of the result.
- Options about training a model from scratch or feature engineering are out of scope and usually wrong.
- When a question names a service now closed to new customers, answer from the concept it tests.

## Key terms

- **Scaled score**: your result converted to a 100 to 1,000 scale; 750 passes.
- **Compensatory scoring**: only the overall score must pass, not each domain.
- **Unscored questions**: 10 questions AWS uses to trial new content; they are not identified.
- **Multiple response**: a question with two or more correct options, all of which must be chosen.
- **Domain weight**: the share of scored content that comes from a domain.
