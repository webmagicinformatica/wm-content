# AI gateway in Azure API Management for Microsoft Foundry: token limits, managed identity, content safety and logging

Five teams build apps on the same model deployment in Microsoft Foundry. Each app holds an API key in its configuration, one app's batch job uses the whole tokens-per-minute quota every night, and nobody can say which app sent the prompt that leaked a customer's details. An **AI gateway** in **Azure API Management** fixes all three: one secured entry point, per-app quotas, and a record of what was sent.

Think of it as a reception desk. Visitors sign in, get a visitor quota, and never get the building's keys.

## Why a gateway

- **One entry point** for many apps and many models, with consistent policies.
- **Keys never leave the gateway**: the gateway authenticates to the model with its own identity; apps never see a Foundry key.
- **Fair use and cost control**: token limits and quotas per app.
- **Safety and visibility**: content checks on prompts, metrics and logs.

The AI gateway isn't a separate product: it's a set of API Management capabilities for language model APIs, MCP servers and agent APIs, available across API Management tiers (some policies vary by tier; check the policy reference).

## Setting it up

- **From API Management**: import a **Microsoft Foundry** API (or an Azure OpenAI API). The wizard creates the API, a backend and, if you choose, policies for token limits and metrics, and sets up managed identity authentication.
- **From the Foundry portal**: create or connect an API Management instance as the Foundry resource's **AI gateway**, then set token limits on model deployments there. This integration is in **preview**; check the Foundry documentation for supported tiers and permissions.

## Authentication on both sides

**Gateway to model.** Turn on API Management's **managed identity**, give it the **Cognitive Services User** role on the Foundry resource, and use:

```xml
<authentication-managed-identity resource="https://cognitiveservices.azure.com" />
```

Then disable key-based access on the Foundry resource where you can, so the keys stop mattering.

**Apps to gateway.** Callers authenticate with an API Management **subscription key** (one per app, so you can identify and revoke it), and better, with a Microsoft Entra token checked by `validate-azure-ad-token` (or the more general `validate-jwt`). Apps can use their own managed identities, so there's no secret anywhere in the chain.

## Token limits and metrics

- **`llm-token-limit`** (the older `azure-openai-token-limit` does the same for Azure OpenAI APIs) enforces **tokens per minute** and **token quotas** over a period (hourly to yearly) per **counter key**, such as the subscription ID. Over the limit, callers get `429` (rate) or `403` (quota). It can estimate prompt tokens up front, so oversized prompts never reach the model.
- **`llm-emit-token-metric`** sends prompt, completion and total token counts to Application Insights with dimensions such as the subscription or API, for chargeback and anomaly spotting.
- **Backend pools** spread load across several model deployments (round-robin, weighted or priority, for example provisioned throughput first), and **circuit breakers** stop sending to a backend that keeps failing.

## Content safety and caching

- **`llm-content-safety`** sends prompts (inbound) or completions (outbound) to **Azure AI Content Safety** before the model sees them. It blocks harm categories (Hate, SelfHarm, Sexual, Violence) above a threshold, custom blocklists and, with `shield-prompt="true"`, prompt injection attacks, returning `403`. The gateway's managed identity needs the **Cognitive Services User** role on the Content Safety resource.
- This adds a gateway-level check in front of any guardrails configured on the Foundry deployment itself.
- **Semantic caching** (`llm-semantic-cache-lookup` and `llm-semantic-cache-store`, with Azure Managed Redis) returns stored completions for similar prompts, saving tokens. Make sure cached answers can't leak between users with different permissions.

## Logging with care

- You can log **prompts and completions** to **Azure Monitor** from the API's diagnostic settings, which helps audits and investigations.
- Prompts can contain personal or confidential data. Log only where you need it, limit who can read the workspace, set retention deliberately, and consider logging token counts only for most APIs.

## Private networking

- Put the gateway in a **virtual network** (or use a private endpoint for inbound traffic, depending on the tier) so only internal apps can reach it.
- Give the Foundry resource and the Content Safety resource **private endpoints**, and **disable public network access**, so the gateway is the only way to the models.

## Worked example

Contoso puts `apim-contoso-ai` in front of its Foundry resource.

```xml
<inbound>
  <base />
  <validate-azure-ad-token tenant-id="{{tenant-id}}">
    <client-application-ids>
      <application-id>{{orders-app-id}}</application-id>
    </client-application-ids>
  </validate-azure-ad-token>
  <authentication-managed-identity resource="https://cognitiveservices.azure.com" />
  <llm-token-limit counter-key="@(context.Subscription.Id)"
      tokens-per-minute="5000" estimate-prompt-tokens="true" />
  <llm-content-safety backend-id="content-safety-backend" shield-prompt="true">
    <categories output-type="EightSeverityLevels">
      <category name="Hate" threshold="4" />
      <category name="Violence" threshold="4" />
    </categories>
  </llm-content-safety>
  <llm-emit-token-metric namespace="llm-metrics">
    <dimension name="Subscription ID" />
  </llm-emit-token-metric>
</inbound>
```

Each team gets its own subscription; the nightly batch job now hits its own limit instead of starving everyone else. Prompt injection attempts are blocked with `403` before reaching the model, and the token metric shows which app spends what.

## Try it

1. Create a test API Management instance (a Developer or v2 tier) and turn on its system-assigned managed identity.
2. Give that identity **Cognitive Services User** on a test Foundry resource with one model deployment.
3. In API Management, **APIs > Add API > Microsoft Foundry**, import the deployment and select managed identity authentication and a token limit policy.
4. Call the API twice in quick succession with a low limit and see the `429` response.
5. Clean up: delete the API Management instance and the test Foundry deployment.

## Exam tips

- Gateway to Foundry: **managed identity** with `authentication-managed-identity`, not API keys.
- **`llm-token-limit`** sets TPM and quotas per counter key; **`llm-emit-token-metric`** records usage.
- **`llm-content-safety`** checks prompts with Azure AI Content Safety; `shield-prompt` catches prompt attacks.
- Lock down the backend with private endpoints and public access disabled so the gateway is the only path.

## Key terms

- **AI gateway**: API Management capabilities for governing AI model, agent and tool APIs.
- **Counter key**: the value a token limit is tracked by, such as a subscription ID.
- **Backend pool**: a load-balanced group of model backends.
- **Semantic caching**: reusing completions for prompts with similar meaning.
