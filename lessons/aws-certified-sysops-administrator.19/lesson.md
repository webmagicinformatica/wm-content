# Beyond templates: the AWS CDK, Terraform and Git

CloudFormation templates are YAML or JSON. Many teams prefer to write infrastructure in a programming language, or to use one tool across several clouds. The SOA-C03 guide names the **AWS Cloud Development Kit (CDK)**, **Terraform** and **Git**. You don't need to be a developer to operate them, but you do need to know how they deploy, where they keep state, and why they fail.

## The AWS CDK

The CDK lets you define infrastructure in TypeScript, Python, Java, C# or Go. It **synthesises CloudFormation templates** and deploys them as stacks, so everything you know about stacks, events and rollback still applies.

- **App**: the program. **Stacks**: units of deployment (each becomes a CloudFormation stack). **Constructs**: building blocks.
- **Construct levels**:
  - **L1** (`CfnBucket`): one-to-one with CloudFormation resources.
  - **L2** (`Bucket`): sensible defaults and helper methods, such as `bucket.grantRead(role)`, which writes the IAM policy for you.
  - **L3** (patterns): several resources together, such as a load-balanced Fargate service.

### The commands

| Command | Does |
|---|---|
| `cdk bootstrap` | once per account and Region: creates the **CDKToolkit** stack with an S3 bucket and ECR repository for assets and IAM roles for deployment |
| `cdk synth` | produces the CloudFormation template in `cdk.out` |
| `cdk diff` | compares the synthesised template with the deployed stack |
| `cdk deploy` | deploys through CloudFormation |
| `cdk destroy` | deletes the stack |
| `cdk import` | brings existing resources under the app |

Resources default to being kept when a stack is deleted for stateful types like buckets; set `removalPolicy: DESTROY` (and `autoDeleteObjects` for buckets) for throwaway environments.

## Terraform with AWS

Terraform, from HashiCorp, uses its own language (HCL) and **providers**; the **AWS provider** calls AWS APIs directly rather than going through CloudFormation.

- `terraform init` downloads providers and configures the backend.
- `terraform plan` shows what will change; `terraform apply` makes the changes.
- **State**: Terraform records what it manages in a **state file**. For teams, keep it in an **S3 backend** with versioning and encryption, and **locking** so two people can't apply at once (S3 native lock files in recent versions, or a DynamoDB table in older setups).
- **Modules** package reusable configuration.
- `terraform import` (or `import` blocks) brings existing resources into state.
- **Drift**: `terraform plan` refreshes state and shows differences from the real resources.

Never edit the state file by hand, and protect the state bucket: it can contain sensitive values.

## Git for infrastructure

- Keep templates, CDK apps and Terraform in **Git**.
- Change through **branches and pull requests**; post the `cdk diff` or `terraform plan` output in the pull request so reviewers see the effect.
- Let a **pipeline** deploy after merge, using a role with only the permissions it needs, so people don't apply from laptops.
- Tag releases and keep history, so you can see who changed what and roll back.

## Drift and imports compared

| | CloudFormation | AWS CDK | Terraform |
|---|---|---|---|
| Preview | change set | `cdk diff` | `terraform plan` |
| Detect drift | detect drift | CloudFormation drift detection on its stacks | `terraform plan` |
| Adopt existing resources | resource import | `cdk import` | `terraform import` or `import` blocks |
| State | managed by CloudFormation | CloudFormation | state file you store |

## Common errors

| Error | Fix |
|---|---|
| CDK: bootstrap stack or version parameter not found; "requires bootstrap" | run `cdk bootstrap aws://ACCOUNT/REGION` for that account and Region |
| CDK deploy fails in CloudFormation | read the stack events, exactly as for a template |
| Terraform: "Error acquiring the state lock" | someone else is applying, or a run crashed; wait, then use `terraform force-unlock` only if you're sure no run is active |
| Wrong account or Region | check `aws sts get-caller-identity`, the profile, and the provider or environment Region |
| Access denied | the deploying role lacks permissions, or `iam:PassRole` for a role it attaches |

## Choosing

- **CloudFormation**: AWS-only, no extra tooling, StackSets and Service Catalog integration.
- **AWS CDK**: teams that want a programming language, loops and higher-level constructs, still on CloudFormation.
- **Terraform**: one tool and language across clouds and SaaS providers, with state you manage.

## Try it

1. In CloudShell, run `npm install -g aws-cdk`, then `cdk init app --language typescript` in a new folder.
2. Run `cdk synth` and read the CloudFormation template it prints.
3. Read the outputs of `cdk diff` before any deploy.

## Exam tips

- CDK produces CloudFormation; failures show in stack events.
- New account or Region with the CDK: bootstrap first.
- Terraform team state: S3 backend with locking.
- Review infrastructure changes in pull requests with plan or diff output; deploy from a pipeline.

## Key terms

- **Construct**: a CDK building block, from one resource to a whole pattern.
- **Bootstrap**: the CDK's one-time set-up of deployment resources.
- **State file**: Terraform's record of the resources it manages.
- **State lock**: a guard against two applies at once.
