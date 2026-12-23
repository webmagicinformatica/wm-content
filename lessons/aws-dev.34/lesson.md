# AWS CDK for developers: constructs, synth, diff, deploy and testing infrastructure

A developer is asked to add a table and give one function read and write access. In YAML that means a table resource, a policy statement with the right actions and the table's ARN, and wiring the name into an environment variable. With the **AWS Cloud Development Kit (AWS CDK)** it is three lines of TypeScript or Python, checked by the compiler and covered by unit tests like the rest of the code.

## Apps, stacks and constructs

- An **app** is your CDK program. It contains one or more **stacks**, and each stack becomes an AWS CloudFormation stack.
- Stacks are built from **constructs**, the building blocks:
  - **L1** constructs (`CfnBucket`, `CfnTable`) map one-to-one to CloudFormation resources, with no defaults.
  - **L2** constructs (`s3.Bucket`, `dynamodb.TableV2`, `lambda.Function`) add sensible defaults and helper methods.
  - **L3** constructs, or **patterns** (`ApiGatewayToLambda`-style or `ecs_patterns.ApplicationLoadBalancedFargateService`), create a whole architecture.

```typescript
const table = new dynamodb.TableV2(this, 'Orders', {
  partitionKey: { name: 'pk', type: dynamodb.AttributeType.STRING },
  pointInTimeRecoverySpecification: { pointInTimeRecoveryEnabled: true },
});
const fn = new lambda.Function(this, 'OrdersFn', {
  runtime: lambda.Runtime.NODEJS_22_X,
  handler: 'index.handler',
  code: lambda.Code.fromAsset('src'),
  environment: { TABLE: table.tableName },
});
table.grantReadWriteData(fn);
```

The **grant** method writes a least-privilege IAM policy for exactly that table, so you don't hand-write actions or ARNs.

## The command line

| Command | What it does |
|---|---|
| `cdk bootstrap` | Once per account and Region: creates the staging bucket, ECR repository and roles CDK deploys with |
| `cdk synth` | Runs your code and prints the CloudFormation template |
| `cdk diff` | Compares your code with the deployed stack |
| `cdk deploy` | Uploads assets and deploys through CloudFormation |
| `cdk destroy` | Deletes the stack |

If a deploy fails with a message about a missing bootstrap stack or staging bucket, the target account and Region haven't been bootstrapped.

## Environments and sharing values

A stack can target a specific account and Region (`env`), and you can pass **context** values (`cdk deploy -c stage=prod`) to change settings per environment. Within one app, pass constructs between stacks as normal object references; CDK creates the CloudFormation exports and imports for you.

## Testing infrastructure

CDK code is code, so test it. The **assertions** module synthesises a stack and checks the template:

```typescript
const template = Template.fromStack(stack);
template.resourceCountIs('AWS::DynamoDB::GlobalTable', 1);
template.hasResourceProperties('AWS::DynamoDB::GlobalTable', {
  Replicas: Match.arrayWith([Match.objectLike({
    PointInTimeRecoverySpecification: { PointInTimeRecoveryEnabled: true },
  })]),
});
```

(`Template` and `Match` come from `aws-cdk-lib/assertions`. On a `TableV2`, point-in-time recovery is set per replica.)

- **Fine-grained assertions** check particular properties (encryption on, recovery on).
- **Snapshot tests** compare the whole template with a saved copy, so any unexpected change shows up in review.

**Aspects** visit every construct in a stack and can add tags or report violations; rule packs such as cdk-nag use them to enforce policies like "all buckets encrypted".

## CDK, SAM or CloudFormation?

- **CloudFormation**: declarative templates, the base all three use.
- **SAM**: short YAML for serverless apps, plus strong local testing.
- **CDK**: a programming language, loops, types, reusable constructs and unit tests. `sam local invoke` can run functions from a CDK-synthesised template.

## Worked example

A team writes a stack with a table, a function and a grant. A unit test asserts point-in-time recovery is on. In the pipeline, a build step runs the tests (for example `npm test`) and `cdk synth` produces the templates, `cdk diff` is posted on the pull request so reviewers see the exact resource changes, and `cdk deploy` runs after approval.

## Try it

1. In CloudShell, run `npx aws-cdk@latest init app --language typescript` in an empty folder, then `npx cdk bootstrap` once.
2. Add an S3 bucket with versioning, run `npx cdk synth`, then `npx cdk deploy`.
3. Clean up: set `removalPolicy: RemovalPolicy.DESTROY` and `autoDeleteObjects: true` on the bucket, run `npx cdk deploy` again so the change takes effect, then run `npx cdk destroy`. Bootstrap resources can stay; they cost almost nothing.

## Exam tips

- "Deploy fails: bootstrap stack not found": run **cdk bootstrap** in that account and Region.
- Preview changes: **cdk diff**. See the template: **cdk synth**.
- Least-privilege access between resources: **grant** methods.
- Unit-test infrastructure: the **assertions** module (fine-grained and snapshot tests).

## Key terms

- **Construct**: a CDK building block (L1, L2 or L3).
- **Bootstrap**: one-time setup of CDK resources per account and Region.
- **Synthesis**: turning CDK code into a CloudFormation template.
- **Aspect**: code that visits every construct to check or change it.
