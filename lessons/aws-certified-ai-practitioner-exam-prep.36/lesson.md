# Securing AI on AWS: shared responsibility, IAM and least privilege

Your team has built a help-desk assistant on Amazon Bedrock, and it works. Now a harder question arrives: who is allowed to call it, which models can it use, and what is it allowed to say? Part of the answer belongs to AWS. The rest belongs to you. This lesson shows where that line sits and how to give each person, application and service only the access it needs.

## The shared responsibility model for AI services

AWS describes security with the **shared responsibility model**. AWS is responsible for security *of* the cloud. You are responsible for security *in* the cloud.

For a managed AI service such as Amazon Bedrock, the split looks like this:

| AWS secures | You secure |
|---|---|
| Data centres, hardware and network | Your data: documents, prompts and outputs |
| The Bedrock service itself | Who can call which model (IAM) |
| Hosting and patching of the foundation models | Configuration: guardrails, logging, settings |
| | Your application code |

A managed service moves more work to AWS than running a model yourself on Amazon EC2. But your data and your access rules always stay on your side of the line.

## IAM: roles, policies and permissions

On your side, the main tool is **AWS Identity and Access Management (IAM)**. IAM decides who can do what to which resource.

- A **policy** is a JSON document. Each statement has an `Effect` (`Allow` or `Deny`), a list of `Action`s and the `Resource`s those actions apply to, with optional conditions.
- A **role** is an identity that a person, an application or an AWS service can assume. It gets temporary credentials, so there are no long-term keys to leak.
- IAM starts from deny. Anything a policy does not allow is **implicitly denied**, and an **explicit deny** always wins over an allow.
- **Least privilege** means you grant only the actions and resources a job truly needs, and nothing more.

## Worked example: scope Bedrock to one model

This policy lets an application call one foundation model, Amazon Nova Micro in US East (N. Virginia), and nothing else in Bedrock:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "InvokeNovaMicroOnly",
      "Effect": "Allow",
      "Action": [
        "bedrock:InvokeModel",
        "bedrock:InvokeModelWithResponseStream"
      ],
      "Resource": "arn:aws:bedrock:us-east-1::foundation-model/amazon.nova-micro-v1:0"
    }
  ]
}
```

How to read it:

- **Two actions**: invoking a model, and invoking it with a streamed response. Calls made through the Converse API are authorised by these same permissions (check the current Bedrock documentation for the exact mapping).
- **One resource**: the Amazon Resource Name (ARN) of the Nova Micro foundation model.
- **Everything else is implicitly denied**. A call to Amazon Nova Pro or any other model fails, because nothing allows it.

The same idea applies to actions. An application that only chats with a model does not need permission to create agents or delete knowledge bases. If your application calls a model through an inference profile, the policy must also cover that profile; check the current documentation.

## Service roles for Bedrock features

Bedrock features also act on your resources, so they need permissions too. They get them through **service roles**: roles that the Bedrock service assumes on your behalf.

| Feature | What its service role typically allows |
|---|---|
| Knowledge base | Read documents from the S3 data source, invoke the embedding model, write vectors to the vector store |
| Agent | Invoke its foundation model, query the knowledge bases you attached |
| Model evaluation job | Read the prompt dataset from S3, invoke the model, write results back to S3 |

The console can create these roles for you. Review what they allow, and give each feature its own role rather than one broad role for everything.

## Identity and policy for agents

Agents raise a new question. When an agent acts for a user, for example by opening a ticket in another system, whose identity does it use?

- **Amazon Bedrock AgentCore Identity** gives agents their own identity and manages the credentials they need to reach AWS and third-party tools on a user's behalf, without hard-coded secrets.
- **Policy in AgentCore** controls what an agent is allowed to do, such as which tools it may call and under which conditions. These rules are checked outside the agent's own reasoning, so a clever prompt cannot talk the agent past them.

Both are newer features. Check the current AgentCore documentation for how policies are written and where they are enforced.

## Guardrails as an application-level control

**Amazon Bedrock Guardrails** check the content of prompts and responses: denied topics, harmful content and personal data. IAM and guardrails answer different questions:

| IAM | Guardrails |
|---|---|
| Who can call which model | What can be said |
| Checks the caller and the action | Checks prompt and response text |
| Attached to users and roles | Applied to the application's model calls |

A user with perfect IAM permissions can still ask an off-topic or harmful question. A secure AI application uses both.

## Try it

This creates one IAM policy, which costs nothing.

1. Sign in to the AWS console as your admin user and check that the Region is US East (N. Virginia) us-east-1.
2. Open **IAM > Policies > Create policy**.
3. Choose the **JSON** tab, delete the placeholder text and paste the policy from the worked example.
4. Choose **Next**. Policy name: `bedrock-nova-micro-invoke-only`. Choose **Create policy**.
5. Open the policy and read its summary: Bedrock is listed with limited actions and one model resource.
6. Clean up: select the policy, choose **Delete**, type the policy name to confirm and delete it.

## Exam tips

- Shared responsibility questions: AWS secures the infrastructure, the Bedrock service and model hosting; you secure your data, prompts, access and configuration.
- Least privilege for Bedrock means specific actions on specific model ARNs. Anything not allowed is implicitly denied.
- Service roles let knowledge bases, agents and evaluation jobs reach your S3 buckets and models.
- Match the control to the question: IAM for who can call, AgentCore Identity for an agent acting on a user's behalf, Policy in AgentCore for what an agent may do, Guardrails for what content passes.

## Key terms

- **Shared responsibility model**: the split of security duties between AWS (of the cloud) and you (in the cloud).
- **IAM policy**: a JSON document that allows or denies actions on resources.
- **IAM role**: an identity with temporary credentials that people, applications or services assume.
- **Least privilege**: granting only the permissions a task needs.
- **Implicit deny**: the default result when no policy allows a request.
- **Service role**: a role that an AWS service assumes to act on your resources.
- **ARN**: Amazon Resource Name, the unique identifier of an AWS resource.
- **AgentCore Identity**: manages identities and credentials for agents acting on a user's behalf.
- **Policy in AgentCore**: rules that control what an agent is allowed to do.
- **Amazon Bedrock Guardrails**: policies applied to prompts and responses.
