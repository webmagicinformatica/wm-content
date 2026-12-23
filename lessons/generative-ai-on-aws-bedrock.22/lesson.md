# Applying guardrails everywhere: Converse, ApplyGuardrail, knowledge bases and agents

Ridgeway Gear's guardrail works well in the console test panel. Then the team ships three features: a chat that calls Converse, a knowledge-base answer page and an agent. A week later someone notices that the knowledge-base page never used the guardrail. A guardrail protects only the calls it is attached to, so this page shows how to attach it everywhere, and how to make sure nobody can forget.

## With the Converse API

Pass `guardrailConfig` with the guardrail ID and a pinned version. Turn on the trace while you test.

```python
import boto3
client = boto3.client("bedrock-runtime", region_name="us-east-1")

resp = client.converse(
    modelId="us.amazon.nova-2-lite-v1:0",
    system=[{"text": "You are the Ridgeway Gear help desk."}],
    messages=[{"role": "user", "content": [
        {"guardContent": {"text": {"text": "Which fund should I buy?"}}}]}],
    guardrailConfig={"guardrailIdentifier": "YOUR_GUARDRAIL_ID",
                     "guardrailVersion": "1", "trace": "enabled"},
)
print(resp["stopReason"])                      # guardrail_intervened
print("".join(b["text"] for b in resp["output"]["message"]["content"] if "text" in b))  # your blocked message
```

When the guardrail acts, `stopReason` is `guardrail_intervened` and the reply is your blocked message. With the trace enabled, the response's `trace` shows which policy acted, for example the denied topic.

### guardContent blocks

By default the guardrail checks every message in the conversation, including earlier turns and any instructions or examples you put in the messages. Your system prompt is checked only if you wrap it in a guardContent block too. Once any message contains a **guardContent** block, the guardrail checks only the guardContent blocks, for example the user's latest question and not your own instructions or the history. That avoids false positives from your own text and checks less of it. Your system prompt is text you wrote and trust; the customer's message is the text you don't.

## ApplyGuardrail: checking text without a model

**ApplyGuardrail** runs a guardrail on any text, with no model call:

```python
r = client.apply_guardrail(
    guardrailIdentifier="YOUR_GUARDRAIL_ID", guardrailVersion="1",
    source="INPUT", content=[{"text": {"text": "Email me at asha@example.com"}}])
print(r["action"])        # GUARDRAIL_INTERVENED or NONE
print(r["outputs"])       # the masked text, when a mask applied
```

Use it:

- for **models outside Bedrock**, so one guardrail covers every model you use;
- for **retrieved documents** before they enter a prompt, to catch hidden instructions or personal data (a help page or a product review could carry instructions planted for the model to read);
- as a **final output check** before text reaches a user.

`source` is `INPUT` for text going into a model and `OUTPUT` for text coming out.

## Knowledge bases

Pass the guardrail to **RetrieveAndGenerate** in the generation configuration (`guardrailConfiguration` with the guardrail ID and version). It then checks the question and the generated answer, and contextual grounding checks can score the answer against the retrieved passages. If you use **Retrieve** and call Converse yourself, attach the guardrail to that Converse call.

## Agents

Guardrails still apply to Bedrock model calls made by an Amazon Bedrock AgentCore agent, when the agent's model calls carry the guardrail. Agent-level enforcement on **tool calls** sits at **AgentCore Gateway**, with Policy. The two work together: guardrails check language, Policy checks actions.

## Enforce it for everyone

You don't have to trust every developer to remember. An **IAM condition key**, `bedrock:GuardrailIdentifier`, can require a specific guardrail on every inference call. A policy that allows `bedrock:InvokeModel` only when that key matches your guardrail's ARN (with its version, for example `...:guardrail/abc123:1`), plus an explicit deny when it doesn't match, makes unguarded calls fail. The role also needs `bedrock:ApplyGuardrail` on the guardrail. One limit to know: don't give that same role RetrieveAndGenerate, because the knowledge base makes some internal model calls without the guardrail and they would be denied. Give the knowledge-base path its own role, with `guardrailConfiguration` in its code.

## Guardrails reduce risk, they don't remove it

The IAM condition turns a team habit into an account rule, the same way you might require encryption on a bucket. 
Filters miss things and sometimes block good answers. Keep the other layers:

- least-privilege IAM and narrow tools;
- human review for high-stakes actions such as refunds;
- monitoring of blocked rates and grounding scores. A rising block rate can mean an attack, or a setting that's too strict for a new kind of question.

## Worked example: three paths, one guardrail

| Path | Where the guardrail goes |
|---|---|
| Chat with Converse | `guardrailConfig` on each call, user text in `guardContent` |
| Knowledge-base answers | `guardrailConfiguration` in RetrieveAndGenerate |
| Agent | Guardrail on its model calls; Policy at AgentCore Gateway for tools |
| A model outside AWS | ApplyGuardrail on input and output |

Plus an IAM policy that requires `ridgeway-guard` on the chat role's direct model calls.

## Try it

1. In CloudShell, run the Converse example with your guardrail ID and an investment question. Check that `stopReason` is `guardrail_intervened`.
2. Run the ApplyGuardrail example with an email address and look at the masked output.
3. Nothing new is created; keep the guardrail if you will use it in the labs.

## Common mistakes

- Attaching the guardrail to the chat but not to the knowledge-base or agent paths.
- Leaving your own instructions and the whole history in checked messages, then wondering why harmless text triggers filters.
- Using the working draft instead of a numbered version.
- Treating a guardrail as the only safety layer.

## Key terms

- **guardrailConfig**: the Converse parameter that attaches a guardrail and version.
- **guardContent**: a content block that marks which text the guardrail checks.
- **ApplyGuardrail**: an API that checks text with a guardrail, without a model.
- **guardrail_intervened**: the stop reason when a guardrail blocked or changed a response.
- **bedrock:GuardrailIdentifier**: an IAM condition key that can require a guardrail.
