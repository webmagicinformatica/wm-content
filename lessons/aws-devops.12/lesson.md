# Extending CloudFormation: custom resources, macros, modules, nested stacks and Hooks

A platform team needs a stack to do three things CloudFormation can't do on its own: look up a value from an internal system, reuse the same twenty lines of networking in fifty templates, and refuse to create any S3 bucket without encryption. They could write scripts around every deployment. Instead, CloudFormation has extension points for exactly these jobs.

## Custom resources

A **custom resource** lets a template call your own code during create, update and delete.

- In the template it has a `ServiceToken`: the ARN of an AWS Lambda function or an Amazon SNS topic.
- CloudFormation sends a request with a `RequestType` of `Create`, `Update` or `Delete`, the resource properties, and a **response URL** (a presigned Amazon S3 URL).
- Your code does its work and **must PUT a response** to that URL with `SUCCESS` or `FAILED`, an ID and optional data that the template reads with `Fn::GetAtt`.
- If your code never responds, for example because it crashed or forgot the `Delete` case, the stack waits until the custom resource times out (up to an hour by default; a `ServiceTimeout` property can shorten it), then fails. Libraries such as `cfn-response` and the AWS CDK's custom resource framework handle the response for you.

## The registry, modules and macros

- The **CloudFormation registry** holds extensions: AWS resource types, **public third-party extensions** you activate, and **private** types, modules and Hooks you register.
- A **module** packages a reusable template fragment (for example, a standard VPC or an encrypted bucket with logging) as a type such as `MyOrg::Network::Vpc::MODULE`. Templates use it like any resource, and the module expands into its resources.
- A **macro** is a Lambda function that transforms template text before deployment. `AWS::Serverless-2016-10-31` (the transform behind AWS SAM) and `AWS::Include` are AWS-provided transforms; you can write your own with `AWS::CloudFormation::Macro`. Templates that use macros need the `CAPABILITY_AUTO_EXPAND` capability.

## Nested stacks vs cross-stack references

| | Nested stacks | Cross-stack references |
|---|---|---|
| How | An `AWS::CloudFormation::Stack` resource points to a child template | One stack `Export`s an output; others use `Fn::ImportValue` |
| Lifecycle | Children are created, updated and deleted with the parent | Stacks are deployed independently |
| Best for | Reusing a component inside one application | Sharing values between teams' stacks, such as a VPC ID |
| Watch out | Large parent updates touch many children | An export can't be changed or deleted while any stack imports it |

## Dynamic references

Keep secrets out of templates with dynamic references, resolved at deployment time:

```yaml
MasterUserPassword: '{{resolve:secretsmanager:prod/orders/db:SecretString:password}}'
ImageId: '{{resolve:ssm:/aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64}}'
```

## Hooks

**CloudFormation Hooks** run checks before a resource, a stack or a change set is created, updated or deleted. A Hook in **FAIL** mode stops the operation when the check fails; in **WARN** mode it only reports. Besides Hooks you write and register yourself, you can create **Guard Hooks** (rules written in CloudFormation Guard) and **Lambda Hooks** directly in the console. Hooks also run for resources created through AWS Cloud Control API, so they catch more than template deployments. A typical Hook blocks unencrypted buckets, public security groups or untagged resources across every stack in an account.

## Moving resources

**Resource import** brings an existing resource under a stack's management. **Stack refactoring** moves resources between stacks, or renames their logical IDs, without deleting and recreating them.

## Try it

1. Write a template with a Lambda-backed custom resource that returns a random suffix with `cfn-response`.
2. Create the stack and read the custom resource's output with `Fn::GetAtt`.
3. Delete the stack and check in the function's logs that a `Delete` request arrived and was answered.
4. Clean up: confirm the stack and its log group are deleted.

## Exam tips

- "Provision something CloudFormation doesn't support" or "run code during stack create or delete": a **Lambda-backed custom resource** that always sends a response.
- "Stack stuck for an hour on a custom resource": the function never responded, often on `Delete`.
- "Reuse a standard fragment across many templates": **modules**; "transform template text": **macros** (needs `CAPABILITY_AUTO_EXPAND`).
- "Block non-compliant resources before they are created": **CloudFormation Hooks**.
- Exported values can't be changed or removed while **imported**.

## Key terms

- **Custom resource**: a template resource backed by your own Lambda function or SNS topic.
- **Module**: a registered, reusable template fragment.
- **Macro**: a function that transforms a template before deployment.
- **Hook**: a check that runs before CloudFormation provisions resources.
