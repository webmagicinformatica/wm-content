# The AWS generative AI stack: SageMaker JumpStart, Amazon Quick, Kiro, Strands Agents and AgentCore

Picture three teams in one company. Analysts want answers from their business data. Developers want to build a support agent. A data science team wants to fine-tune an open model. All three say "generative AI", but each needs a different AWS service. A simple map helps you match a team's need to the right one.

## Why a map helps

AWS offers many generative AI services, and their names do not tell you who they are for. If you sort them into layers, the choice becomes much easier. You ask two questions:

- **Who will use it?** Business users, developers or machine learning (ML) teams.
- **How much control do they need?** A ready tool, a way to build their own app, or full control of the model and the hardware.

## The three layers

| Layer | What it is | Services | Typical users |
|---|---|---|---|
| Applications | Ready-to-use tools; users don't build with models directly | Amazon Quick, Kiro, AWS Transform | Business users, developers |
| Building tools | Build your own AI applications and agents on foundation models | Amazon Bedrock (with Amazon Nova), Strands Agents, Amazon Bedrock AgentCore | Developers |
| Infrastructure | Full control of models, training and compute | Amazon SageMaker AI, SageMaker JumpStart | ML teams |

The higher the layer, the less you manage. The lower the layer, the more control you have, and the more work you take on.

## Building tools: Bedrock, Nova, Strands Agents and AgentCore

A **foundation model** is a large model pre-trained on broad data that can handle many tasks.

- **Amazon Bedrock** gives you foundation models from Amazon and other providers through one API. There are no servers to manage, and you pay per use (per token for on-demand calls).
- **Amazon Nova** is Amazon's own family of foundation models, available on Bedrock. It includes Nova Micro (text only), Nova Lite and Nova Pro (text, image and video in, text out), and newer generations such as Nova 2 Lite; the line-up changes, so check the current model catalog. Nova is a model family, not a tool for building apps.
- **Strands Agents** is an open-source SDK (software development kit) for building agents in code. An agent uses a model and a set of tools; Strands can use tools reached through the Model Context Protocol (MCP), and it works with models on Bedrock and from other providers.
- **Amazon Bedrock AgentCore** is about running agents, not writing them. It is a set of services to run and operate agents securely at scale, and it works with any agent framework and any model. Its services include a runtime to host agents, memory, a gateway that turns your APIs into tools, identity, observability and policy controls. Check the current AgentCore documentation for the full list.

To see what "building an agent in code" means, here is a minimal Strands Agents example in Python. It needs Python, AWS credentials, access to the Nova Lite model in Amazon Bedrock and a Region where that model is offered, such as us-east-1. Check the Strands Agents documentation for current setup steps.

```bash
pip install strands-agents
```

```python
from strands import Agent

agent = Agent(model="us.amazon.nova-lite-v1:0")
agent("Explain a vector database in two sentences.")
```

When it runs, the agent's answer prints in your terminal as the model writes it.

## Infrastructure: SageMaker AI and SageMaker JumpStart

**Amazon SageMaker AI** covers the whole machine learning lifecycle, from preparing data to training, deploying and monitoring models.

**SageMaker JumpStart** is a hub inside SageMaker AI with pre-trained models, including open-source foundation models (for example from Hugging Face). You can:

- fine-tune a JumpStart model on your own data;
- deploy it to an **endpoint** (a hosted model that answers requests) in your own account;
- choose the instance types it runs on, and pay for them while they run.

That is more work than calling Bedrock, but you get full control over the model, the hardware and how it is served.

## Applications: Amazon Quick, Kiro and AWS Transform

- **Amazon Quick** brings AI-powered business intelligence, research and agents to business users such as analysts and managers. They can ask questions about their business data in plain language. Its feature list grows over time, so check the current documentation for what it includes today.
- **Kiro** is an AI-assisted development environment for developers. You describe what you want, and Kiro helps turn it into a **spec** (requirements, a design and tasks), and then into working code.
- **AWS Transform**, in one line: it uses AI agents to help migrate and modernise older applications and workloads.

## Bedrock or SageMaker JumpStart?

Both give you foundation models, so they are easy to mix up. The difference is who runs the model.

| | Amazon Bedrock | SageMaker JumpStart |
|---|---|---|
| Who runs the model | AWS (serverless, one API) | You, on your own endpoint |
| How you pay | Per token | For instances while they run |
| Skills needed | No ML skills needed | ML skills help |
| Best for | The fastest start | The most control |

## Worked example: one company, three teams

1. **Analysts** want answers from business data without building anything. They use **Amazon Quick**.
2. **Developers** want a support agent. They write it in code with **Strands Agents**, and the agent calls a **Nova** model on **Amazon Bedrock**. When the agent is ready for real users, they run it on **AgentCore**, which handles hosting, memory, identity and observability.
3. **Data scientists** want to fine-tune an open model and control where it runs. They use **SageMaker JumpStart** and their own endpoint.

## Try it

This tour creates nothing that costs money, as long as you don't deploy anything.

1. Sign in to the AWS console and pick a Region where Amazon Bedrock is available, such as US East (N. Virginia) us-east-1.
2. Open **Amazon Bedrock** and find the model catalog. Filter by the provider **Amazon** and note the Nova models and what each takes in and produces. Console labels change; check the current Bedrock documentation if a menu looks different.
3. Open **Amazon SageMaker AI** and find **JumpStart**. Open one model's card and read its provider, licence and tasks. Do not click Deploy: an endpoint bills while it runs. If the console asks you to create a domain first, stop and read the JumpStart documentation instead.
4. Use the console search bar to find **Amazon Bedrock AgentCore** and read its overview of services.
5. Read the official documentation pages for Amazon Quick, Kiro and Strands Agents.
6. Write a small table with four columns: team, need, layer and service. Fill it in for the three teams in the worked example and one team from your own work.
7. Clean up: nothing was created if you followed the steps. If you did create a SageMaker AI domain, delete its apps and spaces, then its user profiles, then the domain, following "Delete a domain" in the current documentation.

## Exam tips

- "No ML expertise", "managed", "serverless" or "pay per token" point to **Amazon Bedrock**. "Open-source model", "own endpoint", "choose the instances" or "full control" point to **SageMaker JumpStart** in SageMaker AI.
- Business users and AI-powered business intelligence point to **Amazon Quick**. Developers building software from specs point to **Kiro**.
- Building an agent in code with an open-source SDK is **Strands Agents**; running and securing agents at scale (runtime, memory, gateway, identity) is **Amazon Bedrock AgentCore**. Don't swap them.
- **Amazon Nova** is a family of models on Bedrock, not a service for building apps or agents.
- Migration and modernisation with AI agents points to **AWS Transform**.

## Key terms

- **Foundation model**: a large model pre-trained on broad data and adapted to many tasks.
- **SDK (software development kit)**: a library and tools for building software in code.
- **Endpoint**: a hosted model in your account that answers requests; you pay for its instances while it runs.
- **Spec**: a written description of a feature (requirements, design and tasks) that Kiro helps turn into code.
- **Agent**: a system that uses a model and tools to work toward a goal.
