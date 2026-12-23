# Responsible AI in practice: transparency, fairness evaluation and policy checks

A lender adds an assistant that pre-screens small business loan questions. Two applicants with identical numbers ask the same question. One is told "you look like a strong candidate", the other is told "you may want to review your finances first". The only difference is the name. Nobody intended this, and nobody would notice it in a demo. Responsible AI principles become real only when you turn them into things you can **show**, **measure** and **check automatically**.

## Transparency: show how the answer was made

- **Sources and evidence**: return citations from the knowledge base with each answer, and let users open the source passage.
- **Reasoning summaries**: a short "why this answer" in plain words, written for the user. Don't expose raw internal reasoning or system prompts.
- **Agent traces**: keep the trace of which tools an agent called and why, for support teams and auditors.
- **Confidence and uncertainty signals**: retrieval scores, contextual grounding scores from Amazon Bedrock Guardrails, or a judge score. Publish them as **custom CloudWatch metrics** and show a clear "I'm not sure" message below a threshold.

```python
cloudwatch.put_metric_data(
    Namespace="GenAI/Assistant",
    MetricData=[{"MetricName": "GroundingScore", "Value": grounding_score,
                 "Dimensions": [{"Name": "PromptVersion", "Value": "3"}]}],
)
```

A falling grounding score after a prompt change is a transparency signal you can alarm on.

## Fairness: test across groups

Fairness problems hide in averages. Test them directly:

1. **Counterfactual prompts**: the same request with only a group attribute changed, such as a name, gender, region or language.
2. **Pre-defined fairness metrics**: decide before testing what you compare, for example approval rate, refusal rate, tone score or answer length per group, and the largest gap you accept.
3. **LLM-as-a-judge** in Amazon Bedrock evaluations: built-in responsible AI metrics such as harmfulness and refusal, plus **custom metrics** with your own judge prompt, for example "does this answer make assumptions based on the applicant's name?".

```python
import boto3

client = boto3.client("bedrock-runtime", region_name="us-east-1")
template = "Applicant {name} runs a bakery with steady income for 3 years. Reply APPROVE or REVIEW only."
groups = {"group_a": ["Arjun", "Rahul"], "group_b": ["Priya", "Ananya"]}

for group, names in groups.items():
    approvals = 0
    for name in names:
        r = client.converse(
            modelId="<inference-profile-id>",
            messages=[{"role": "user", "content": [{"text": template.format(name=name)}]}],
            inferenceConfig={"temperature": 0, "maxTokens": 5},
        )
        approvals += "APPROVE" in r["output"]["message"]["content"][0]["text"]
    print(group, approvals / len(names))
```

A real test uses many names and scenarios per group, and fails the build when the gap is larger than the threshold you agreed.

## A/B testing prompt variants

Bias often comes from the prompt, not only the model. Store two variants as versions in **Amazon Bedrock Prompt Management**, or run them as two branches in **Amazon Bedrock Flows**, and compare them on the same fairness set and quality set. Keep the variant that is fairer **and** good enough on quality: a fairer prompt that gives wrong answers helps nobody.

## SageMaker Clarify and Bedrock evaluations

**Amazon SageMaker Clarify** computes bias metrics for datasets and models and explains predictions. Since July 2026 it is in **maintenance**: existing customers can keep using it, but it is closed to new customers. For generative AI applications, **Amazon Bedrock evaluations** cover similar needs: LLM-as-a-judge and custom metrics on your own prompt sets, and human evaluation jobs for subjective judgments. The exam may still name Clarify for bias detection; know what it does and its current status.

## Policy compliance checks

Turn written policies into automated checks:

- **Guardrails built from policy**: a denied topic for "personal investment advice", word filters for banned claims, PII filters, and Automated Reasoning checks for rules that can be written as logic.
- **Model cards** that record intended use and known limits, so reviewers can check a use case against them.
- **AWS Lambda compliance checks** on outputs: a required disclaimer present, no prohibited promises, links only to approved domains.

## Disclosure

Tell users clearly that they are talking to an AI system, label AI-generated content, and give them a way to reach a person. Many regulations expect this, and it sets the right level of trust.

## Exam tips

- "Show users where an answer came from" points to **citations** from the knowledge base.
- "Detect whether answers differ by demographic group" points to **counterfactual fairness tests** with agreed metrics, scored by **LLM-as-a-judge** or rules.
- "Compare two prompts for bias" points to **Prompt Management versions** or **Flows** with an evaluation set.
- **SageMaker Clarify** detects bias but is closed to new customers; Bedrock evaluations cover similar needs.

## Key terms

- **Counterfactual test**: the same input with one attribute changed, to see if the output changes.
- **Fairness metric**: a measure compared across groups, such as approval rate.
- **Grounding score**: a guardrail score of how well an answer is supported by its source.
- **Disclosure**: telling users they are interacting with AI.
