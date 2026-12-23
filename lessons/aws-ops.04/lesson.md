# AWS CloudFormation: infrastructure as code with templates and stacks

Infrastructure built by clicking through the console is hard to repeat, review or recover. **Infrastructure as code (IaC)** describes it in files instead. **AWS CloudFormation** is the AWS service that reads those files, called **templates**, and creates, updates and deletes the resources for you, as **stacks**.

## Templates

A template is a YAML or JSON file. Its main sections:

| Section | Purpose |
|---|---|
| **Parameters** | Values passed in when you create or update the stack, such as an environment name or instance type |
| **Mappings** | Lookup tables, such as an AMI ID for each Region, read with `Fn::FindInMap` |
| **Conditions** | Rules that decide whether a resource is created or how a property is set |
| **Resources** | The resources to create (the only required section) |
| **Outputs** | Values to show or export, such as a bucket name or load balancer DNS name |

Intrinsic functions connect the pieces: `Ref`, `Fn::GetAtt`, `Fn::Sub`, `Fn::If`, `Fn::ImportValue`.

```yaml
Parameters:
  Env:
    Type: String
    AllowedValues: [dev, prod]

Conditions:
  IsProd:
    Fn::Equals: [{Ref: Env}, prod]

Resources:
  DataBucket:
    Type: AWS::S3::Bucket
    Properties:
      VersioningConfiguration:
        Status:
          Fn::If: [IsProd, Enabled, Suspended]

Outputs:
  BucketName:
    Value:
      Ref: DataBucket
```

YAML templates can also use the short forms `!Ref`, `!If` and `!Equals`.

## Stacks

CloudFormation works out dependencies (a VPC before its subnets) and calls the AWS APIs in the right order. All resources in a stack are created, updated and deleted together.

- **Change sets** preview an update: which resources will be added, modified or **replaced**. Replacement matters, because replacing a database or bucket creates a new, empty one. You then execute or delete the change set.
- **Rollback on failure**: by default, a failed create or update rolls back to the last working state.
- **Drift detection** compares the real resources with the template and reports changes made outside CloudFormation.
- **DeletionPolicy** `Retain` or `Snapshot` keeps a resource, or a snapshot of it, when the stack is deleted. **Stack policies** and **termination protection** guard against accidental updates and deletion.

## Working at scale

- **StackSets** deploy one template to many **accounts and Regions** in one operation. With **service-managed permissions** in AWS Organizations, they deploy automatically to new accounts in an organizational unit, which suits baseline settings such as logging or IAM roles.
- **Nested stacks** (`AWS::CloudFormation::Stack`) let a parent template include reusable child templates, such as a standard VPC.
- **Cross-stack references**: one stack **exports** an output (for example subnet IDs) and another reads it with `Fn::ImportValue`. While a value is imported, the exporting stack can't remove or change that export.

Nested stacks suit components owned and deployed together; exports suit separate stacks with separate life cycles, such as a shared network stack used by many application stacks.

## Immutable infrastructure

With templates, you stop changing servers by hand. To change something, you update the template or the machine image and **replace** the resources:

| Changing by hand | Immutable infrastructure |
|---|---|
| Each server drifts a little | Every copy is identical |
| Hard to repeat or undo | Rebuild from the template |
| Fixes live only on the server | Fixes live in version control |

Rolling back means deploying the previous template version. The same templates rebuild an environment in a recovery Region, which makes backup and restore disaster recovery much faster.

## Tools built on CloudFormation

- **AWS CDK** (Cloud Development Kit): define infrastructure in TypeScript, Python, Java, C# or Go; the CDK **synthesizes** CloudFormation templates and deploys them as stacks.
- **AWS SAM** (Serverless Application Model): a short template syntax for Lambda functions, APIs and tables, expanded by a CloudFormation transform when deployed.
- **AWS Service Catalog**: administrators publish approved templates as **products** in portfolios; users launch them without needing broad permissions of their own.

## Worked example

A team runs the same application in `dev` and `prod`:

1. A **network stack** creates the VPC and subnets and exports the subnet IDs.
2. An **application stack** imports them, takes `Env` as a parameter and uses **conditions** to make prod Multi-AZ.
3. Every update starts with a **change set**, reviewed in a pull request.
4. A **StackSet** deploys a logging and security baseline to every account in the organization.
5. Weekly **drift detection** flags manual console changes.

## Try it

1. Save the template above as `bucket.yaml` in AWS CloudShell.
2. Create the stack:

```bash
aws cloudformation deploy --template-file bucket.yaml --stack-name iac-demo --parameter-overrides Env=dev
```

3. In the CloudFormation console, open the stack's **Resources** and **Outputs** tabs.
4. Change `Env` to `prod` in a change set (**Stack actions > Create change set for current stack**) and read the planned **Modify** before executing it.
5. Clean up: delete the stack (the bucket is empty, so it is deleted too).

```bash
aws cloudformation delete-stack --stack-name iac-demo
```

## Exam tips

- Associate-level questions about "deploy the same resources repeatably and consistently" point to **CloudFormation**.
- "Preview changes before updating production" points to **change sets**; "find manual changes" points to **drift detection**.
- "Deploy to many accounts and Regions" points to **StackSets**.
- "Share a VPC's subnet IDs with other stacks" points to **exports** and `Fn::ImportValue`.
- "Let teams launch only approved infrastructure" points to **AWS Service Catalog**.

## Key terms

- **Template**: a YAML or JSON file describing resources.
- **Stack**: the resources created from one template, managed as a unit.
- **Change set**: a preview of a stack update.
- **Drift**: a difference between the template and the real resources.
- **StackSet**: one template deployed to many accounts and Regions.
