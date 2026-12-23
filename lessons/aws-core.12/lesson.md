# AWS Support plans: Basic, Business Support+, Enterprise and Unified Operations

It is two in the morning and your online shop is down. Customers can't pay. Can you phone an AWS engineer right now, or do you search the documentation and hope? The answer depends on your **AWS Support plan**. Think of support plans like hospital cover: everyone gets the emergency room, and higher plans add a personal doctor and faster appointments.

## The current plans

AWS changed its support plans in late 2025. The plans you can choose today are:

| Plan | Who it suits | Key features |
|---|---|---|
| **Basic Support** | Every account, included | Account and billing help, documentation, whitepapers, AWS re:Post, the AWS Health Dashboard, core AWS Trusted Advisor checks |
| **AWS Business Support+** | Production workloads | 24/7 access to AWS experts by phone, chat and email; AI-powered help; the full set of Trusted Advisor checks; fast response for business-critical systems |
| **AWS Enterprise Support** | Business-critical and large workloads | A designated technical account manager (TAM); faster response; proactive guidance; Trusted Advisor Priority |
| **AWS Unified Operations** | The most critical workloads | The highest tier: 24/7 workload monitoring and incident management engineers who respond within minutes |

## Response times

Response times are measured for the most urgent cases. At the time of writing:

- **AWS Business Support+**: under **30 minutes** for a business-critical system down.
- **AWS Enterprise Support**: under **15 minutes** for a business-critical system down.
- **AWS Unified Operations**: incident management engineers respond within about **5 minutes** for the most critical cases.

Prices start from a monthly minimum per account and otherwise depend on your AWS spend. Response times and prices change, so **check the current plan comparison page** before you choose.

## What changed

**Developer Support**, **Business Support** and **Enterprise On-Ramp** closed to new subscriptions on **2 December 2025** and end on **1 January 2027** (they remain available in AWS GovCloud (US)). Older study material may still list them, so recognise the names but choose from the current plans.

## The technical account manager

A **technical account manager (TAM)** is a named AWS contact who learns your environment, gives proactive guidance on architecture and operations, and coordinates help during events. A designated TAM comes with **AWS Enterprise Support** and above.

## Opening a case in the AWS Support Center

The **AWS Support Center** in the AWS Management Console is where you open and track cases.

- **Account and billing cases**: available on **every plan**, including Basic, at no charge.
- **Technical cases**: need a **paid plan**.
- When you open a technical case you choose a **severity**, from general guidance up to business-critical system down. The severity sets the target response time for your plan.

## Choosing a plan

| Situation | Plan |
|---|---|
| Learning or experimenting, no production | Basic Support |
| Production workloads that need 24/7 expert help | AWS Business Support+ |
| Business-critical workloads that need a TAM and proactive guidance | AWS Enterprise Support |
| Mission-critical workloads that need monitoring and incident engineers | AWS Unified Operations |

## Worked example

A start-up has a test account on **Basic Support**. When its shop goes live, it moves the production account to **AWS Business Support+** so that a production outage at night can reach an AWS expert by phone quickly. Two years later, with many teams and strict uptime targets, it moves to **AWS Enterprise Support** for a TAM and proactive reviews.

## Try it

1. In the AWS Management Console, open **Support Center** from the help menu (the question mark icon).
2. Choose **Create case** and look at the case types offered on your plan. Cancel before submitting.
3. Open the AWS Support plans comparison page on the AWS website and compare the plans. Nothing was created, so there is nothing to clean up.

## Exam tips

- Every account has **Basic Support**, with account and billing help and core Trusted Advisor checks.
- A **designated TAM** points to **AWS Enterprise Support** (or higher).
- 24/7 phone, chat and email access to AWS experts starts with **AWS Business Support+**.
- The full set of Trusted Advisor checks needs Business Support+ or higher.
- Check the current plan page for response times and prices; they change.

## Key terms

- **Support plan**: the level of technical help AWS gives an account.
- **Technical account manager (TAM)**: a named AWS contact giving proactive guidance.
- **Severity**: how urgent a support case is, which sets its target response time.
- **AWS Support Center**: the console page for opening and tracking cases.
- **Business-critical system down**: the most urgent case severity on most plans.
