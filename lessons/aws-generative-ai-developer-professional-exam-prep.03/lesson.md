# Designing GenAI solutions on AWS: the reference stack and the Well-Architected Generative AI Lens

An insurance company asks for "a chatbot for our agents". Two weeks later the team has a demo that answers well in a meeting room, then falls over in production: it is slow at peak hours, it invents policy details, nobody can say what it costs per call, and the compliance team asks where customer data goes. None of those problems is about the model alone. They are architecture problems, and the exam tests whether you can design for them from the start.

## The layers of a GenAI application

Most generative AI applications on AWS share the same layers. Naming them helps you see which requirement each component answers.

| Layer | Typical AWS choices | Job |
|---|---|---|
| Users and channels | Web, mobile, chat, contact centre | Where requests come from |
| API layer | Amazon API Gateway | Authentication, throttling, request validation |
| Orchestration | AWS Lambda, AWS Step Functions, agents | Business logic, multi-step flows, tool calls |
| Foundation models | Amazon Bedrock, Amazon SageMaker AI | Text, image and embedding generation |
| Knowledge | Vector stores such as Amazon OpenSearch Service, Amazon Bedrock Knowledge Bases | Grounding answers in your own data |
| Safety | Amazon Bedrock Guardrails | Filtering harmful input and output, masking PII |
| Observability | Amazon CloudWatch, AWS X-Ray, AWS CloudTrail | Metrics, logs, traces, audit |

A request typically enters through API Gateway, a Lambda function retrieves context from a vector store, calls a model on Amazon Bedrock with a guardrail attached, and writes metrics and logs to CloudWatch. Step Functions takes over when the work has several steps, waits or human approvals.

## Requirements that drive the design

Start from the constraints, not from a favourite service:

- **Latency**: does the user wait for the answer? Streaming, smaller models and caching matter.
- **Cost per request**: tokens in and out, retrieval calls, and how many requests a day.
- **Data residency**: which Regions may process the data; this limits model and cross-Region choices.
- **Accuracy and grounding**: must answers cite company documents? That points to retrieval-augmented generation (RAG).
- **Scale**: steady or spiky traffic, and quotas for requests and tokens per minute.
- **Compliance**: audit trails, retention, encryption and who may see which data.

Write each requirement as something you can measure, such as "first words on screen within two seconds" or "every answer cites a source document".

## Proof of concept first

Before a full build, prove the idea with a small **proof of concept (PoC)** on Amazon Bedrock. A good PoC is short, uses real questions from real users, and is judged on four things agreed in advance:

1. **Quality**: are answers correct and grounded? Experts rate a sample.
2. **Latency**: time to first token and total time.
3. **Cost**: tokens per request multiplied by expected volume.
4. **Business value**: minutes saved, calls resolved, errors avoided.

Amazon Bedrock suits a PoC because you can try several models through one API with no infrastructure to manage, then keep the winning design.

## The Well-Architected Generative AI Lens

The **AWS Well-Architected Framework** describes best practices in six pillars: operational excellence, security, reliability, performance efficiency, cost optimization and sustainability. The **Generative AI Lens** applies those pillars to generative AI workloads, across their lifecycle from scoping and model selection to deployment and continuous improvement.

In the **AWS Well-Architected Tool**, you define a workload, apply the Generative AI Lens, and answer its questions. The tool records high and medium risks and gives you an improvement plan. Teams use it for design reviews before launch and again at regular intervals.

The lens also encourages **standardized components** so that every team builds the same way: infrastructure as code modules (AWS CDK or AWS CloudFormation), approved architecture templates, and shared prompt libraries. When ten teams reuse one reviewed module for "Lambda plus Bedrock plus guardrail plus logging", ten applications inherit the same controls.

## Build vs buy

| Need | Managed Bedrock feature | Build it yourself |
|---|---|---|
| RAG | Amazon Bedrock Knowledge Bases | Your own chunking, embedding and OpenSearch pipeline |
| Safety | Amazon Bedrock Guardrails | Custom moderation in Lambda |
| Agents | Amazon Bedrock AgentCore | Self-hosted agent framework on containers |

Choose managed features when speed and low operational effort matter most. Build your own when you need control the managed feature does not give, such as a custom ranking step, and accept the extra work.

## Worked example

The insurer's requirements: answers grounded in policy documents, data processed in one Region, a few seconds per answer, a cost ceiling per conversation. The design: API Gateway and Lambda, Amazon Bedrock Knowledge Bases for retrieval, a Bedrock model with a guardrail that masks customer PII, and CloudWatch dashboards for latency, tokens and cost. A two-week PoC with fifty real agent questions compares two models on the four scorecard measures, and the Generative AI Lens review flags one high risk before launch: no plan for model version changes.

## Try it

1. Open the **AWS Well-Architected Tool** in the console and choose **Define workload**.
2. Name it `genai-design-review`, pick any Region and environment, and on the lenses step add the Generative AI Lens if it is offered (check the current documentation for lens names).
3. Read the first few questions without answering all of them.
4. Clean up: delete the workload from the workloads list.

## Exam tips

- "Validate feasibility and business value before full deployment" points to a **PoC on Amazon Bedrock** with agreed metrics.
- "Consistent implementation across many teams" points to the **Well-Architected Generative AI Lens** and reusable components such as IaC modules and prompt templates.
- Read the requirement words: latency, residency, grounding or cost usually decide between two plausible designs.
- When an option needs less operational effort and meets every requirement, the managed Bedrock feature usually wins.

## Key terms

- **Reference stack**: the common layers of a GenAI application, from channel to observability.
- **Proof of concept (PoC)**: a small, time-boxed build that tests feasibility against agreed measures.
- **Generative AI Lens**: Well-Architected guidance for generative AI workloads, applied in the AWS Well-Architected Tool.
- **Grounding**: basing an answer on supplied source content rather than the model's memory.
