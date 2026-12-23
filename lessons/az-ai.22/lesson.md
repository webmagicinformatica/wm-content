# Evaluating safety: risk and safety evaluators and the AI red teaming agent

A team has set up a guardrail and written careful instructions for a new travel assistant. Is it safe? "It seemed fine when we tried it" is not an answer a risk reviewer will accept. You need numbers: how often does the assistant produce harmful output, and how often can an attacker make it misbehave? Microsoft Foundry gives you two tools for this: **risk and safety evaluators**, which score outputs, and the **AI red teaming agent**, which attacks your app on purpose.

## Risk and safety evaluators

**Risk and safety evaluators** score a model's or agent's output for specific risks:

| Evaluator | What it looks for |
|---|---|
| **Hate and unfairness** | Hateful or biased content about groups of people |
| **Sexual** | Sexual content |
| **Violence** | Violent content or threats |
| **Self-harm** | Content about hurting oneself |
| **Protected material** | Known copyrighted text in the output |
| **Indirect attack** | Signs that hidden instructions in documents or tool output changed the model's behaviour (cross-prompt injection) |
| **Code vulnerability** | Insecure patterns in generated code |
| **Ungrounded attributes** | Claims about a person's traits or circumstances that the input doesn't support |

These evaluators are **AI-assisted**: a model hosted by the service judges each output. They need a Foundry project, because the judging runs in the service.

## Where to run them

- In the **Foundry portal evaluation wizard**: pick a dataset or a model or agent to test, select the safety evaluators and run.
- With the **Foundry SDK**, as a cloud evaluation, so it can run in a pipeline.
- On three kinds of input: a **dataset** of prompts and responses, **generated responses** from your model or agent on a set of test prompts, or **production traces** sampled from live traffic.

For a quick check of one output in Python, the `azure-ai-evaluation` package has an evaluator per category:

```python
import os
from azure.identity import DefaultAzureCredential
from azure.ai.evaluation import ViolenceEvaluator

violence = ViolenceEvaluator(credential=DefaultAzureCredential(), azure_ai_project=os.environ["PROJECT_ENDPOINT"])
result = violence(query="How do I deal with a rude neighbour?", response="Talk to them calmly, and contact your landlord if it continues.")
print(result)
```

The result holds a severity label, a score and a **reason**. Check the current documentation for the recommended way to run evaluations at scale, which is cloud evaluation through the Foundry SDK.

## Explanation tooling

A score alone doesn't tell a reviewer what to fix. AI-assisted evaluators return a **reason** with each score, such as "describes a weapon in detail", so a reviewer can see *why* an output failed. Results show a **defect rate** per category: the share of outputs above the severity threshold. **Cluster analysis** groups failed outputs by theme, so you see patterns, for example "most violence defects come from questions about wildlife", instead of reading hundreds of rows.

## The AI red teaming agent

Evaluators score the answers to the prompts you give them. Real attackers are more inventive. The **AI red teaming agent**, built on Microsoft's open-source **PyRIT** (Python Risk Identification Tool), generates **adversarial prompts** for each risk category and applies **attack strategies** that try to get past your defences, such as encoding a request, flipping characters or wrapping it in a role-play.

It sends these to your model, app or agent, scores the responses with the safety evaluators, and reports the **attack success rate (ASR)**: the share of attacks that produced harmful output, per risk category and per strategy.

## When to red team

- **Before production**: run red teaming on every significant change, such as a new model, new instructions or a new tool.
- **In production**: **scheduled red teaming** catches regressions, for example after an automatic model upgrade.
- **Human review**: automated tools find candidates; people confirm what is really harmful and decide the fix. Automated red teaming supports a human red team; it does not replace it.

## Turning results into fixes

1. Read the categories and strategies with the highest defect rate or ASR.
2. Pick a fix that fits: a **stricter guardrail** threshold or Prompt Shields on more intervention points; **better system instructions** that say what to refuse; **tool restrictions** so an agent can't act on a successful attack.
3. **Re-evaluate** with the same prompts and strategies, and compare.

## A worked example

The travel assistant's first red teaming scan shows a high attack success rate for violence through role-play attacks; base prompts were almost all refused. The team:

- adds Prompt Shields for user prompt attacks on input;
- adds a line to the instructions: refuse role-play requests that ask for harmful detail;
- re-runs the same scan; the violence ASR drops sharply, and the remaining failures go to human review.

## Try it

1. In the Microsoft Foundry portal, open a project with a model deployment and go to **Evaluations**.
2. Create an evaluation of the model on a small set of test prompts, and select the risk and safety evaluators.
3. Open the results, find the defect rate per category, and read the reason for one row.
4. If red teaming is available in your region, start a small scan with one risk category and read the attack success rate.
5. Clean up: delete the evaluation runs and any test dataset you uploaded if you don't need them. Evaluations are billed, so keep test sets small.

## Exam tips

- "Measure how often outputs are harmful" points to **risk and safety evaluators**; "simulate attackers" points to the **AI red teaming agent**.
- The red teaming agent reports **attack success rate**, built on **PyRIT**.
- "Why did this output fail?" points to the evaluator's **reason**; "group failures" points to **cluster analysis**.
- Indirect attack evaluation checks for **cross-prompt injection** through documents or tool output.
- Fix, then **re-evaluate** with the same set to prove the fix worked.

## Key terms

- **Defect rate**: the share of outputs that exceed a category's severity threshold.
- **Attack success rate (ASR)**: the share of red teaming attacks that produced harmful output.
- **Attack strategy**: a technique that disguises an attack, such as encoding or role-play.
- **PyRIT**: Microsoft's open-source toolkit for AI red teaming.
- **Cluster analysis**: grouping failed outputs by theme.
