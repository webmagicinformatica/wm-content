# Governed, reusable infrastructure: AWS Service Catalog, CloudFormation Guard and AWS CDK Aspects

Every team in a company writes its own CloudFormation for an S3 bucket. Some turn on encryption, some forget versioning, one makes the bucket public by accident, and the security team spends its week reading templates. A platform team can do better: publish approved building blocks that are easy to use, and check every template automatically before it is deployed.

## Two halves of governed infrastructure

- **Make the right way easy**: approved, reusable patterns teams can launch or import (AWS Service Catalog products, CloudFormation modules, AWS CDK construct libraries).
- **Make the wrong way fail early**: policy-as-code checks that run in the pipeline or at deployment (CloudFormation Guard, cdk-nag, CDK Aspects, CloudFormation Hooks).

## AWS Service Catalog

**AWS Service Catalog** lets a central team publish approved infrastructure as **products** in **portfolios**.

- A **product** is a CloudFormation template (or a Terraform configuration) with **versions**, such as `approved-bucket v1` and `v2`.
- A **portfolio** groups products and grants access to IAM users, groups or roles.
- **Constraints** control how products are used:
  - **Launch constraint**: an IAM role that Service Catalog assumes to provision the product, so users don't need permissions to create the resources themselves.
  - **Template constraint**: limits parameter values (for example, only `t3` instance types).
  - **Notification constraint**: sends stack events to an SNS topic.
  - **Tag update constraint**: whether users may change tags after launch.
- **Sharing**: portfolios can be shared with other accounts or across an AWS Organizations organization or OU, and recipient accounts import them.
- **AppRegistry** groups stacks and resources into applications with attributes, so you can see what belongs to what.

The launch constraint is the key idea: a developer with almost no IAM permissions can still provision a compliant database, because Service Catalog does it with the launch role.

## Reusable building blocks for code

- **CloudFormation modules** in the private registry package a compliant fragment as a type.
- **AWS CDK construct libraries**: L1 constructs map one-to-one to CloudFormation resources, L2 constructs add sensible defaults, and L3 constructs (patterns) combine many resources. A platform team publishes its own constructs, such as `SecureBucket`, through AWS CodeArtifact, and teams install them like any package.

## Policy as code

- **AWS CloudFormation Guard** evaluates JSON or YAML templates against rules you write in its domain-specific language. `cfn-guard validate` exits non-zero on a violation, so it works as a pipeline gate, and the same rules can run as a **Guard Hook** at deployment.

```
let buckets = Resources.*[ Type == 'AWS::S3::Bucket' ]
rule bucket_versioning_on when %buckets not empty {
  %buckets.Properties.VersioningConfiguration.Status == 'Enabled'
}
```

- **CDK Aspects** visit every construct in a CDK app before synthesis. An Aspect can report an error (for example, an unencrypted bucket) or change the construct (add a tag or turn on encryption).
- **cdk-nag** is an open-source set of Aspects with rule packs, such as AWS Solutions, that check CDK apps against best practices.

## Change management for infrastructure as code

- Every change goes through a **pull request** and review.
- The pipeline creates a **change set** and shows what will be added, modified or replaced before anyone approves it.
- **Stack policies** protect critical resources (such as a production database) from accidental replacement during updates.

## Try it

1. In the Service Catalog console, create a portfolio and a product from a small S3 bucket template.
2. Add a launch constraint with a role that can create the bucket stack.
3. Give a test role access to the portfolio, switch to it, and launch the product.
4. Clean up: terminate the provisioned product, then delete the product, portfolio, constraint and roles.

## Exam tips

- "Let developers provision approved resources without giving them broad IAM permissions": **Service Catalog** with a **launch constraint**.
- "Share approved products with all accounts in an organization": **portfolio sharing** through AWS Organizations.
- "Check templates against rules in the pipeline": **CloudFormation Guard** (or **cfn-lint** for syntax and best practices).
- "Enforce a rule on every construct in a CDK app": **Aspects**, often through **cdk-nag**.

## Key terms

- **Portfolio**: a set of Service Catalog products shared with users or accounts.
- **Launch constraint**: the role Service Catalog uses to provision a product.
- **Policy as code**: rules about infrastructure written as code and checked automatically.
- **Aspect**: CDK code that visits every construct to check or change it.
