# Infrastructure as code with guardrails: StackSets, cfn-lint and CloudFormation Guard

Your security baseline is a list: an IAM role for the security team, a Config rule set, an SNS topic for alerts, a log bucket. You need it in 50 accounts today and in every new account next month. Clicking through the console 50 times gives you 50 slightly different setups. Infrastructure as code (IaC) gives you one reviewed template, deployed the same way everywhere, and checked before it runs.

## Why IaC is a security control

- **Reviewed**: a template goes through a pull request, so a second person sees every security group and policy before it exists.
- **Repeatable**: the same template produces the same result in every account and Region.
- **Detectable**: CloudFormation can compare what is deployed with the template and show **drift**, so manual changes stand out.
- **Checkable**: tools can test a template against your rules before anything is created.

## CloudFormation StackSets

A **stack set** deploys one template as **stack instances** to many accounts and Regions.

| Permission model | How it works | Best for |
|---|---|---|
| **Self-managed** | You create an administration role and execution roles in each target account | Accounts outside an organization |
| **Service-managed** | Uses AWS Organizations trusted access; you target **OUs** | Organizations, and new accounts |

With service-managed permissions you can turn on **automatic deployment**. When an account joins a target OU, StackSets deploys the stack to it. When an account leaves, StackSets deletes or keeps the stack, as you choose. You can also register a **delegated administrator** for StackSets, so the security team doesn't need the management account. Note that service-managed stack sets don't deploy to the management account itself.

## Check templates before deployment

Three tools catch problems at three points:

- **cfn-lint** (CloudFormation Linter): an open-source tool that checks a template against the CloudFormation resource specification. It finds wrong property names, invalid values and type errors. It catches *mistakes*, not *policy* breaches.
- **CloudFormation Guard (cfn-guard)**: an open-source **policy as code** tool. You write rules in a small language (for example, "every S3 bucket must have a public access block") and run `cfn-guard validate` against templates. Guard reads any JSON or YAML, so it can also check other files, such as a Terraform plan exported as JSON.
- **CloudFormation Hooks**: run inside CloudFormation before a resource is created or updated. A hook in fail mode **blocks** a non-compliant stack, even if someone skipped the checks in the pipeline. Hooks can use Guard rules or a Lambda function. Control Tower's proactive controls are built on hooks.

Use cfn-lint and Guard in the pipeline for fast feedback, and hooks as the last line that can't be skipped.

## Terraform and other IaC

The idea is the same with Terraform: **scan before apply**. Run `terraform plan`, export the plan as JSON, and check it with a policy tool (Guard or an open-source scanner) in the pipeline. Block the apply if a rule fails.

## Drift detection and stack policies

- **Drift detection** compares each resource with the template and reports `IN_SYNC` or `DRIFTED`. Run it on a schedule, or use the AWS Config rule that checks for CloudFormation stack drift.
- A **stack policy** protects chosen resources from updates, for example to stop a stack update from replacing a production database.
- **Termination protection** stops a stack from being deleted by mistake.

## Worked example

The security team keeps `baseline.yaml` in a repository. The pipeline runs:

```bash
cfn-lint baseline.yaml
cfn-guard validate --data baseline.yaml --rules s3-rules.guard
```

The Guard rule file says:

```
let buckets = Resources.*[ Type == 'AWS::S3::Bucket' ]

rule s3_bucket_protected when %buckets not empty {
  %buckets.Properties.BucketEncryption exists
  %buckets.Properties.PublicAccessBlockConfiguration.BlockPublicAcls == true
  %buckets.Properties.PublicAccessBlockConfiguration.RestrictPublicBuckets == true
}
```

A change adds a log bucket with no public access block, so Guard reports `FAIL` and the pipeline stops. After the fix, the team deploys with a service-managed stack set to the Workloads OU:

```bash
aws cloudformation create-stack-set --stack-set-name security-baseline \
  --template-body file://baseline.yaml --capabilities CAPABILITY_NAMED_IAM \
  --permission-model SERVICE_MANAGED \
  --auto-deployment Enabled=true,RetainStacksOnAccountRemoval=false

aws cloudformation create-stack-instances --stack-set-name security-baseline \
  --deployment-targets OrganizationalUnitIds=ou-abcd-workloads --regions us-east-1
```

Every account in the OU gets the baseline, and so does every account added later.

## Try it

In CloudShell (us-east-1). Nothing is created in AWS.

1. Install cfn-lint: `pip install --user cfn-lint`.
2. Create `bad.yaml` with a misspelt property:
   ```yaml
   Resources:
     LogBucket:
       Type: AWS::S3::Bucket
       Properties:
         BucketNmae: my-log-bucket
   ```
3. Run `cfn-lint bad.yaml`. Expect an error that `BucketNmae` is not a valid property.
4. Fix the name to `BucketName` and run it again; the error is gone.
5. Clean up: `rm bad.yaml`.

## Exam tips

- "Deploy a baseline to every account in an OU, including accounts created later" points to **StackSets with service-managed permissions and automatic deployment**.
- cfn-lint finds template errors; Guard checks templates against **your** security rules. A question about "policy as code" points to Guard.
- "Block non-compliant resources even if someone deploys outside the pipeline" points to **CloudFormation Hooks** (or Control Tower proactive controls).
- Drift detection finds manual changes; a stack policy prevents unwanted updates to chosen resources.

## Key terms

- **Stack set**: one template deployed as stack instances to many accounts and Regions.
- **Service-managed permissions**: StackSets permissions that use Organizations and target OUs.
- **cfn-lint**: a linter for CloudFormation templates.
- **CloudFormation Guard**: a policy-as-code tool that validates JSON or YAML against rules.
- **CloudFormation Hook**: a check that runs before CloudFormation provisions a resource.
- **Drift**: a difference between a deployed resource and its template.
