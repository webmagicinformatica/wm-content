# Monitoring answer quality in production: drift, hallucination rates and golden datasets

A team moves its assistant to a newer model version on Tuesday. Latency improves and errors stay at zero. Two weeks later, a reviewer notices that answers now invent policy details that are not in the sources. Nothing in the operational metrics changed, because a wrong answer is still a successful HTTP 200 response. Generative AI needs its own quality monitoring: you have to measure the answers themselves, continuously, and act when they get worse.

## What can go wrong without an error

- **Hallucinations**: confident statements not supported by the sources or by facts.
- **Prompt regressions**: a prompt edit fixes one case and quietly breaks others.
- **Response drift**: answers slowly change in length, tone, format or refusal behaviour, often after a model update or a change in the documents.
- **Cost anomalies**: token use jumps because of longer answers, agent loops or abuse.

## Golden datasets replayed on a schedule

A **golden dataset** is a fixed set of real-looking questions with reference answers (and, for RAG, the sources that should be used), reviewed by experts. It is your regression test for quality.

- Replay it **on a schedule**, for example nightly with Amazon EventBridge Scheduler starting an AWS Lambda function or an AWS Step Functions workflow, and **on every change** to a prompt, model or knowledge base.
- Score each answer against its reference: with an **Amazon Bedrock evaluation job** (LLM-as-a-judge or RAG evaluation metrics such as correctness and faithfulness), or with your own judge prompt.
- Publish the average score as a **custom CloudWatch metric** and alarm when it falls below the baseline.

Because the questions never change, a drop in the score points to a change in your system, not in your users.

```python
import boto3

bedrock = boto3.client("bedrock-runtime", region_name="us-east-1")
cw = boto3.client("cloudwatch", region_name="us-east-1")
JUDGE_MODEL_ID = "<judge-inference-profile-id>"

def judge(question, reference, answer):
    prompt = (f"Question: {question}\nReference answer: {reference}\nCandidate answer: {answer}\n"
              "Score from 0 to 10 how far every claim in the candidate is supported by the reference. "
              "Reply with the number only.")
    r = bedrock.converse(modelId=JUDGE_MODEL_ID,
                         messages=[{"role": "user", "content": [{"text": prompt}]}],
                         inferenceConfig={"maxTokens": 5, "temperature": 0})
    return int(r["output"]["message"]["content"][0]["text"].strip()) / 10

def publish(scores):
    cw.put_metric_data(Namespace="SupportAssistant/Quality",
                       MetricData=[{"MetricName": "GoldenFaithfulness",
                                    "Value": sum(scores) / len(scores), "Unit": "None"}])
```

Your scheduled function calls the assistant for each golden question, scores the answer with `judge`, and calls `publish` once with the list of scores.

## Online sampling of live answers

Golden sets cover known questions. Real users ask new ones. **Sample** a small percentage of live conversations, for example 1 to 5 percent, and score them with an LLM judge for **faithfulness** (is every claim supported by the retrieved context?) and **relevance** (does it answer the question?). For agents on Amazon Bedrock AgentCore, **AgentCore Evaluations** can score live traces online with built-in and custom evaluators. Remove or mask personal data before sending samples to a judge, and send low-scoring answers to a human review queue.

## Detecting response drift

Drift is slow, so compare each week to a baseline period:

| Signal | How to measure |
|---|---|
| Output length | average output tokens per answer |
| Refusal rate | share of answers that decline or say "I can't help" |
| Sentiment | Amazon Comprehend sentiment on answers |
| Meaning | **embedding distance** between this week's answers to the golden questions and the baseline answers |

For the last signal, embed answers with a model such as Amazon Titan Text Embeddings V2 and compute cosine distance. A rising distance means the answers say different things, even when they look similar.

**Output diffing** compares the answers of two versions (old prompt and new prompt, old model and new model) side by side on the same inputs, so you see what changed before you switch. For agents, **reasoning path tracing** uses traces of each step (plan, tool calls, intermediate results) to find where the logic went wrong, rather than only judging the final answer.

## Cost anomalies

- **CloudWatch anomaly detection** on `InputTokenCount` and `OutputTokenCount` catches token bursts within minutes.
- **AWS Cost Anomaly Detection** uses machine learning on your billing data to find unusual spend, for example on Amazon Bedrock, and alerts through email or Amazon SNS. It is slower than metrics but sees dollars, across all accounts in an organization.

## Worked example: alert, investigate, roll back

1. On Tuesday the team switches the model ID. On Wednesday morning the nightly golden replay publishes **GoldenFaithfulness** at 0.78 against a baseline of 0.93, and the alarm fires.
2. Investigation: output diffing on the golden set shows the new model adds details that are not in the sources. Online samples show the same pattern.
3. **Roll back**: the model ID lives in configuration (for example AWS AppConfig or Parameter Store) and the prompt is a pinned version in Amazon Bedrock Prompt Management, so reverting is a configuration change, not a deployment.
4. The next replay is back at 0.93. The team adjusts the prompt for the new model, tests it on the golden set, and tries again.

## Exam tips

- "Quality dropped after a model or prompt change with no errors" points to **golden dataset regression testing** and **LLM-as-a-judge** scoring, with an alarm on the score.
- Hallucination monitoring in RAG means **faithfulness** or **grounding** scores against the retrieved context.
- Unexpected Bedrock spend across accounts: **AWS Cost Anomaly Detection**; minute-level token bursts: CloudWatch anomaly detection.
- Fast rollback requires **versioned prompts** and **model IDs in configuration**.

## Key terms

- **Golden dataset**: a fixed, expert-reviewed set of questions and reference answers.
- **LLM-as-a-judge**: using a model with a scoring rubric to grade answers.
- **Response drift**: gradual change in answers over time.
- **Output diffing**: comparing two versions' answers on the same inputs.
