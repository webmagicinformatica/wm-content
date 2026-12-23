# AI tools across testing, deployment and troubleshooting on AWS

It's late on a Friday. The build failed with 600 lines of logs, a deployment is waiting for approval, and an alarm says checkout latency has doubled. AI tools can help at every one of these points: they can write the missing tests, summarise the failing build, draft the fix and suggest where the latency comes from. What they must not do is make the decisions on their own. The rule throughout: **AI suggests, tests and people verify, pipelines enforce.**

## Generating and running tests

- **Generate tests from code and specs.** An agent such as **Kiro** can write unit tests from a function and integration tests from a spec's acceptance criteria. Ask for edge cases: empty input, missing fields, timeouts, permissions denied.
- **Generate test events.** Ask for sample JSON events for an API Gateway request, an SQS batch or an S3 notification, then check them against real events from the Lambda console's templates or `sam local generate-event`.
- **Run them automatically.** AWS CodeBuild runs the tests on every change and publishes **test reports** and **code coverage reports**, so you can see trends and regressions.
- **Review generated tests.** A test that asserts whatever the code currently returns proves nothing. Check that each test would fail if the behaviour were wrong.

## Analysing results and failing builds

When a build or test run fails, an assistant can read the logs and **summarise the likely cause** ("the test expects `total` as a number; the handler now returns a string"), point to the commit that introduced it, and propose a fix. You confirm the cause, apply the fix and re-run the pipeline.

## Supporting CI/CD

- **Pipeline and IaC changes**: an agent can draft a CloudFormation, AWS SAM or AWS CDK change, or a new CodeBuild step. It arrives as a **pull request**, reviewed like any other change, and validated by the pipeline (linting, `cfn-lint`, change sets).
- **Environment provisioning**: generate a template for a test environment from an existing one, then deploy it through the same pipeline.
- **Post-deployment validation**: automated smoke tests and alarm checks after a deployment; an assistant can summarise the results.
- **Approvals stay human**: a **CodePipeline manual approval action** pauses the release until a person approves. AI can prepare the summary for the approver, not press the button.

## Troubleshooting

- **Amazon CloudWatch investigations** is an AI-assisted investigation feature. Start it from an alarm, a metric or a log query; it looks across related metrics, logs, traces and recent changes such as deployments, and proposes **hypotheses** with evidence. You accept or discard each finding.
- **CloudWatch Logs Insights query generation** turns a question in plain language ("show the 20 most recent errors with their request IDs") into a Logs Insights query you can read, edit and run.
- An agent in your IDE can **explain an error** and stack trace and suggest a fix in the code it can see.

## Optimisation

- **AWS Compute Optimizer** recommends Lambda memory sizes and EC2 instance types from actual usage.
- AI code review can point out **hot paths** and inefficient code: a database call inside a loop, a client created on every invocation, repeated parsing of the same data.
- Measure before and after: CloudWatch metrics and traces confirm whether the change helped.

## Amazon Bedrock in your own tooling

You can build small helpers yourself, for example a Lambda function that sends a failing build's log excerpt to a model in **Amazon Bedrock** and posts a summary to the team's channel. Apply data privacy rules first:

- **Redact secrets and personal data** before sending logs to any model.
- Amazon Bedrock doesn't use your prompts and responses to train its models or share them with model providers; use a **VPC endpoint** (AWS PrivateLink) to keep traffic private.
- Give the function least-privilege access to the logs and the model.

## Worked example

The Friday failure: the assistant summarises the build log and points to a changed response type. Kiro writes a regression test that reproduces it, then the fix; CodeBuild reports green with coverage unchanged. The release waits at the manual approval action with an AI-written summary of the change; a person approves. After deployment the latency alarm fires; a CloudWatch investigation links it to the new version's database calls in a loop, and you fix and redeploy.

## Try it

1. Create a Python Lambda function `dev-err` whose handler runs `raise ValueError("price missing for order " + str(event.get("order")))`. Deploy, and run a test event with `{"order": "o-1"}` three times.
2. In CloudWatch, open **Logs Insights**, choose the log group `/aws/lambda/dev-err`, and open the **query generator**. Ask: "show errors with their messages, most recent first". Read the generated query before you run it, then run it.
3. Check the results against the errors you caused. Edit the query if it missed something.
4. Clean up: delete the function and the log group `/aws/lambda/dev-err`.

## Exam tips

- Generate unit tests, integration tests and test events with AI tools, run them in **CodeBuild** with test and coverage reports, and review them.
- AI can draft pipeline and IaC changes, but changes go through pull requests and **manual approval actions** stay with people.
- AI-assisted root cause analysis: **CloudWatch investigations**; plain-language log queries: the **Logs Insights query generator**.
- Right-size Lambda memory and EC2: **AWS Compute Optimizer**.
- Redact sensitive data before sending logs to a model.

## Key terms

- **Regression test**: a test that keeps a fixed bug from coming back.
- **Code coverage**: the share of code that tests execute.
- **Manual approval action**: a CodePipeline step that waits for a person.
- **CloudWatch investigations**: AI-assisted operational investigations in CloudWatch.
