# Securing Amazon Bedrock: IAM, VPC endpoints, encryption and data privacy

A security reviewer looks at your new assistant and asks four questions. Who can call which model? Does the traffic cross the public internet? Who holds the keys to the stored data? And does the model provider see our prompts? If you can answer each one with a specific control, the review is short. This topic gives you those controls for Amazon Bedrock.

## Data privacy: what happens to your prompts

- Amazon Bedrock does **not use your prompts and outputs to train the base models**, and does **not share them with model providers**.
- Processing happens in the **Region you call**. With a **geographic cross-Region inference profile** (for example a `us.` profile), requests stay inside that geography; a **global** profile can route to any commercial Region, so check it against your data residency rules.
- What *you* store is your responsibility: invocation logs, chat history, knowledge base sources and vector stores all hold data you must protect.

Check the current Amazon Bedrock data protection documentation for the exact wording your compliance team needs.

## IAM: least privilege on models

Access to models is decided by **IAM policies** (and **service control policies**, SCPs, in AWS Organizations).

- The runtime actions are `bedrock:InvokeModel` and `bedrock:InvokeModelWithResponseStream`. There is **no separate Converse action**: the Converse API is authorised by `bedrock:InvokeModel`, and ConverseStream by `bedrock:InvokeModelWithResponseStream`.
- Scope the `Resource` to **foundation model ARNs** (`arn:aws:bedrock:<region>::foundation-model/<model-id>`, no account ID) and **inference profile ARNs** (`arn:aws:bedrock:<region>:<account-id>:inference-profile/<profile-id>`).
- With a cross-Region profile, allow the profile **and** the foundation model in every destination Region the profile can use.
- **SCPs** set the outer limit: for example, deny `bedrock:*` on models your organisation has not approved, in every account. An SCP only takes permissions away: the IAM policy must still allow the call, and an explicit deny anywhere wins.
- **Condition keys** add rules: `bedrock:GuardrailIdentifier` requires a specific guardrail on every call, and `aws:RequestedRegion` limits which Regions can be used.

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Action": ["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream"],
    "Resource": [
      "arn:aws:bedrock:us-east-1:111122223333:inference-profile/<inference-profile-id>",
      "arn:aws:bedrock:*::foundation-model/<model-id>"
    ]
  }]
}
```

This policy lets a role call one model through one profile, and nothing else. Copy the real IDs from the model catalog.

## Private access with VPC endpoints

By default your code reaches Bedrock through its public service endpoints (always over TLS). To keep traffic on the AWS network, create **AWS PrivateLink interface VPC endpoints**:

| Endpoint | Used for |
|---|---|
| `bedrock-runtime` | InvokeModel, Converse, ApplyGuardrail |
| `bedrock-agent-runtime` | Retrieve, RetrieveAndGenerate, agents and flows at run time |
| `bedrock` and `bedrock-agent` | Control plane: creating guardrails, knowledge bases, jobs |
| Amazon Bedrock AgentCore | AgentCore services (check the current endpoint list) |

A Lambda function in a private subnet with no internet route can then call Bedrock. Without the endpoint, that function would need a NAT gateway and a route to the public endpoints. Attach an **endpoint policy** to limit which principals and actions can use the endpoint, for example only `bedrock:InvokeModel` from your application role.

## Encryption with AWS KMS

- **In transit**: all API calls use TLS.
- **At rest**: Bedrock encrypts stored data by default with AWS owned keys. Use **AWS KMS customer managed keys** when you need control over the key policy, rotation and audit of key use. You can choose them for **custom models** (customization jobs and the resulting models), **knowledge bases** (ingestion data and the vector store), **agents**, and the **invocation logs** in Amazon S3 or CloudWatch Logs.
- A customer managed key lets you revoke access by changing the key policy, and every use of the key appears in AWS CloudTrail.

## Amazon Bedrock API keys

API keys give bearer-token access, for example for OpenAI-compatible clients.

- **Short-term keys** (recommended) last up to 12 hours and inherit the permissions of the IAM principal that created them.
- **Long-term keys** are tied to an IAM user; use them only for exploration.
- Control them with IAM like any other credential. To forbid bearer tokens, deny the `bedrock:CallWithBearerToken` action (and `bedrock-mantle:CallWithBearerToken` for the bedrock-mantle endpoint); the `bedrock:bearerTokenType` condition key can target short-term or long-term keys only.

## Auditing with AWS CloudTrail

**CloudTrail** records who called which Bedrock API, from where and when. Control plane calls and the model calls themselves (`InvokeModel`, `Converse` and their streaming forms) are **management events**, recorded by default. Knowledge base retrieval (`Retrieve`, `RetrieveAndGenerate`), agent and flow invocations and `ApplyGuardrail` evaluations are **data events**, which you turn on in a trail with advanced event selectors and which cost extra. CloudTrail does not record prompt text: for content, use **model invocation logging**, which is off by default.

## Try it

1. In the IAM console, create a policy from the JSON above with a real profile ID and model ID.
2. Open **VPC > Endpoints > Create endpoint** and find the service `com.amazonaws.us-east-1.bedrock-runtime`. Read the options without creating it (interface endpoints are charged per hour).
3. In CloudTrail **Event history**, filter by event source `bedrock.amazonaws.com` to see your recent control plane calls.
4. Clean up: delete the IAM policy you created.

## Exam tips

- "Traffic must not leave the AWS network" points to **PrivateLink interface endpoints** for `bedrock-runtime` and `bedrock-agent-runtime`.
- "We control and can revoke the encryption key" points to **KMS customer managed keys**.
- "Block a model in every account" points to an **SCP**; "only one team can use a model" points to **IAM on model ARNs**.
- Policies use **bedrock:InvokeModel** for Converse calls; there is no `bedrock:Converse` action.
- Bedrock does **not** use your prompts to train base models.

## Key terms

- **Inference profile ARN**: the resource you call for cross-Region inference.
- **Interface VPC endpoint**: a private network entry to an AWS service through PrivateLink.
- **Endpoint policy**: a resource policy on a VPC endpoint that limits who can use it.
- **Customer managed key**: a KMS key you create and control.
- **SCP**: an AWS Organizations policy that sets the maximum permissions in member accounts.
