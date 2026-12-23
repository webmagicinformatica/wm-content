# Domain 1 review: plan, manage, secure and govern an Azure AI solution

Domain 1, "Plan and manage an Azure AI solution", is 25 to 30 percent of the AI-103 exam, so in each 50-question practice exam expect roughly 13 to 15 of its questions (an estimate worked out from the weight, not an official count). Most are short scenarios: a company, a constraint, and four plausible options. The fastest way to answer them is to know the handful of decisions this domain tests and the **clue words** that point to each one. This review walks through the four branches and then five worked scenarios.

## Branch 1: choose models and services

- **Model size**: a large language model for complex reasoning; a **small language model** (Phi family, mini or nano models) for simple, high-volume or on-device tasks; a **reasoning model** for multistep problems (tuned with reasoning effort, not temperature); a **multimodal model** when input includes images or audio.
- **Foundry Tools** (Azure Language, Azure Speech, Azure Translator, Azure Content Understanding, Azure AI Content Safety) for single-purpose, predictable tasks at scale.
- **Knowledge**: **file search** for files a user uploads to an agent; a **Foundry IQ** knowledge base or index for curated company content across sources.
- **Memory versus knowledge**: a **memory store** remembers facts about a user across sessions; knowledge is shared organisational content.
- **Tool types**: function calling for your own code, OpenAPI for an existing REST API, MCP for shared tool servers, code interpreter for calculations.

## Branch 2: infrastructure and deployments

- **Agent setup**: **basic** uses Microsoft-managed storage; **standard** brings your own Azure Storage, Foundry IQ (Azure AI Search) and Azure Cosmos DB, for data residency and network isolation.
- **Deployment types**: Global Standard (default, pay per token), Data Zone Standard (data processed in the US or EU zone), Standard (one region), Provisioned (reserved throughput units), Batch (lower cost, results within a target window).
- **Version upgrade policy**: OnceNewDefaultVersionAvailable, OnceCurrentVersionExpired or NoAutoUpgrade. Pin a version when behaviour must not change untested; set the policy in the portal, Bicep or REST.
- Creating an agent gives it a **stable endpoint** and its own **Entra agent identity**; you choose which version the endpoint serves. **Publishing** now means sharing it to Microsoft Teams and Microsoft 365 Copilot.
- **CI/CD**: Bicep or the Azure Developer CLI (`azd`) for infrastructure, GitHub Actions to deploy agent definitions, and an **evaluation gate** that fails the pipeline when quality or safety scores drop.

## Branch 3: operate and secure

- **Quota** is per subscription, region and model, in tokens per minute (TPM); requests per minute (RPM) follow from it. A **429** means a rate limit: retry after the `retry-after` wait, or add quota, more deployments or provisioned throughput.
- **Cost levers**: a smaller model or the model router, prompt caching for long identical prefixes, shorter outputs, Batch for offline work, provisioned throughput only for steady high volume. Budgets alert; they don't stop spending.
- **Monitoring**: Azure Monitor metrics for throttling, errors and latency; tracing in Application Insights; continuous evaluation on live traffic; scheduled evaluation for drift; indexer run history and index size for retrieval.
- **Security**: keyless Microsoft Entra ID with **managed identities** and `DefaultAzureCredential`; roles such as Foundry User and Cognitive Services User; **disable local (key) authentication**; **private endpoints** and network isolation.

## Branch 4: responsible AI and governance

- **Guardrails** combine risks (hate, sexual, violence, self-harm with severity thresholds; Prompt Shields; protected material; PII; groundedness), intervention points (input, output, and for agents tool calls and tool responses) and actions (annotate, or annotate and block). An agent's guardrail overrides the deployment's. Blocklists hold exact terms.
- **Safety evaluations** with risk and safety evaluators, and the **AI red teaming agent**, which reports an attack success rate.
- **Auditing**: OpenTelemetry traces, content credentials (C2PA) for generated media, the Azure activity log for control-plane changes, and approval records.
- **Oversight**: human in the loop (approve each action), human on the loop (monitor and stop); `allowed_tools` and `require_approval` on MCP tools; least privilege and agent identities.

## Five worked scenarios

| Scenario | Clue words | Answer |
|---|---|---|
| Agent conversation data must stay in the company's own subscription, with no public network access | "own subscription", "no public access" | **Standard agent setup** with private endpoints |
| Customer chat gets 429s at every peak; traffic is steady and latency must be predictable | "steady", "predictable" | **Provisioned throughput**, with spillover to a standard deployment |
| Classify two million records overnight at the lowest cost | "overnight", "lowest cost" | **Batch** deployment |
| An App Service app stores a Foundry key in its settings; security wants no keys | "no keys", "Azure-hosted app" | **Managed identity** with a Foundry role, then **disable local auth** |
| An agent must only search and must get a person's approval before issuing refunds | "only", "approval before" | **allowed_tools** plus **require_approval** (human in the loop) |

Notice the pattern: each scenario has one or two words that rule out the other options. "Lowest cost" rules out provisioned throughput; "predictable latency" rules out Batch.

## Try it

1. Take the domain 1 questions of your first practice exam without notes.
2. For each miss, write the clue word you missed and the branch it belongs to.
3. Re-read the lesson for that branch, then answer the same scenario again in your own words.
4. Nothing to clean up.

## Exam tips

- Read the **last sentence** of a scenario first: it says what is being chosen (a deployment type, a role, a setup).
- "Lowest cost, not urgent" is **Batch**; "steady high volume, predictable latency" is **provisioned**.
- "No keys" is **managed identity plus a role**, not Key Vault alone.
- "Data in our own resources" or "network isolation" for agents is **standard setup**.
- "Approve before acting" is **human in the loop**; "limit tools" is **allowed_tools**.

## Key terms

- **Clue word**: a phrase in a scenario that decides the answer.
- **Standard setup**: an agent setup that uses your own storage, search and Cosmos DB resources.
- **Provisioned throughput**: reserved model capacity, bought in units, for predictable latency.
- **Evaluation gate**: a CI/CD step that blocks a release when evaluation scores fall.
- **Human in the loop**: a person approves each sensitive action before it runs.
