# Managing cost for model and agent workloads

The bike shop's support agent goes live, and the first monthly bill arrives. Most of it is tokens, but there is also a search service that ran every hour of the month, some file storage, and a speech line nobody expected. Cost in Microsoft Foundry is not one number. It is a stack of parts, and each part has its own lever.

## What you pay for

| Part | Billed by | Notes |
|---|---|---|
| **Model tokens** | Input, cached input and output tokens, per model | Output tokens usually cost more than input. **Reasoning tokens count as output.** |
| **Agent tools** | Per use or per stored amount | Web search calls, file search storage, code interpreter sessions, Foundry IQ (Azure AI Search) |
| **Foundry Tools** | Per unit of work | Azure Speech per audio minute, vision per image, Azure Content Understanding per page or minute |
| **Always-on resources** | Per hour, used or not | A search service tier, provisioned throughput (PTUs) |

Rates change and differ by model and region, so always check the current pricing page. What matters for planning is the shape: which parts are **pay-per-use** and which are **always on**.

## The cost footprint of a solution

Split a design into two groups:

- **Always-on**: the search service, provisioned deployments, any compute that hosts your app. You pay for these even on a quiet Sunday.
- **Pay-per-use**: Global Standard model calls, tool calls, Foundry Tools calls. A deployment on a standard, pay-per-token type costs nothing while idle.

A prototype should be almost entirely pay-per-use. Only add always-on capacity when steady traffic justifies it.

## Cost levers for models

- **A smaller model where quality allows.** A mini model can be many times cheaper than a large one. Test it on your own prompts first.
- **The model router.** One deployment that picks a model for each prompt, sending easy prompts to cheaper models.
- **Shorter prompts and outputs.** Trim long system instructions, send only the retrieved chunks you need, and cap output with `max_output_tokens`.
- **Lower reasoning effort.** With a reasoning model such as `gpt-5.4-mini`, `low` effort spends fewer reasoning tokens than `high`.
- **Prompt caching.** When many requests start with the same long prefix, repeated input can be billed at the cheaper **cached input** rate. Put static content (instructions, examples) first and the changing part last. Check the documentation for which models support it and the minimum prompt length.
- **Batch** for offline jobs, at a lower price than standard calls.
- **Provisioned throughput** only for steady, high volume. For spiky or small workloads it costs more than pay-per-token.

## Cost levers for agents

Agents make several calls per user turn, and each call carries the growing conversation. To keep that in check:

- **cap the number of steps and tool calls** an agent may make in one turn;
- give each agent **only the tools it needs**; every unused tool still adds its definition to the prompt;
- keep conversations short, or summarise long ones;
- watch **token usage per agent** in the agent's monitoring view in the Foundry portal and in Application Insights.

## Measure tokens in code

Every response reports its usage, so you can log cost drivers per request:

```python
import os
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

project = AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"], credential=DefaultAzureCredential())
client = project.get_openai_client()

response = client.responses.create(
    model=os.environ["MODEL_DEPLOYMENT"],
    reasoning={"effort": "low"},
    max_output_tokens=300,
    input="Suggest one check for a bike with a squeaking chain.",
)
u = response.usage
print(u.input_tokens, u.input_tokens_details.cached_tokens)
print(u.output_tokens, u.output_tokens_details.reasoning_tokens)
```

Multiply those numbers by your expected traffic and the rates on the pricing page, and you have an estimate you can defend.

## Governance

- **Azure budgets and alerts**: a monthly budget on the subscription or resource group, with email alerts at thresholds such as 50%, 80% and 100%.
- **Cost analysis** in Microsoft Cost Management, grouped by resource, resource group or **tag** (for example `app=support-agent`, `env=dev`).
- **Azure Policy** to restrict which models and deployment types teams can create, so nobody adds a large provisioned deployment by accident. Check the current Foundry documentation for its built-in cost controls.
- **Clean up**: delete idle search services, provisioned deployments and test resources. A forgotten always-on resource is the most common surprise.

## A worked example

The bike shop's agent handles about 500 conversations a day, each with three turns and about four model calls per turn. Testing shows roughly 2,500 input and 400 output tokens per call. That is about 6,000 calls a day, or 15 million input and 2.4 million output tokens. The team:

1. moves the agent from a large model to `gpt-5.4-mini` with low reasoning effort after tests pass;
2. moves static instructions to the start of the prompt so caching can help;
3. caps the agent at five tool calls per turn;
4. keeps the search service on the lowest tier that fits the index, and tags every resource `app=bike-support`.

## Try it

1. In the Azure portal, open **Cost Management > Budgets** and check the budget you created for your lab subscription.
2. Open **Cost analysis**, scope it to `rg-ai103-labs`, and group by resource.
3. In Cloud Shell, activate `~/ai103` and run the script above. Note the input, cached, output and reasoning token counts.
4. Run it again with `"effort": "medium"` and compare the reasoning tokens.
5. Nothing new was created, so there is nothing to clean up.

## Exam tips

- Reasoning tokens are billed as **output** tokens.
- "Reduce cost with no change in quality for a simple task" points to a **smaller model** or the **model router**.
- "Many requests share a long, identical prefix" points to **prompt caching**.
- "Large offline job, lowest cost" points to **Batch**; provisioned throughput is only for **steady high volume**.
- Budgets alert you; they do not stop spending by themselves.

## Key terms

- **Cached input tokens**: repeated prompt tokens billed at a lower rate.
- **Reasoning tokens**: tokens a reasoning model spends thinking, billed as output.
- **Model router**: one deployment that chooses a model for each prompt.
- **Cost footprint**: the always-on and pay-per-use parts of a solution's cost.
- **Budget**: an Azure spending threshold that sends alerts.
