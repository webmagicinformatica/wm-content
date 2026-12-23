# Capstone: a production help-desk assistant on Amazon Bedrock, and what to learn next

You have built every piece of the Ridgeway Gear assistant on its own: prompts, Converse calls, tool use, a knowledge base, an agent, a guardrail, evaluations, logging and cost tags. A real launch needs them working together, with nothing forgotten. This page assembles the full architecture, walks through a production checklist and points to what to learn next.

## The architecture

One customer request travels through these parts:

1. **Front end**: a web or chat widget on the Ridgeway Gear site.
2. **API**: an AWS Lambda function or a container that authenticates the customer and forwards the message.
3. **Agent**: an Amazon Bedrock AgentCore agent (a harness, or Strands Agents code on AgentCore Runtime) with a **pinned model** and a **versioned system prompt**.
4. **Tools through AgentCore Gateway**: the order API (a Lambda function) and the **Managed Knowledge Base** with the help documents. Policy at the Gateway checks every tool call. No single part holds all the trust: Identity, Policy, the guardrail and IAM each check something different.
5. **Guardrail**: `ridgeway-guard`, a pinned version, on every model call.
6. **AgentCore Memory**: session events and long-term customer context, scoped by actor ID.

## Operations around it

- **Observability**: model invocation logging and AgentCore Observability traces in Amazon CloudWatch.
- **Alarms**: throttles, error rates, token spikes and agent quality scores.
- **Evaluation**: the test set runs before every change to the prompt, model, tools or knowledge base.
- **Cost**: an application inference profile with a `project=ridgeway` cost allocation tag, and an AWS Budgets alert.

## The production checklist

| Area | Check |
|---|---|
| Access | Least-privilege IAM roles; scoped model ARNs; a guardrail required by condition key |
| Safety | Guardrail version pinned; Policy rules at the Gateway; human approval for refunds |
| Prompts | System prompt versioned; the version is logged with every response |
| Models | Model ID in configuration; lifecycle notices watched; a replacement tested before Legacy ends |
| Capacity | Quotas checked; retries with backoff; a fallback model evaluated |
| Data | Invocation logs restricted, encrypted and given a retention period |
| Cost | Budgets and tags in place; no idle Provisioned Throughput, endpoints or test resources |
| Quality | Test set passes; online evaluation and alarms running |

Walk through it before launch and again after every significant change. An unticked item is a known risk, not a detail.

## Worked example: one request, end to end

A customer asks, "Where's order RG-1042, and can I return the boots?"

1. The API checks the customer's sign-in and calls the agent with a session ID and the customer's actor ID.
2. The agent loads context from Memory and calls the model with the guardrail attached.
3. The model asks for the order tool; Policy allows it because the customer owns the order. The Gateway calls the order Lambda function.
4. The model asks for the knowledge base; the Gateway returns the returns policy passage.
5. The answer passes the guardrail, the trace lands in CloudWatch, and the token use is tagged to the project.

Every step is something you already built and tested on its own. Production is mostly about making sure none of them is skipped.

## Clean up what you built

Lab resources should not outlive the labs. Remove the knowledge base and its bucket, the guardrail, the prompt, the application inference profile, the alarm, the log group and the AgentCore project, and check that no Provisioned Throughput or Marketplace endpoint is left. Keep the budget alert.

## What to learn next

- **AWS Certified AI Practitioner (AIF-C01)**: the foundations of AI and generative AI on AWS, useful for anyone who works with these systems.
- **AWS Certified Generative AI Developer - Professional (AIP-C01)**: deeper build skills for developers designing and running generative AI applications.
- **AgentCore samples** and the **Strands Agents documentation**: working examples to adapt for your own agents.

And keep checking the model catalog, the documentation and the pricing pages: the patterns stay, but the details change every month.

## Try it

1. Draw the architecture above for an assistant at your own work, one box per service.
2. Copy the checklist and mark each item done, not done or not needed.
3. If you still have lab resources, run the clean-up steps above.

## Common mistakes

- Launching with the guardrail attached to some paths but not all.
- Prompts and models changed without rerunning the test set.
- No owner for alarms, so they fire and nobody looks.
- Test resources left running after the launch.

## Key terms

- **Reference architecture**: a proven arrangement of services for a common job.
- **Production checklist**: the controls that must be in place before and after launch.
- **Pinned version**: a fixed version of a model, prompt or guardrail that changes only on purpose.
- **AIF-C01 / AIP-C01**: AWS certification exams for AI foundations and professional generative AI development.
