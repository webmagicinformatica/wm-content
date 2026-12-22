# Data governance and governance protocols: residency, retention, logging and the Generative AI Security Scoping Matrix

Your team has built an internal help-desk assistant on Amazon Bedrock. Before launch, the legal team asks three questions. Where does the data live? How long do you keep it? Who approved this? If nobody can answer, the launch waits. Answering those questions is the job of data governance and governance protocols.

## What data governance is and why it matters

Data governance is the set of rules for how your organisation collects, stores, uses and deletes data. For an AI system, data means more than a training set. It includes:

- the documents a knowledge base retrieves from
- the prompts users type
- the responses the model returns
- the logs of all of it

Prompts often contain personal or confidential information. They need the same care as any other business record.

## The parts of a data governance strategy

| Part | The question it answers | Example on AWS |
|---|---|---|
| Lifecycle | What happens to data from collection to deletion? | S3 Lifecycle rules archive or expire objects |
| Residency | Which Region is data stored and processed in? | You choose the Region for Bedrock and S3 |
| Logging | What happened, and who did it? | AWS CloudTrail, Bedrock model invocation logging |
| Monitoring and observation | Is anyone watching the records and metrics? | Amazon CloudWatch metrics, alarms and log reviews |
| Retention | How long is each kind of data kept? | CloudWatch Logs retention settings, S3 Lifecycle expiration |

- **Lifecycle**: data is created or collected, stored, used, perhaps archived (for example to Amazon S3 Glacier), and finally deleted. Your strategy says what happens at each stage.
- **Residency**: Amazon Bedrock processes your requests in the Region you choose. Cross-Region inference can route requests to other Regions. If your rules say data must stay in one place, check the current Bedrock documentation first.
- **Logging**: CloudTrail records who called which API and when. Model invocation logging records the prompts and responses themselves, to CloudWatch Logs or Amazon S3.
- **Monitoring and observation**: logs only help if someone looks at them. Watch usage, cost, errors and the quality of answers over time.
- **Retention**: keeping logs forever costs money and increases the risk if they leak. Deleting them too soon leaves no audit trail. A CloudWatch Logs log group keeps its data forever by default, until you set a retention period.

## Governance protocols: the processes around the data

Rules need people and processes behind them.

- **Policies**: a written policy says who approves a new AI use case. A common pattern is a small review group with security, legal and the business owner.
- **Review cadence**: how often each approved use case is checked again, for example every quarter. Models, data and risks change, so approval is not a one-time event.
- **Transparency standards**: what you tell people. Users should know when they are talking to an AI. Model cards, such as Amazon SageMaker Model Cards, document what a model is for and its limits.
- **Team training requirements**: each person must know the rules, such as which data may go into which AI tool.
- **Regulations**: laws such as the EU AI Act set rules for some AI systems. You don't need the legal details. You need to know such laws exist and to involve your legal team early.

## The Generative AI Security Scoping Matrix

AWS publishes a framework called the Generative AI Security Scoping Matrix. It sorts generative AI use into five scopes by how much of the solution you own.

| Scope | Name | What you do | Example |
|---|---|---|---|
| 1 | Consumer app | Use a public generative AI service directly | Staff use a public chat tool |
| 2 | Enterprise app | Use a business product with generative AI features built in | A business application with a built-in assistant |
| 3 | Pre-trained models | Build your own app on an existing model | An app calling an Amazon Nova model through Bedrock, with a knowledge base |
| 4 | Fine-tuned models | Customise an existing model with your own data | Fine-tuning a model on your support tickets |
| 5 | Self-trained models | Train a model from scratch | Pre-training your own model on your data |

As you move from scope 1 to scope 5, you own more of the stack: the data, the model, its training and its output. Your governance work grows with it.

- **Scopes 1 and 2 are buying.** You use someone else's application. Your main job is deciding what staff may share and reading the provider's terms.
- **Scopes 3 to 5 are building.** You also govern the data, the access and the output.
- **From scope 4**, your own data shapes the model itself, so its lineage and quality become your responsibility.

RAG with a pre-trained model stays in scope 3, because the model itself is not changed. The matrix checks each scope against the same security areas: governance and compliance, legal and privacy, risk management, controls, and resilience. Check the current AWS documentation for the latest version of the matrix.

## Worked example: governing a help-desk assistant

A small IT help-desk assistant uses a pre-trained Amazon Nova model in Bedrock with a knowledge base. That is scope 3. Its governance plan answers the legal team's questions:

- **Residency**: all resources are in `us-east-1`.
- **Logging**: CloudTrail for API calls; model invocation logging sends prompts and responses to a CloudWatch Logs log group.
- **Retention**: invocation logs are kept for 90 days, then deleted. 90 days is this team's choice, not an AWS rule. Your own policy and legal team decide the right number.
- **Approval and cadence**: the review group approved the use case and reviews it every quarter.
- **Transparency**: the chat window tells users they are talking to an AI assistant.

Retention takes one AWS CLI command. This assumes the log group already exists and your CLI is configured for the account:

```bash
aws logs put-retention-policy \
  --log-group-name /aws/bedrock/helpdesk-invocations \
  --retention-in-days 90

aws logs describe-log-groups \
  --log-group-name-prefix /aws/bedrock/helpdesk \
  --query "logGroups[].[logGroupName,retentionInDays]"
```

The first command prints nothing when it succeeds. The second prints a small JSON list with the log group name and the number 90 next to it.

## Try it

1. In the AWS console, in us-east-1, open **CloudWatch > Logs > Log groups** and choose **Create log group**. Log group name: `governance-demo`. Create it.
2. Select `governance-demo`, choose **Actions > Edit retention setting(s)**, pick **1 week** and save. The Retention column now shows the new setting. If the labels differ, check the current CloudWatch documentation.
3. List three AI tools your team uses or plans to use, and write the matrix scope next to each.
4. Clean up: select `governance-demo`, choose **Actions > Delete log group(s)** and confirm.

## Exam tips

- Match scope clues: public chat tool is scope 1, a business product with built-in AI is scope 2, an app on a Bedrock model (including RAG) is scope 3, fine-tuning is scope 4, training from scratch is scope 5.
- Responsibility grows from scope 1 to scope 5. Higher scope means more for you to govern.
- Data residency questions point to the Region you choose. Watch for cross-Region inference in the scenario.
- CloudTrail answers who called which API; model invocation logging captures prompts and responses.
- A review cadence means use cases are re-checked over time; governance is not a one-time approval.

## Key terms

- **Data governance**: the rules for collecting, storing, using and deleting data.
- **Data residency**: the Region where data is stored and processed.
- **Retention**: how long each kind of data is kept before deletion.
- **Review cadence**: how often an approved AI use case is reviewed again.
- **Transparency standards**: what you disclose about AI use and model limits.
- **Generative AI Security Scoping Matrix**: an AWS framework of five scopes, from consumer app to self-trained model.
