# Lab: Deploy a stack with the AWS CDK

**Goal:** create a small AWS CDK app, see the CloudFormation it produces, and use `cdk diff` and `cdk deploy` to make and preview changes.

**Where and cost:** your own AWS account, us-east-1, in AWS CloudShell and the CloudFormation console. About 25 minutes. An empty S3 bucket costs nothing; the CDK bootstrap stack's bucket and repository cost cents or nothing while nearly empty. Destroy the app at the end.

**Before you start:** sign in as your admin identity, check the Region is **US East (N. Virginia)**, and open **AWS CloudShell**.

## 1. Check the CDK CLI

CloudShell includes the CDK CLI. Check it:

```bash
cdk --version
```

If the command isn't found, install it with `npm install -g aws-cdk` (prefix it with `sudo` if you get a permissions error).

## 2. Create an app

```bash
mkdir -p ~/cdk-lab && cd ~/cdk-lab
cdk init app --language typescript
ls
```

`cdk init` creates the project and installs its packages, which takes a minute or two. The stack is defined in `lib/cdk-lab-stack.ts`.

## 3. Add a bucket

Replace the stack file with this:

```bash
cat > lib/cdk-lab-stack.ts <<'TS'
import * as cdk from 'aws-cdk-lib';
import { Construct } from 'constructs';
import * as s3 from 'aws-cdk-lib/aws-s3';

export class CdkLabStack extends cdk.Stack {
  constructor(scope: Construct, id: string, props?: cdk.StackProps) {
    super(scope, id, props);

    new s3.Bucket(this, 'LabBucket', {
      versioned: true,
      encryption: s3.BucketEncryption.S3_MANAGED,
      blockPublicAccess: s3.BlockPublicAccess.BLOCK_ALL,
      removalPolicy: cdk.RemovalPolicy.DESTROY,
      autoDeleteObjects: true,
    });
  }
}
TS
```

`removalPolicy: DESTROY` and `autoDeleteObjects` let `cdk destroy` remove the bucket and its objects. Use them only for throwaway environments.

## 4. Bootstrap, then synthesise

Bootstrap once per account and Region:

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
cdk bootstrap aws://$ACCOUNT/us-east-1
```

This creates a CloudFormation stack called **CDKToolkit** with an S3 bucket and an ECR repository for assets, and IAM roles for deployments.

Now see the CloudFormation the app produces:

```bash
cdk synth | head -60
```

One L2 `Bucket` became an `AWS::S3::Bucket` with versioning, encryption and public access settings, plus a bucket policy and a custom resource (a Lambda function) that empties the bucket on delete.

## 5. Diff and deploy

```bash
cdk diff
cdk deploy --require-approval never
```

`cdk diff` lists everything that will be created. `cdk deploy` runs it through CloudFormation. Open the **CloudFormation console** and find the **CdkLabStack** stack, with its events and resources.

## 6. Change a property and preview it

Add a lifecycle rule that deletes old versions after 30 days. Edit `lib/cdk-lab-stack.ts` and add this line inside the bucket's properties, after `versioned: true,`:

```typescript
      lifecycleRules: [{ noncurrentVersionExpiration: cdk.Duration.days(30) }],
```

You can make the change with `nano lib/cdk-lab-stack.ts`, or with:

```bash
sed -i "s/versioned: true,/versioned: true,\n      lifecycleRules: [{ noncurrentVersionExpiration: cdk.Duration.days(30) }],/" lib/cdk-lab-stack.ts
```

Then preview and deploy:

```bash
cdk diff
cdk deploy --require-approval never
```

`cdk diff` shows a change to the bucket's `LifecycleConfiguration`, and nothing else. In a team you would paste this diff into the pull request for review.

## Check your work

- The CloudFormation console shows **CdkLabStack** in **UPDATE_COMPLETE**, with the bucket in its **Resources** tab.
- The second `cdk diff` showed only the lifecycle change before you deployed it.

## Clean up

```bash
cdk destroy --force
cd ~ && rm -rf ~/cdk-lab
```

The **CDKToolkit** stack can stay if you'll use the CDK again. Otherwise, delete the **CDKToolkit** stack in CloudFormation, then empty (all versions) and delete its staging bucket `cdk-hnb659fds-assets-<account>-us-east-1` in the S3 console: the stack keeps that bucket when it is deleted.
