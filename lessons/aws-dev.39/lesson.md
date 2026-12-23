# AWS CodeDeploy: AppSpec, lifecycle hooks, deployment configurations and rollback

A new version of a payment function goes live for everyone at once. It has a bug that only shows with real traffic, and every payment fails for 20 minutes until someone redeploys. With **AWS CodeDeploy**, the new version would have taken 10% of traffic first, an alarm would have fired, and traffic would have moved back automatically within minutes.

## Building blocks

- An **application** holds one or more **deployment groups**: the targets (an EC2 tag or Auto Scaling group, a Lambda function alias, or an ECS service) plus settings such as the deployment configuration, alarms and rollback.
- A **revision** is what you deploy: for EC2, an archive with your files and an **AppSpec** file; for Lambda and ECS, an AppSpec that names the versions or task definition.
- Three **compute platforms**: **EC2/On-premises**, **AWS Lambda** and **Amazon ECS**.

## EC2 and on-premises

Each instance runs the **CodeDeploy agent**, which pulls the revision and runs your scripts.

- **In-place**: the application is stopped and updated on existing instances, a few at a time.
- **Blue/green**: new instances get the new version, the load balancer moves traffic to them, and the old ones are terminated or kept.

The `appspec.yml` maps files and **lifecycle hooks** to scripts:

```yaml
version: 0.0
os: linux
files:
  - source: /
    destination: /var/www/app
hooks:
  ApplicationStop:  [{ location: scripts/stop.sh }]
  BeforeInstall:    [{ location: scripts/deps.sh }]
  AfterInstall:     [{ location: scripts/config.sh }]
  ApplicationStart: [{ location: scripts/start.sh, timeout: 300 }]
  ValidateService:  [{ location: scripts/healthcheck.sh }]
```

Hooks run in order: ApplicationStop → (DownloadBundle) → BeforeInstall → (Install) → AfterInstall → ApplicationStart → ValidateService. With a load balancer there are also BlockTraffic/AllowTraffic hooks around them.

**Deployment configurations** for EC2: `OneAtATime`, `HalfAtATime`, `AllAtOnce`, or a custom **minimum healthy hosts** value.

## AWS Lambda

CodeDeploy shifts traffic between two versions behind an **alias**:

- **Canary**: e.g. `Canary10Percent5Minutes` sends 10% to the new version, then the rest after 5 minutes.
- **Linear**: e.g. `Linear10PercentEvery1Minute` adds 10% each minute.
- **AllAtOnce**.

Hooks are Lambda functions: **BeforeAllowTraffic** (test the new version before it gets traffic) and **AfterAllowTraffic** (check after the shift). Each must report success or failure back to CodeDeploy.

## Amazon ECS

Blue/green deployments with CodeDeploy use a load balancer with **two target groups** and an optional **test listener**: the new task set registers in the second group, tests run through the test listener, then production traffic shifts (all at once, canary or linear). Amazon ECS now also offers **native blue/green and canary** deployments in the service itself, without CodeDeploy.

## Rollback

Deployment groups can **roll back automatically** when a deployment fails or a **CloudWatch alarm** goes off. A rollback is a **new deployment** of the last good revision, so it gets a new deployment ID. For Lambda and ECS, traffic simply moves back to the old version.

## Troubleshooting

- EC2: check the agent is installed and running, and read its logs on the instance (`/var/log/aws/codedeploy-agent/` and the deployment script logs). A hook script that exits non-zero or times out fails the deployment.
- Permissions: the **service role** lets CodeDeploy act on your resources; instances need an **instance profile** that can read the revision from S3.
- Lambda: a hook function that never calls `PutLifecycleEventHookExecutionStatus` makes the deployment wait until it times out.

## Worked example

The payment function is deployed through SAM with `Canary10Percent5Minutes` and an alarm on its Errors metric. The buggy version receives 10% of payments; within two minutes the alarm fires, CodeDeploy stops the deployment, and the alias points 100% back to the previous version. A few payments failed instead of 20 minutes' worth.

## Try it

1. Create a Lambda function, publish version 1, and create an alias `live` pointing to it.
2. Change the code, publish version 2, and in CodeDeploy create an application (Lambda) and a deployment group with the `CodeDeployDefault.LambdaCanary10Percent5Minutes` configuration and a service role that has the `AWSCodeDeployRoleForLambda` managed policy.
3. Create a deployment with an AppSpec that moves `live` from version 1 to 2, and watch the alias weights in the Lambda console.
4. Clean up: delete the CodeDeploy application, the function and its versions.

## Exam tips

- Gradual Lambda traffic shifting with automatic rollback: **CodeDeploy** with **canary or linear** plus **alarms**.
- EC2 hook order: **ApplicationStop, BeforeInstall, AfterInstall, ApplicationStart, ValidateService**.
- Test a Lambda version before traffic: **BeforeAllowTraffic** hook.
- A rollback is a **new deployment** of the last known good revision.

## Key terms

- **AppSpec**: the file that tells CodeDeploy what to deploy and which hooks to run.
- **Deployment group**: targets plus deployment settings.
- **Canary / linear**: traffic shifting in two steps, or in equal steps.
- **Lifecycle hook**: a script or function run at a set point in a deployment.
