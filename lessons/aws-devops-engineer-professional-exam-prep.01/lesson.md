# The DOP-C02 exam: six domains, 75 questions, 180 minutes

The AWS Certified DevOps Engineer – Professional exam (DOP-C02) checks that you can build and run delivery pipelines, infrastructure as code, resilient systems, monitoring, incident response and security controls on AWS, and choose the best option when several would work. This lesson covers how the exam is delivered, scored and weighted, and how this course maps to it.

## Who it's for

AWS aims the exam at people with **two or more years** of experience provisioning, operating and managing AWS environments, who also write code or scripts and know modern development and operations processes. You don't need an associate certification first, but the Developer or SysOps Administrator associate level is a common stepping stone.

## Format

- **75 questions**: **65 scored** and **10 unscored**. The unscored questions are being trialled for future exams, and they are **not marked**, so treat every question as if it counts.
- **180 minutes**, at a test centre or online with a proctor.
- **Multiple choice** (one correct answer of four) and **multiple response** (two or more correct answers of five or more; the question says how many).
- The fee was **US$300** when this course was written; check the official exam page for the current fee, languages and policies.

## Scoring

- A **scaled score** from **100 to 1,000**; **750** to pass.
- **Compensatory scoring**: you pass on the overall score, not on each domain.
- **No penalty for guessing**: answer every question.

## The six domains

| Domain | Weight |
|---|---|
| 1. SDLC Automation | 22% |
| 2. Configuration Management and IaC | 17% |
| 3. Resilient Cloud Solutions | 15% |
| 4. Monitoring and Logging | 15% |
| 5. Incident and Event Response | 14% |
| 6. Security and Compliance | 17% |

Domain 1 is the largest, but no domain is small: even the smallest is about one question in seven.

## What professional-level questions look like

Questions are long scenarios: a company, its current setup, a problem and a set of **constraints**. Often **several answers would work**; the right one meets **every** constraint. Watch for words such as:

- **least operational overhead**: prefer managed services and built-in features over custom code
- **most cost-effective**: avoid running standby capacity you don't need
- **minimal downtime** or **no data loss**: rules out simple approaches such as backup and restore
- **fewest changes** to the existing setup

## Out of scope

The exam guide lists things it doesn't test: advanced networking (such as routing protocols), deep security recommendations for developers, database query and design work, and full-stack application code. You still need to know how these services fit into a pipeline or an architecture.

## What has changed since the guide was written

The exam guide is older than some service changes. This course teaches the current state:

- **AWS OpsWorks** reached end of life in May 2024; configuration management uses Systems Manager.
- **AWS Systems Manager Incident Manager** closed to new customers in November 2025; incident response uses OpsCenter, CloudWatch and partner tools.
- **Amazon CodeGuru Security** was discontinued in November 2025; code scanning uses Amazon Inspector code security.
- **Amazon ECS** gained native blue/green, linear and canary deployments in 2025.

If an exam answer depends on an older service, think about what the question is really testing.

## How this course maps to the exam

The sections follow the domains in order: pipelines, testing, artifacts and deployments (Domain 1); infrastructure as code, multi-account governance and configuration management (Domain 2); availability, scaling and disaster recovery (Domain 3); metrics, logs, tracing and events (Domains 4 and 5); troubleshooting and root cause analysis (Domain 5); and identity, security controls and security monitoring (Domain 6). The final section reviews everything, and two full practice exams test you at the real length.

## Exam tips

- Read the **last sentence** of the question first: it tells you what is being asked.
- Underline the **constraint words** and drop any answer that breaks one of them.
- Flag long questions, answer them with your best guess, and come back if time allows.

## Key terms

- **Scaled score**: your result converted to a 100–1,000 scale so different exam forms are comparable.
- **Compensatory scoring**: strong domains can make up for weaker ones.
- **Unscored question**: a trial question that doesn't count and isn't marked.
- **Constraint**: a requirement in the scenario that the right answer must meet.
