# Architecting generative AI on AWS: multi-account Amazon Bedrock, RAG and agents

Six teams in one company have each built a chatbot. Each one calls Amazon Bedrock from its own account, with its own choice of model, its own logging and no shared view of cost. Then the security team asks three questions: which models are in use, does any data leave the Region, and how much does each team spend? Nobody can answer. Generative AI needs the same architecture thinking as any other shared platform.

## Three integration patterns

| Pattern | How it works | Good for |
|---|---|---|
| Direct calls | The application calls Amazon Bedrock with the AWS SDK from its own account | A few teams, simple needs |
| Central AI gateway | A shared platform account exposes Amazon API Gateway (often with AWS Lambda) in front of Bedrock | One place for logging, guardrails, model choice and quotas |
| Per-team access, central rules | Each team calls Bedrock in its own account, while the organization enforces rules with SCPs and policies | Many teams that need independence |

Most large organizations combine the last two: a shared platform for common services, and organization-wide rules for everyone.

## Multi-account building blocks

- **A shared AI platform account** hosts common pieces: the gateway, knowledge bases, vector stores and agent runtimes. Workload accounts reach it through **cross-account IAM roles** or the gateway's API.
- **Application inference profiles** are profiles you create for a model, tag with a team or project, and call instead of the model ID. Usage and cost then show up per profile, so you can see each team's token use and bill it back.
- **Service control policies (SCPs)** in AWS Organizations can deny Bedrock calls to models that are not on an approved list, and deny any use outside approved Regions.
- **Guardrails enforced across accounts**: a Bedrock policy in AWS Organizations can apply a chosen guardrail to model calls in member accounts. Check the current documentation for supported features.

## Keeping traffic private and data in place

- **VPC interface endpoints** (AWS PrivateLink) for Bedrock, such as the `bedrock-runtime` endpoint, keep calls off the public internet. Endpoint policies can limit which principals and actions use them.
- Bedrock processes a request in the Region you call, unless you choose **cross-Region inference**.
- **Geographic cross-Region inference profiles** route requests to other Regions within one geography, for example within the EU or within the US, for more throughput. If your SCPs restrict Regions, they must allow the destination Regions of the profile, or calls fail.
- If data must never leave one Region, call the model in that Region without a cross-Region profile.

## RAG: answers grounded in your own data

**Retrieval-augmented generation (RAG)** gives the model relevant private documents at question time, instead of training them into the model.

1. **Ingestion:** parse documents, split them into chunks, and turn each chunk into a vector with an embedding model.
2. **Vector store:** store the vectors in **Amazon OpenSearch Serverless**, **Amazon Aurora PostgreSQL-Compatible Edition** with the **pgvector** extension, or **Amazon S3 Vectors** for large, lower-cost vector sets.
3. **Retrieval:** embed the question, find the closest chunks, and pass them to the model with the prompt.
4. **Grounding:** the model answers from those chunks and can cite them.

**Amazon Bedrock Knowledge Bases** runs this pipeline as a managed service.

## Agents: when the model must act

An agent plans steps and calls tools, for example to look up an order and then raise a refund. **Amazon Bedrock AgentCore** provides the building blocks:

- **AgentCore Runtime**: secure, serverless hosting for agents built with any framework, with each session isolated.
- **AgentCore Gateway**: turns APIs and Lambda functions into tools the agent can call, with authentication.
- **AgentCore Memory**: short-term and long-term memory across conversations.
- **AgentCore Identity**: who may call the agent, and how the agent signs in to tools.
- A **knowledge base** can be one of the agent's tools.

## Choosing the approach

- **Prompt only**: general knowledge, summarizing text you already pass in.
- **RAG**: private knowledge that changes, such as policies, manuals or tickets.
- **Agents**: the model must take actions in other systems.
- **Fine-tuning**: rarely; for style, format or narrow domain language, not for facts that change.

Many assistants combine them: a prompt, grounded by RAG, inside an agent that can act when it needs to.

## Worked example

An insurer has twenty product teams. It creates an AI platform account with an API Gateway endpoint reached over private endpoints from workload accounts. Each team gets an application inference profile tagged `team=<name>`. SCPs deny invoking any model not on its approved list of three, and any Region outside two EU Regions. A knowledge base over policy documents uses S3 Vectors. The claims team's agent runs in AgentCore Runtime and calls a claims API through AgentCore Gateway. The finance team now sees token cost per team, and security can answer all three questions.

## Try it

1. In AWS CloudShell, in a Region where Amazon Nova Micro is available, create an application inference profile:
   `aws bedrock create-inference-profile --inference-profile-name demo-team-a --model-source copyFrom=arn:aws:bedrock:us-east-1::foundation-model/amazon.nova-micro-v1:0 --tags key=team,value=a`
   (change the Region in the ARN to yours).
2. Call it with the returned ARN:
   `aws bedrock-runtime converse --model-id <profile-arn> --messages '[{"role":"user","content":[{"text":"Say hello in five words."}]}]'`
3. List your profiles: `aws bedrock list-inference-profiles --type-equals APPLICATION`.
4. Clean up: `aws bedrock delete-inference-profile --inference-profile-identifier <profile-arn>`.

## Exam tips

- "Track Bedrock cost per team or application" points to **application inference profiles** with tags.
- "Only approved models and Regions across all accounts" points to **SCPs**.
- "No traffic over the internet" points to **VPC interface endpoints** for Bedrock.
- Private data that changes often points to **RAG**, not fine-tuning; taking actions points to **agents**.

## Key terms

- **Application inference profile:** a taggable profile for a model, used to track usage and cost.
- **Cross-Region inference:** routing requests to other Regions within a geography for throughput.
- **RAG:** retrieving relevant documents and adding them to the prompt.
- **Vector store:** a database that finds items by similarity of embeddings.
- **Amazon Bedrock AgentCore:** services to run, connect, remember and secure AI agents.
