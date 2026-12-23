# Multi-account pipelines: cross-account roles, KMS-encrypted artifacts and deployment accounts

A company keeps development, test and production in separate AWS accounts, which is good practice. Then it builds one pipeline per account, each with its own build, its own secrets and its own slightly different steps. Production gets an artifact that was never tested anywhere else. A multi-account pipeline fixes this: one pipeline, one build, the same artifact promoted from account to account.

## Why a tooling account

Most organizations put pipelines in a dedicated **tooling** (or shared services, or deployment) account:

- The pipeline, AWS CodeBuild projects and artifact storage live in one place.
- Each workload account (development, test, production) stays a separate blast radius: a mistake in one doesn't touch the others.
- People get access to the tooling account to change pipelines, and nobody needs broad access to production to deploy.

## The pieces

| Piece | Lives in | Purpose |
|---|---|---|
| CodePipeline and CodeBuild | Tooling account | Build once, orchestrate the release |
| S3 artifact bucket | Tooling account | Holds the build output between stages |
| Customer managed AWS KMS key | Tooling account | Encrypts the artifacts; shared with target accounts |
| Cross-account role | Each target account | Trusted by the tooling account; used by deploy actions |
| CloudFormation execution role | Each target account | The permissions CloudFormation uses to create resources |

## The KMS key is the usual trap

CodePipeline encrypts artifacts in its S3 bucket. By default it uses the **AWS managed key for Amazon S3**, and an AWS managed key can't be shared with other accounts. A role in the production account can't decrypt artifacts encrypted with it, so the deployment fails with an access denied error on `kms:Decrypt`.

For cross-account pipelines you create a **customer managed key**, set it as the pipeline's artifact store key, and write two policies:

- The **key policy** allows the target accounts' roles to use the key (`kms:Decrypt`, `kms:DescribeKey`, and `kms:GenerateDataKey*` if they write artifacts).
- The **bucket policy** allows those roles to read (and if needed write) objects in the artifact bucket.

## How a deploy action reaches another account

1. In each target account, create a cross-account role whose trust policy allows the tooling account (or the pipeline's service role) to assume it, with permissions to read artifacts, use the key and call the deploy service.
2. In the pipeline, set the deploy action's `roleArn` to that role. CodePipeline assumes it to run the action in the target account.
3. For AWS CloudFormation deploy actions, also pass a **CloudFormation execution role** in the target account (`RoleArn` in the action configuration). CloudFormation uses that role to create resources, so the cross-account role itself only needs to pass it and manage the stack.

```yaml
- Name: DeployProd
  ActionTypeId: {Category: Deploy, Owner: AWS, Provider: CloudFormation, Version: "1"}
  RoleArn: arn:aws:iam::111122223333:role/pipeline-deploy
  Configuration:
    ActionMode: CREATE_UPDATE
    StackName: orders-api
    TemplatePath: BuildOutput::template.yaml
    RoleArn: arn:aws:iam::111122223333:role/cfn-exec
    Capabilities: CAPABILITY_NAMED_IAM
  InputArtifacts: [{Name: BuildOutput}]
```

## Promotion and scale

- **Build once, promote**: the same artifact goes to development, then test, then production, with tests and a manual approval between them. Rebuilding for production defeats the point.
- **Many accounts and Regions**: CodePipeline has AWS CloudFormation **StackSets** deploy actions. With service-managed permissions through AWS Organizations, one action can deploy a stack to every account in an OU and several Regions.

## Common errors

- `AccessDenied` on `kms:Decrypt`: the artifact key is the AWS managed key, or the key policy doesn't include the target role.
- `AccessDenied` on `sts:AssumeRole`: the target role's trust policy doesn't name the tooling account or the pipeline role.
- The stack fails to create resources: the CloudFormation execution role lacks permissions, not the cross-account role.

## Try it

1. In a single account, open an existing pipeline's settings and note which KMS key protects its artifact store.
2. In the AWS KMS console, open that key's policy and find which principals can use it.
3. Write (don't apply) the key policy statement a role in another account would need to decrypt artifacts.
4. Nothing to clean up, because nothing was created.

## Exam tips

- "Pipeline in a central account deploys to other accounts, fails on decrypt": use a **customer managed KMS key** for artifacts and grant the target roles in the key policy.
- Cross-account deploy actions use a **role in the target account** set as the action's `roleArn`.
- CloudFormation deploy actions use a separate **CloudFormation execution role** for resource creation.
- "Deploy the same stack to every account in an OU across Regions from a pipeline": **StackSets** with service-managed permissions.

## Key terms

- **Tooling account**: the account that holds shared pipelines and build resources.
- **Artifact store**: the S3 bucket CodePipeline uses to pass files between stages.
- **Cross-account role**: a role in one account that a principal in another account is trusted to assume.
- **Execution role**: the role a service such as CloudFormation uses to act on your behalf.
