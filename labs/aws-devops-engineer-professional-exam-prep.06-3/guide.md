# Lab: Test infrastructure before you deploy it: an AWS CDK app with assertion tests and cdk diff

## Goal

Write a small **AWS CDK** app in TypeScript, test the CloudFormation it generates with **fine-grained assertions** (the same `npm test` a pipeline runs), catch a breaking change with a failing test, then review a real change with `cdk diff` before deploying it.

## Where and cost

- Your own AWS account: AWS CloudShell in us-east-1.
- About 40 minutes.
- Cost: nothing in practice. An empty S3 bucket, two SQS queues and the CDK bootstrap stack (an S3 bucket and an ECR repository that stay nearly empty). Destroy the app at the end.

## Before you start

- Watch the lesson "AWS CDK for developers: constructs, synth, diff, deploy and testing infrastructure".
- Sign in as your admin identity in **us-east-1** and open CloudShell. Check `node --version` (18 or later) and `npx cdk --version`.

## Step 1: Create the app

```bash
mkdir -p ~/dop-cdk && cd ~/dop-cdk
npx cdk init app --language typescript
```

This takes a minute or two and installs `aws-cdk-lib`, `constructs` and Jest. Replace the stack:

```bash
cat > lib/dop-cdk-stack.ts <<'TS'
import * as cdk from 'aws-cdk-lib';
import { Construct } from 'constructs';
import * as s3 from 'aws-cdk-lib/aws-s3';
import * as sqs from 'aws-cdk-lib/aws-sqs';

export class DopCdkStack extends cdk.Stack {
  constructor(scope: Construct, id: string, props?: cdk.StackProps) {
    super(scope, id, props);
    new s3.Bucket(this, 'Artifacts', {
      versioned: true,
      removalPolicy: cdk.RemovalPolicy.DESTROY,
      autoDeleteObjects: true,
    });
    const dlq = new sqs.Queue(this, 'Dlq', { retentionPeriod: cdk.Duration.days(14) });
    new sqs.Queue(this, 'Jobs', { deadLetterQueue: { queue: dlq, maxReceiveCount: 3 } });
  }
}
TS
```

## Step 2: Write assertion tests

```bash
cat > test/dop-cdk.test.ts <<'TS'
import * as cdk from 'aws-cdk-lib';
import { Template, Match } from 'aws-cdk-lib/assertions';
import { DopCdkStack } from '../lib/dop-cdk-stack';

const template = Template.fromStack(new DopCdkStack(new cdk.App(), 'TestStack'));

test('artifact bucket is versioned', () => {
  template.hasResourceProperties('AWS::S3::Bucket', {
    VersioningConfiguration: { Status: 'Enabled' },
  });
});

test('jobs queue sends to the DLQ after 3 receives', () => {
  template.hasResourceProperties('AWS::SQS::Queue', {
    RedrivePolicy: Match.objectLike({ maxReceiveCount: 3 }),
  });
});

test('exactly two queues', () => {
  template.resourceCountIs('AWS::SQS::Queue', 2);
});
TS
npm test
```

Jest reports `Tests: 3 passed, 3 total`. The tests run on the synthesized template, with no AWS calls, in seconds.

## Step 3: Break it and let the test catch it

```bash
sed -i 's/maxReceiveCount: 3 }/maxReceiveCount: 5 }/' lib/dop-cdk-stack.ts
npm test; echo "exit code: $?"
sed -i 's/maxReceiveCount: 5 }/maxReceiveCount: 3 }/' lib/dop-cdk-stack.ts
```

One test fails with a message showing the expected and actual `maxReceiveCount`, and the exit code is non-zero: in a CodeBuild stage this stops the pipeline before anything is deployed. The `sed` at the end puts the value back.

## Step 4: Deploy

```bash
npx cdk bootstrap
npx cdk deploy --require-approval never
```

`bootstrap` creates the `CDKToolkit` stack once per account and Region (skip it if it already exists). `deploy` synthesizes, uploads assets and creates the stack `DopCdkStack`. The output ends with the stack ARN.

## Step 5: Review a change with cdk diff

Add encryption to the queue that holds failed messages:

```bash
sed -i "s/retentionPeriod: cdk.Duration.days(14) }/retentionPeriod: cdk.Duration.days(14), encryption: sqs.QueueEncryption.SQS_MANAGED }/" lib/dop-cdk-stack.ts
npm test
npx cdk diff
```

The tests still pass. `cdk diff` shows a change to `AWS::SQS::Queue Dlq` with the property `SqsManagedSseEnabled` added, and whether it needs a replacement. Read the diff the way a reviewer would: properties that cause replacement of a stateful resource (a database, a bucket, a queue holding messages) deserve a stop. Deploy it with `npx cdk deploy --require-approval never` if you like.

## Check your work

- `npm test` passed three tests, failed when `maxReceiveCount` changed, and passed again after the fix.
- `DopCdkStack` deployed.
- `cdk diff` showed the encryption change before deployment.

## Clean up

```bash
npx cdk destroy --force
cd ~ && rm -rf ~/dop-cdk
```

`destroy` deletes the bucket (and its objects, through the auto-delete custom resource) and the queues. Keep the `CDKToolkit` stack if you use CDK elsewhere; otherwise empty its S3 bucket (it is versioned: in the S3 console choose **Empty**, which deletes every object version too) and its ECR repository, and delete the stack in the CloudFormation console.

## Troubleshooting

- **`npx cdk init` fails with `ENOSPC` or a disk error:** CloudShell's home folder (1 GB) is full; delete old folders such as earlier lab projects.
- **`This stack uses assets, so the toolkit stack must be deployed`:** run `npx cdk bootstrap` first.
- **The test file is not found:** `cdk init` names the test after the folder; with the folder `dop-cdk` it is `test/dop-cdk.test.ts`, which you overwrote.
