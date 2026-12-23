# Domain review: safety, operations and testing (domains 3, 4 and 5)

Domain 3 (AI Safety, Security, and Governance, 20 percent), Domain 4 (Operational Efficiency and Optimization, 12 percent) and Domain 5 (Testing, Validation, and Troubleshooting, 11 percent) together carry over 40 percent of the scored content. Their questions are often about one setting or one signal: which guardrail policy, which metric, which stop reason. This checklist collects the decisions and the traps.

## Domain 3 checklist: safety, security and governance

**Guardrails and defence in depth**

- **Amazon Bedrock Guardrails** policies: content filters (hate, insults, sexual, violence, misconduct) with strengths, the **prompt attack** filter (jailbreaks, prompt injection, prompt leakage), denied topics, word filters, sensitive information filters (block or mask PII, custom regex), **contextual grounding checks** and **Automated Reasoning checks**.
- Mark user content with input tags so the prompt attack filter evaluates it and not your system prompt.
- **ApplyGuardrail** evaluates any text against a guardrail without calling a Bedrock model, so it works for models on SageMaker AI or other providers.
- Defence in depth: validate input, apply guardrails on input and output, check output format in code, give tools least privilege, and keep a human approval step for risky actions.

**Hallucination controls**

- Ground answers with RAG and **citations**; use contextual grounding checks with grounding and relevance thresholds; lower temperature for factual tasks; tell the model to say when it does not know.

**Adversarial threats**

- Direct prompt injection comes from the user; **indirect** injection hides in retrieved documents, web pages or tool results. Treat all of them as untrusted data.

**Privacy, access and governance**

- Bedrock does not use your prompts and outputs to train base models or share them with model providers.
- **PII**: mask with guardrails, detect with Amazon Comprehend, protect logs with a CloudWatch Logs data protection policy.
- **Access**: IAM policies on model and inference profile ARNs (Converse is authorised by `bedrock:InvokeModel`), SCPs to block models, the condition key `bedrock:GuardrailIdentifier` to require a guardrail, and account or organization-level guardrail enforcement.
- **Network and keys**: AWS PrivateLink endpoints; customer managed AWS KMS keys for knowledge bases, agents, custom models and logs.
- **Governance**: CloudTrail for API activity, model invocation logs for content, documentation of models and their intended use, and responsible AI evaluation of harmfulness, bias and refusals.

## Domain 4 checklist: operations and optimisation

- **Tokens**: shorter prompts, fewer examples, a sensible `maxTokens`, smaller models where quality allows.
- **Prompt caching**: place a `cachePoint` **after the stable content** (system prompt, documents, tools) and before the changing question. Default TTL 5 minutes, reset on each hit. Anything that changes before the checkpoint breaks the cache.
- **Intelligent Prompt Routing** sends each request to a model in one family based on predicted quality and cost.
- **Capacity**: on-demand for spiky traffic, **batch** for large asynchronous jobs, service tiers (Priority, Standard, Flex), **Provisioned Throughput** for steady load or custom models, cross-Region inference for more throughput.
- **Latency**: streaming with `ConverseStream`, latency-optimized inference for supported models, parallel calls, pre-computation and caching.
- **Monitoring**: model invocation logging is **off by default**; CloudWatch `AWS/Bedrock` metrics (`InvocationThrottles`, `InputTokenCount`, `OutputTokenCount` and others); generative AI observability and X-Ray or OpenTelemetry traces; custom business metrics.

## Domain 5 checklist: testing, validation and troubleshooting

- **Evaluation methods**: criteria such as correctness, faithfulness, completeness and relevance; reference-based metrics, **LLM-as-a-judge**, human review, task success rate.
- **Amazon Bedrock evaluations**: automatic, human and LLM-as-a-judge model evaluation; RAG evaluation (retrieve only, or retrieve and generate); custom metrics. **AgentCore Evaluations** for agents.
- **Quality gates**: the golden dataset runs on every change, and the pipeline blocks a release that falls below thresholds; canary and A/B rollouts with agreed rollback criteria.

**Troubleshooting patterns**

| Symptom | Likely cause | Fix |
|---|---|---|
| Answer cut off mid-sentence, `stopReason: max_tokens` | output limit too low | raise `maxTokens` or ask for shorter output |
| Validation error on input length | context window exceeded | trim history, summarise, retrieve fewer or smaller chunks |
| `ThrottlingException` | quota reached | retries with backoff, cross-Region inference, quota increase |
| JSON sometimes invalid | format drift | structured outputs with a JSON schema |
| Outdated answers | stale index | re-sync the data source, check failed ingestions |
| Irrelevant chunks | embedding or chunking mismatch | same embedding model for queries, test chunking on a fixed question set |

## The traps

- A model outside Bedrock still gets guardrail policies through **ApplyGuardrail**.
- **Invocation logging is off by default**: no setting, no prompt history.
- A cache checkpoint **before** changing content never gets a cache hit.
- Faithfulness and correctness are different: a faithful answer can repeat a wrong source.

## Worked example

```python
response = client.converse(
    modelId=MODEL_ID,
    system=[{"text": long_policy_text},
            {"cachePoint": {"type": "default"}}],     # after the stable content
    messages=[{"role": "user", "content": [{"text": question}]}],
)
print(response["usage"].get("cacheReadInputTokens", 0))
```

The policy text is the same in every request, so it sits before the checkpoint; the question changes, so it comes after.

## Exam tips

- "Same safety policies for a self-hosted model": **ApplyGuardrail**. "Require a guardrail on every call": the **bedrock:GuardrailIdentifier** condition key or guardrail enforcement.
- Repeated long prefix: **prompt caching**; non-urgent volume: **batch**.
- `max_tokens` stop reason means truncation, not a model failure.
- Scoring is **compensatory**: a weaker domain can be balanced by stronger ones, so spend most time on the heavy domains without ignoring these three.
- In **multiple response** questions, the question says how many to choose; test each option on its own.

## Key terms

- **Defence in depth**: several independent safety layers, so one failure is not enough to cause harm.
- **Indirect prompt injection**: instructions hidden in content the model reads, not typed by the user.
- **Cache checkpoint**: the marker that ends the cached prefix of a prompt.
