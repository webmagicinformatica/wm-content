# Securing Bedrock applications: IAM, VPC endpoints, encryption and data privacy

Ridgeway Gear's security reviewer asks four questions before the assistant goes live. Does AWS train models on our customers' messages? Which models can this application call? Does its traffic cross the public internet? Who controls the encryption keys? You should be able to answer each one with a setting, not a guess. This page covers the controls that give those answers.

## Data privacy: what Bedrock does with your data

- Amazon Bedrock **doesn't use your prompts and outputs to train models**, and doesn't share them with model providers.
- Your data **stays in the Region you call**, unless you use **cross-Region inference**, where processing can happen in the destination Regions listed for the inference profile. Data at rest stays in your source Region.

Check the current Bedrock data protection documentation when you write this into a privacy review, and say clearly whether you use cross-Region profiles.

## Least-privilege IAM

Give each application only what it needs:

- **Actions**: usually `bedrock:InvokeModel` and `bedrock:InvokeModelWithResponseStream` (Converse uses these).
- **Resources**: specific model and inference-profile ARNs, not `*`.
- **Deny** model families you haven't approved.
- **Condition keys**: for example `bedrock:GuardrailIdentifier` to require a guardrail on every call.

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Action": ["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream"],
    "Resource": [
      "arn:aws:bedrock:us-east-1:111122223333:inference-profile/us.amazon.nova-lite-v1:0",
      "arn:aws:bedrock:*::foundation-model/amazon.nova-lite-v1:0"
    ],
    "Condition": {"StringEquals": {
      "bedrock:GuardrailIdentifier": "arn:aws:bedrock:us-east-1:111122223333:guardrail/EXAMPLEID:1"}}
  }]
}
```

The account ID and guardrail ID are placeholders. To make the guardrail rule strict, add a matching Deny statement with `StringNotEquals`, so no other policy can allow unguarded calls, and allow `bedrock:ApplyGuardrail` on the guardrail. The second resource uses `*` for the Region because a cross-Region profile can route to the model in several Regions. Applications running on AWS use an **IAM role** with this policy, never stored access keys: a role gives temporary credentials that rotate on their own, so there is no long-lived key to leak. Keep one policy per application.

## Private connectivity with AWS PrivateLink

By default, calls to Bedrock go to public AWS endpoints over TLS. With **AWS PrivateLink**, you create **interface VPC endpoints** for `bedrock-runtime`, `bedrock-agent-runtime` and the Amazon Bedrock AgentCore endpoints you use. Applications in private subnets then reach Bedrock without an internet gateway or NAT, and traffic stays on the AWS network.

Add an **endpoint policy** to limit which actions and resources can be used through the endpoint. Interface endpoints bill by the hour while they exist, so include them in your cost estimate.

## Encryption

- **In transit**: TLS on every call.
- **At rest**: Bedrock encrypts stored data by default. Where you need control of the key (who can use it, rotation, audit, the ability to disable it), use **AWS KMS customer managed keys** for knowledge bases, guardrails, custom models, evaluation jobs and agent resources.

With a customer managed key, a person or role that can't use the key can't read the data, even with other permissions.

## Governance across accounts

In **AWS Organizations**, **service control policies (SCPs)** set limits for whole accounts:

- block model families your company hasn't approved;
- block Regions you don't operate in;
- stop anyone turning off controls such as invocation logging.

SCPs don't grant access; they cap what IAM in each account can allow.

## The shared responsibility model

| AWS is responsible for | You are responsible for |
|---|---|
| Security of the service: infrastructure, model hosting, isolation | Who can call what (IAM) |
| | What data you send in prompts |
| | Safety settings: guardrails, prompts |
| | How outputs are used and checked |

In other words, Bedrock can be secure while your application isn't. The settings on this page are your half of the work.

## Worked example: Ridgeway Gear's answers to the reviewer

1. *Training on our data?* No; Bedrock doesn't train on prompts or outputs. We use a `us.` profile, so processing stays in US Regions.
2. *Which models?* The role allows only Nova Lite through its profile, and requires `ridgeway-guard`.
3. *Public internet?* No; the app runs in private subnets with interface VPC endpoints for `bedrock-runtime` and `bedrock-agent-runtime`.
4. *Keys?* The knowledge base and guardrail use a customer managed KMS key owned by the security team.
5. An SCP blocks unapproved model families across all accounts.

## Try it

1. In the IAM console, create a policy from the JSON above with your own account ID, but don't attach it. Read it with the policy simulator if you like.
2. In the VPC console, open Endpoints > Create endpoint and search for `bedrock` to see the service names offered in us-east-1. Don't create one (endpoints bill by the hour).
3. Clean up: delete the test policy.

## Common mistakes

- `"Resource": "*"` on `bedrock:InvokeModel` for every application.
- Forgetting the destination Regions when allowing a cross-Region profile.
- Saying "data never leaves the Region" while using a global profile.
- Treating SCPs as permissions: they only limit.

## Key terms

- **Least privilege**: only the actions and resources a workload needs.
- **Interface VPC endpoint**: a private entry point to an AWS service, through AWS PrivateLink.
- **Customer managed key**: an AWS KMS key you control, used to encrypt data at rest.
- **Service control policy (SCP)**: an AWS Organizations policy that caps permissions in accounts.
- **Shared responsibility model**: AWS secures the service; you secure how you use it.
