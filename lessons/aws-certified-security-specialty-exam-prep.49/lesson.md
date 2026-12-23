# Securing generative AI applications: the OWASP Top 10 for LLM Applications on AWS

A company launches an AI assistant for its staff. It answers questions from internal documents, and it can create support tickets and issue refunds through tools. Within a week, a user tricks it into showing another department's salary data, and a cleverly worded email makes it try to issue a refund nobody asked for. Generative AI applications have new kinds of weakness, and the OWASP Top 10 for LLM Applications is the standard list of them.

## The OWASP Top 10 for LLM Applications

OWASP (the Open Worldwide Application Security Project) publishes this list of the most important risks for applications built on large language models (LLMs). The current list:

| Risk | What goes wrong |
|---|---|
| Prompt injection | Input changes the model's behaviour, directly from a user or indirectly from a document or web page it reads |
| Sensitive information disclosure | The model reveals personal data, secrets or other users' data |
| Supply chain | A compromised model, dataset, plugin or library |
| Data and model poisoning | Tampered training, fine-tuning or retrieval data changes the model's answers |
| Improper output handling | The application trusts model output and passes it to a browser, shell or database without checks |
| Excessive agency | The model has more tools, permissions or autonomy than it needs, so a bad output causes real actions |
| System prompt leakage | The system prompt reveals secrets or rules an attacker can use |
| Vector and embedding weaknesses | Weak access control or poisoning in the vector store behind retrieval |
| Misinformation | Confident but wrong answers, including hallucinations |
| Unbounded consumption | Excessive requests or tokens that drive up cost or deny service |

## AWS controls for each part of the application

A stronger system prompt is not a security control: instructions are easy to get around, behave differently per model and leave no audit trail. Use prompts for tone and task, and enforced, logged controls for security.

Most generative AI applications on AWS call models through **Amazon Bedrock**. Its controls map onto the list:

- **Amazon Bedrock Guardrails**: the prompt attack filter for prompt injection, sensitive information filters to block or mask PII, denied topics and content filters, and contextual grounding checks against misinformation.
- **IAM per model and action**: allow `bedrock:InvokeModel` only on the model ARNs the application needs, so it cannot call others.
- **VPC interface endpoints** (AWS PrivateLink) for Bedrock, so calls from your VPC don't cross the internet.
- **Model invocation logging** to CloudWatch Logs or S3 records prompts and responses for investigation. Protect those logs: they can contain sensitive data.
- **AWS KMS** keys encrypt custom models, knowledge bases and logs.
- **Your data is not used to train base models.** Amazon Bedrock does not use your prompts and responses to train the base models or share them with model providers.

### Excessive agency

An agent is a model that can call tools. Every tool it can call is an action an attacker may be able to trigger through prompt injection. So:

- give each tool its own IAM role with **least privilege**. A tool that reads order status should not be able to issue refunds;
- require **human approval** for risky or irreversible actions such as payments, deletions or sending email. Amazon Bedrock Agents can ask the user to confirm before an action runs;
- limit what the agent can reach, and log every tool call.

### Output and consumption

- **Treat model output as untrusted input.** Encode it before showing it in a browser, use parameterised queries, and never pass it straight to a shell or an `eval`. Validate structured output against a schema before acting on it.
- **Limit consumption**: throttling and usage plans in Amazon API Gateway, per-user rate limits, a maximum token count per request, Bedrock service quotas, and AWS Budgets alerts on cost.

### Retrieval and data

- Apply **access control** to the documents behind retrieval, for example with metadata filtering in a knowledge base, so users only get answers from documents they may read.
- Control who can write to the data sources and the vector store, to prevent poisoning.
- Keep secrets out of system prompts. Assume a system prompt can leak.

## Amazon Q Business and Amazon SageMaker AI

- **Amazon Q Business** answers from your company data. It respects the access controls of connected sources and works with IAM Identity Center users, so people only get answers from documents they may already see. Admin controls and guardrails limit topics and responses.
- **Amazon SageMaker AI**, for models you train or host yourself, supports VPC-only access, network isolation for training and hosting, and KMS encryption.

## Worked example

The staff assistant from the start is rebuilt:

1. Calls go to Amazon Bedrock through a VPC endpoint. The application role can invoke only one model.
2. A guardrail with the prompt attack filter checks every prompt, including text from emails and documents. PII is masked in responses.
3. The knowledge base uses metadata filtering by department, so salary documents are only retrieved for HR users.
4. The refund tool has its own role, limited to refunds below a set amount, and every refund needs a person to confirm it.
5. API Gateway throttles each user, and requests have a maximum token count.
6. Model invocation logging goes to an encrypted S3 bucket that only the security team can read.

The salary question now gets nothing, because the documents are never retrieved for that user. The email-driven refund waits for a human, who rejects it.

## Try it

1. In the Amazon Bedrock console in us-east-1, open **Settings** and look at **Model invocation logging** (don't turn it on unless you plan to use it and clean it up).
2. Open **Guardrails** and look at the prompt attack filter and sensitive information filter options.
3. Nothing was created, so there is nothing to clean up.

## Exam tips

- "An agent takes actions nobody intended" is excessive agency. Answer with least-privilege tool roles and human approval, not only a better prompt.
- Masking PII in model responses: the sensitive information filter in Amazon Bedrock Guardrails.
- Model output must be validated and encoded before it reaches a browser, database or shell.
- To keep Bedrock traffic private, use a VPC interface endpoint. To record prompts and responses, turn on model invocation logging.

## Key terms

- **LLM**: large language model.
- **Excessive agency**: more tools, permissions or autonomy than a model needs.
- **Improper output handling**: using model output without validation.
- **Unbounded consumption**: uncontrolled use that drives cost or denies service.
- **Model invocation logging**: Bedrock's record of prompts and responses.
