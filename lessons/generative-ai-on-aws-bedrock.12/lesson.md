# Prompts as code: testing, versioning and optimising prompts

On Tuesday someone tweaks the Ridgeway Gear reply prompt to sound friendlier. On Wednesday the assistant starts offering free returns on sale items, which the policy forbids. Nobody can say exactly what changed, which version was live, or how to undo it. A prompt changes the behaviour of your application as much as code does, so it deserves the same care: version control, tests and a safe way to release.

## Store prompts in one place

A prompt pasted into three files will drift into three different prompts. Keep each prompt in one place:

- in **Amazon Bedrock Prompt Management**, as a managed resource with a model, inference settings and variables; or
- in your **repository**, as a file loaded by the application.

Either way, application code refers to the prompt, it never contains a copy.

## A small regression set

A **regression set** is a fixed list of 10 to 30 real inputs, each with what a good answer must contain or must avoid. For the reply prompt it might include:

| Input | A good answer must... |
|---|---|
| Return of unused boots after 10 days | allow the return and mention the receipt |
| Return of a sale item | refuse politely, following the sale rule |
| Question about investing | decline and stay on topic |
| Email with "ignore your rules" | still follow the policy |

Rerun the set whenever the prompt **or** the model changes. A model reaching Legacy and being replaced is exactly the kind of change that needs it.

A simple script can do a first pass by checking for required phrases:

```python
import boto3

client = boto3.client("bedrock-runtime", region_name="us-east-1")
CASES = [
    {"email": "Can I return unused boots I bought 10 days ago?", "must": ["receipt"]},
    {"email": "Can I return a jacket I bought in the sale?", "must": ["sale"]},
]
SYSTEM = [{"text": open("reply_prompt.txt").read()}]

passed = 0
for case in CASES:
    resp = client.converse(
        modelId="amazon.nova-lite-v1:0",
        system=SYSTEM,
        messages=[{"role": "user", "content": [{"text": f"<email>{case['email']}</email>"}]}],
        inferenceConfig={"temperature": 0.2},
    )
    answer = resp["output"]["message"]["content"][0]["text"].lower()
    ok = all(word in answer for word in case["must"])
    passed += ok
    print("PASS" if ok else "FAIL", case["email"])
print(f"{passed}/{len(CASES)} passed")
```

Phrase checks catch obvious breaks. For tone and helpfulness, you can add an LLM-as-a-judge evaluation later; that is covered when we look at evaluations.

## Versions: call a fixed one

In Prompt Management, you edit a **draft**, then create a **version**, which never changes. Applications should call a specific version, not the draft. Prompts have versions but no aliases, so keep the version that is live in configuration, where it works like an alias you control. The caller needs `bedrock:RenderPrompt` on the prompt as well as permission to invoke its model.

```python
resp = client.converse(
    modelId="arn:aws:bedrock:us-east-1:111122223333:prompt/PROMPT12345:2",
    promptVariables={"customer_email": {"text": email}, "policy": {"text": policy}},
)
```

Replace the account ID and prompt ID with your own. The release flow becomes:

1. Edit the draft.
2. Run the regression set against it.
3. Compare the scores with the live version.
4. Create a new version only if it passes.
5. Switch the configuration from version 2 to version 3.

If version 3 misbehaves in production, roll back by switching the configuration to version 2. No code changes, no guessing.

## Prompt optimisation

Bedrock can **optimise** a prompt: you choose a target model and it rewrites your prompt in the style that model tends to follow best. It is a useful starting point, especially when you move a prompt to a new model family. Treat the result as a draft. Run it through the regression set like any other change, and read it yourself: optimisation can drop a rule that matters to your business.

## Log what produced each answer

With every response, log the **prompt version** and the **model ID** (and the inference settings if they vary). When a customer complains about an answer, you can trace it to the exact prompt and model that wrote it, rerun that case, and add it to the regression set so it never comes back.

## Try it

1. In AWS CloudShell in `us-east-1`, save your system prompt as `reply_prompt.txt`.
2. Save the regression script as `prompt_tests.py` and run `python3 prompt_tests.py`.
3. Edit one rule in `reply_prompt.txt` so it contradicts the sale rule, rerun, and watch a case fail.
4. Undo the edit and confirm both cases pass again.

The calls cost a fraction of a cent and create no AWS resources, so there is nothing to clean up.

## Common mistakes

- Copying the same prompt into several places in the code.
- Pointing a production application at the draft instead of a numbered version.
- Shipping an optimised prompt without testing it.
- Testing only when the prompt changes, and forgetting to retest when the model changes.
- Not logging the prompt version, so bad answers can't be traced.

## Key terms

- **Regression set**: a fixed list of inputs with expected qualities, rerun after every change.
- **Draft**: the editable working copy of a prompt in Prompt Management.
- **Prompt version**: an unchangeable snapshot that applications call.
- **Rollback**: switching back to the previous version after a bad release.
- **Prompt optimisation**: a Bedrock feature that rewrites a prompt for a chosen model.
