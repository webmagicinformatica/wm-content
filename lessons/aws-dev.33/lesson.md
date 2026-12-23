# AWS SAM: templates, sam build, sam local, sam sync and sam deploy

A small API with one function, one table and a queue takes about 150 lines of AWS CloudFormation: the function, its role, its permissions, the API, the stage, the event source mapping. The **AWS Serverless Application Model (AWS SAM)** writes the same thing in about 30 lines, and adds a command line tool to build, test and deploy it.

## The template

A SAM template is a CloudFormation template with one extra line:

```yaml
Transform: AWS::Serverless-2016-10-31
Globals:
  Function:
    Runtime: python3.13
    Timeout: 10
Resources:
  OrdersFunction:
    Type: AWS::Serverless::Function
    Properties:
      Handler: app.handler
      CodeUri: src/
      Environment:
        Variables:
          TABLE: !Ref OrdersTable
      Policies:
        - DynamoDBCrudPolicy:
            TableName: !Ref OrdersTable
      Events:
        PostOrder:
          Type: Api
          Properties: { Path: /orders, Method: post }
  OrdersTable:
    Type: AWS::Serverless::SimpleTable
```

The **Transform** tells CloudFormation to expand SAM resource types into ordinary resources when the stack is deployed. The main types are `AWS::Serverless::Function`, `Api` (REST API), `HttpApi`, `SimpleTable`, `LayerVersion` and `StateMachine`. You can mix them with any normal CloudFormation resource.

- **Globals** set shared properties for every function.
- **Events** wire up triggers: `Api`, `HttpApi`, `SQS`, `S3`, `Schedule`, `EventBridgeRule` and more. SAM creates the permissions and event source mappings.
- **Policies** accept **policy templates** such as `DynamoDBCrudPolicy` or `SQSPollerPolicy`, scoped to one resource, so least privilege is short to write. **Connectors** go further: you say "this function writes to that table" and SAM generates the policy.

## The development loop

| Command | What it does |
|---|---|
| `sam init` | Starts a project from a template |
| `sam validate --lint` | Checks the template, including cfn-lint rules |
| `sam build` | Installs dependencies per function into `.aws-sam/build`; `--use-container` builds inside a Lambda-like container |
| `sam local invoke -e event.json` | Runs a function locally with an event |
| `sam local generate-event sqs receive-message` | Prints a sample event |
| `sam local start-api` | Runs the API locally |
| `sam deploy --guided` | Packages, uploads and deploys via a CloudFormation change set; saves answers in `samconfig.toml` |
| `sam sync --watch` | Pushes code changes fast to a development stack |
| `sam logs --tail`, `sam remote invoke` | Reads logs and invokes the deployed function |

`sam local` commands need Docker. `samconfig.toml` can hold a section per environment (`sam deploy --config-env prod`).

**sam sync** skips CloudFormation for code-only changes and updates functions directly, so it's quick but can drift from the template. Use it for development stacks, never for production.

## Safe deployments

Two properties make a function deploy gradually:

- **AutoPublishAlias: live** publishes a new version on each deployment and points the alias at it.
- **DeploymentPreference** with a type such as `Canary10Percent5Minutes` or `Linear10PercentEvery1Minute` asks AWS CodeDeploy to shift traffic, with **alarms** and optional **pre-traffic and post-traffic hook** functions. If an alarm fires, CodeDeploy shifts traffic back.

## What happens when you deploy

`sam deploy` uploads the built code to an Amazon S3 bucket that SAM manages for you, rewrites the template so each `CodeUri` points at the uploaded file, and creates a CloudFormation **change set**. CloudFormation then runs the Transform, which expands each SAM resource. One `AWS::Serverless::Function` with an `Api` event, for example, becomes a Lambda function, an IAM role, a Lambda permission, a REST API, a deployment and a stage. You can see the expanded resources in the CloudFormation console, and everything you already know about stacks applies: rollback on failure, drift detection, outputs and exports.

## SAM and other tools

SAM is a good fit when the application is mostly serverless and the team likes declarative YAML. The AWS CDK suits teams that prefer a programming language, and `sam local invoke` can still run functions from a CDK-synthesised template. Many teams run SAM from a pipeline in AWS CodeBuild, where Docker is available for container builds.

## Worked example

A developer edits the handler, runs `sam build` and `sam local invoke -e events/post.json`, sees a bug, fixes it, and repeats in seconds. In a dev stack they use `sam sync --watch` to try it against real DynamoDB. The pipeline then runs `sam deploy --config-env prod`, and the DeploymentPreference sends 10% of traffic to the new version for 5 minutes before the rest.

## Try it

1. In CloudShell, install a matching Python first (`sudo dnf install -y python3.12 python3.12-pip`), run `sam init --runtime python3.12 --app-template hello-world --name dev-sam-try`, then `cd dev-sam-try`, `sam build` and `sam deploy --guided` with stack name `dev-sam-try`.
2. Call the API URL in the outputs, then run `sam logs --stack-name dev-sam-try --tail`.
3. Clean up: `sam delete --stack-name dev-sam-try`.

## Exam tips

- The `Transform: AWS::Serverless-2016-10-31` line marks a SAM template; SAM expands into CloudFormation.
- Fast local test of a function with an event: `sam local invoke`. Fast cloud iteration in dev: `sam sync`.
- Gradual Lambda rollout with rollback: **AutoPublishAlias** plus **DeploymentPreference** (CodeDeploy).
- Least privilege in a few lines: **SAM policy templates** or connectors.

## Key terms

- **Transform**: the macro that turns SAM resources into CloudFormation.
- **Policy template**: a named, scoped IAM policy SAM fills in.
- **samconfig.toml**: saved deploy settings, per environment.
- **DeploymentPreference**: traffic shifting settings for a function alias.
