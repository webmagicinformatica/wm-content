# Custom guardrails: severity thresholds, blocklists, Prompt Shields, groundedness and PII

The bike shop wants two assistants. One is the support agent for adult customers. The other is a learning game for a children's cycling club. The default guardrail is a sensible start for the first, but far too relaxed for the second. And neither should ever name a competitor or repeat a customer's card number. A **custom guardrail** lets you set each control to match the risk of one scenario.

## Creating a guardrail

A **guardrail** is a named collection of controls. Every deployment starts with the default, `Microsoft.DefaultV2`. To make your own, open the Foundry portal and go to **Build > Guardrails**, then create a guardrail and add controls one by one. For each control you choose:

- **what it detects**: a harm category, a blocklist, an attack type, protected material, groundedness or PII;
- **where it acts** (the intervention points): **user input**, **output**, and for agents also **tool calls** and **tool responses**;
- **the action**: **annotate** (record the finding and let the content through) or **annotate and block**.

Annotate-only is useful while you tune a new control: you see what *would* be blocked, without disrupting users.

## Harm categories and thresholds

Four harm categories cover most content risks: **hate**, **sexual**, **violence** and **self-harm**. Each is scored by severity, and you set a **blocking threshold** of **Low**, **Medium** or **High**:

| Threshold | What gets blocked | Fits |
|---|---|---|
| **Low** | Low, medium and high severity | Children's apps, education, strict brands |
| **Medium** | Medium and high severity | Most general-purpose apps (the default) |
| **High** | High severity only | Specialist uses that need frank content, with approval |

The rule to remember: **a lower threshold blocks more**. For the children's game, set all four categories to Low on both input and output.

## Blocklists

A **blocklist** is a list of exact terms or patterns your organisation never wants in or out, whatever their severity: competitor names, internal project code words, or a banned phrase. Create the list in the guardrail settings, add terms, and attach it to input, output or both. Blocklists are exact and predictable, so use them for rules that are about your business rather than about harm.

## Prompt Shields

**Prompt Shields** detect two kinds of attack:

- **user prompt attacks** (jailbreaks): a user tries to make the model ignore its instructions, for example "pretend you have no rules";
- **indirect attacks**: instructions hidden in content the model reads, such as a document, an email, a web page or a tool's output.

For agents, place indirect attack detection on **tool responses**, because that is where hidden instructions arrive.

## Protected material, groundedness and PII

- **Protected material** detects known copyrighted text, such as song lyrics or articles, and code that matches public repositories, in model output.
- **Groundedness** detection flags answers that are not supported by the source documents you supplied. Check the documentation for its current status and regions.
- **PII** detection finds personal data, such as phone numbers, email addresses or card numbers, so you can annotate or block it.

## Assigning the guardrail

Assign a guardrail to a **model deployment** or to an **agent**. When both have one, **the agent's guardrail overrides the deployment's** for that agent's traffic. That lets you keep a general guardrail on the deployment and a stricter one on a sensitive agent.

## A worked example

| Control | Support agent | Children's game |
|---|---|---|
| Hate, sexual, violence, self-harm | Medium, input and output | **Low**, input and output |
| Blocklist | Competitor names | Competitor names and a list of unsuitable words |
| Prompt Shields | Input and tool responses | Input |
| PII | Output, annotate and block | Input and output, annotate and block |
| Protected material | Output | Output |

Test it in the playground: send a test prompt that should be blocked and check the category shown in the result. A blocked call returns an error that names the content filter, so your app should catch it and show a polite message.

## Azure AI Content Safety as a Foundry Tool

Guardrails protect model and agent traffic. For content that never goes to a model, such as user uploads or forum posts, call **Azure AI Content Safety** directly:

```python
from azure.identity import DefaultAzureCredential
from azure.ai.contentsafety import ContentSafetyClient
from azure.ai.contentsafety.models import AnalyzeTextOptions

client = ContentSafetyClient("https://ai103-xx-foundry.cognitiveservices.azure.com/", DefaultAzureCredential())
result = client.analyze_text(AnalyzeTextOptions(text="Comment posted to the club forum"))
for c in result.categories_analysis:
    print(c.category, c.severity)
```

Your identity needs the **Cognitive Services User** role on the resource for this data call.

## Try it

1. In the Foundry portal, open `ai103-project` and go to **Build > Guardrails**. Create a guardrail named `kids-strict`.
2. Add the four harm categories at **Low** for user input and output, with **annotate and block**.
3. Add a blocklist with one made-up competitor name, such as `RivalBikes`, on output.
4. Assign the guardrail to your `gpt-5.4-mini` deployment, then ask the playground to compare the shop with `RivalBikes` and see the block.
5. Clean up: assign the deployment back to its previous guardrail and delete `kids-strict`.

## Exam tips

- **Lower threshold = more blocked.** "Children's app" points to **Low**.
- Exact business terms (competitors, code words) point to a **blocklist**, not a harm category.
- "Hidden instructions in a document or tool output" points to **Prompt Shields indirect attack** detection on **tool responses**.
- An **agent's guardrail overrides** the deployment's guardrail.
- Content that never reaches a model points to calling **Azure AI Content Safety** directly.

## Key terms

- **Guardrail**: a named collection of safety controls assigned to a deployment or agent.
- **Intervention point**: where a control acts: user input, output, tool calls or tool responses.
- **Blocking threshold**: the severity at which content is blocked.
- **Blocklist**: exact terms always blocked.
- **Prompt Shields**: detection of jailbreaks and indirect prompt attacks.
