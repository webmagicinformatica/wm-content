# Developer tools for GenAI apps: Kiro, Amazon Q Developer, AWS Amplify and SageMaker Unified Studio

A small team has two weeks to ship an internal document assistant: a web front end, a Lambda back end that calls Amazon Bedrock, and a way for analysts to try prompts first. They could write every file by hand. Or they could use AWS developer tools that plan the work, write and test code, give them ready-made chat components, and help them read logs when something breaks. Knowing which tool does which job is what the exam checks, along with one rule that never changes: secrets and customer data stay out of coding assistants.

## Kiro: spec-driven development

**Kiro** is an AI development environment from AWS, available as an IDE and a CLI (generally available since November 2025). Its key idea is **spec-driven development**: before writing code, Kiro turns your request into a spec you can review.

- **Requirements**: user stories and acceptance criteria.
- **Design**: architecture, components, data flow.
- **Tasks**: a numbered implementation plan, each task linked to requirements.

You review and edit the spec, then Kiro's agent works through the tasks. Because the plan is written down, it is easier to review, to share with the team, and to keep code and intent in step. Kiro can also use MCP servers for extra tools and context.

## Amazon Q Developer

**Amazon Q Developer** is AWS's generative AI assistant for software development. It helps with code generation, refactoring, writing unit tests, explaining code, and troubleshooting, in the IDE and in the AWS console, where it can help diagnose errors.

Status to remember: **Amazon Q Developer IDE plugins and paid subscriptions reach end of support on 30 April 2027**, and AWS points users to **Kiro**. Learn what Q Developer does, because it still appears in scenarios, but plan new work on Kiro.

## AWS Amplify for GenAI front ends

**AWS Amplify** builds and hosts full-stack web and mobile apps. For GenAI, Amplify provides an AI kit: you declare a conversation or generation route in your back-end definition, connected to a model on Amazon Bedrock, and use ready-made **UI components** (such as a chat conversation component for React) on the front end. Amplify sets up authentication, the API and the IAM permissions, so a team gets a working chat UI connected to Bedrock in far less code. Check the current Amplify documentation for the exact component and schema names.

## Amazon SageMaker Unified Studio

**Amazon SageMaker Unified Studio** is one workspace for data, analytics and AI. It includes Amazon Bedrock capabilities, so a team in a shared **project** can:

- try models and prompts in a playground;
- build chat agent apps with knowledge bases, guardrails and functions;
- share the apps and assets with project members under governed access.

It suits teams that want analysts and developers to build and share GenAI apps without each setting up their own accounts and permissions.

## Troubleshooting with AI help

- **CloudWatch Logs Insights** can generate a query from a plain-language question, such as "count throttling errors every five minutes".
- **AWS X-Ray** traces show the slow or failing hop.
- Coding assistants can explain a stack trace or an error message and suggest a fix. You still verify the fix.

```
fields @timestamp, @message
| filter @message like /ThrottlingException/
| stats count(*) as throttles by bin(5m)
| sort throttles desc
```

This Logs Insights query counts throttling errors in five-minute buckets, so you see when they peaked.

## Keep secrets and customer data out

Coding assistants send your prompt and parts of your code to a service. Treat what you paste as leaving your machine.

- Never paste access keys, passwords, tokens or customer records into a prompt. Use placeholders and synthetic data.
- Keep secrets in AWS Secrets Manager or Parameter Store, never in source files the assistant reads.
- Use the tool's ignore settings to keep sensitive files out of its context, and review every generated change before you commit it.
- Manage access through IAM Identity Center so the organisation controls who uses which tool.

## Worked example

The team uses Kiro to write a spec for the document assistant: requirements ("an analyst can ask about a policy and see the source"), a design (Amplify front end, Lambda, a Bedrock knowledge base) and twelve tasks. Kiro implements the tasks one by one, and the team reviews each diff. The front end uses Amplify's chat component. Analysts test prompts in a SageMaker Unified Studio project first. In testing, a Logs Insights query finds a burst of throttling errors, which leads to adaptive retries in the Lambda code.

## Try it

1. Open CloudWatch in us-east-1, choose **Logs Insights**, and pick any Lambda log group you have.
2. Use the query generator (if shown) to ask "count errors every five minutes", or paste the query above.
3. Run it and read the results. Nothing is created, so there is nothing to clean up.

## Exam tips

- "Plan requirements, design and tasks before code" points to **Kiro** and spec-driven development.
- "Amazon Q Developer IDE plugins" in a planning scenario: end of support on **30 April 2027**, move to **Kiro**.
- "Chat UI connected to Bedrock with little front-end code" points to **AWS Amplify** UI components.
- "Teams build and share GenAI apps in one governed workspace" points to **SageMaker Unified Studio**.
- Never put secrets or customer data in prompts to coding assistants.

## Key terms

- **Spec-driven development**: requirements, design and tasks written before code.
- **AI kit (Amplify)**: back-end routes and UI components for GenAI features.
- **Project (Unified Studio)**: a shared workspace with members and governed access.
- **Logs Insights**: CloudWatch's query language for log data.
