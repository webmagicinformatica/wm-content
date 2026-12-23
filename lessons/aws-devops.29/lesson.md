# Troubleshooting failed deployments: CodePipeline, CodeBuild, CodeDeploy and CloudFormation

The pipeline turned red twenty minutes before a release window. The deploy stage says "Failed", and the team starts guessing: a bad commit, a permissions change, a flaky test, an AWS problem. Guessing wastes the window. Almost every pipeline failure explains itself if you follow the same path every time: from the failing action, to its logs, to the exact line that names the cause.

## Start at the pipeline

In the CodePipeline console, open the failed **execution**. The execution summary shows which **stage** and which **action** failed, with a short error message and a **Details** link into the service that ran the action: a CodeBuild build, a CodeDeploy deployment or a CloudFormation stack. Always follow that link instead of retrying first; a retry can hide the evidence.

## CodeBuild

- **Phase details** show which phase failed (for example `INSTALL`, `PRE_BUILD`, `BUILD` or `UPLOAD_ARTIFACTS`) and a reason such as `COMMAND_EXECUTION_ERROR ... exit status 1`.
- The **build log** in CloudWatch Logs shows the last commands before the failure. A non-zero exit code from any command fails the phase.
- **Access denied** errors usually mean the build's **service role** is missing a permission, for example to read a parameter, pull from Amazon ECR or write to an S3 bucket.
- A build running **in a VPC** needs a route out: a NAT gateway for internet access, or VPC endpoints for AWS services. Without one, downloads and AWS API calls time out.
- Building Docker images inside the build needs **privileged mode** on the project.

## CodeDeploy on EC2

A deployment on EC2 runs **lifecycle events** on each instance: `ApplicationStop`, `DownloadBundle`, `BeforeInstall`, `Install`, `AfterInstall`, `ApplicationStart` and `ValidateService`. The console shows which event failed on which instance.

- **Agent log**: `/var/log/aws/codedeploy-agent/codedeploy-agent.log`.
- **Script output**: each deployment's `logs/scripts.log` under `/opt/codedeploy-agent/deployment-root/`, which holds what your hook scripts printed.

Common causes:

- The **CodeDeploy agent** is not installed or not running, so the deployment waits and then fails.
- The instance has no **instance profile**, or its role cannot read the revision from S3.
- A hook script **times out**: it ran longer than the `timeout` set for it in the AppSpec file.
- A script exits with an error, for example a `ValidateService` check that cannot reach the application.

## CodeDeploy for Amazon ECS and AWS Lambda

These deployments shift traffic rather than install files. Failures usually come from:

- a **hook** Lambda function, such as `BeforeAllowTraffic` or `AfterAllowTraffic`, that reports `Failed`;
- a **CloudWatch alarm** attached to the deployment group going into `ALARM`, which triggers an automatic rollback;
- new **ECS tasks failing** load balancer health checks, so the replacement task set never becomes healthy.

## AWS CloudFormation

- In the stack's **Events** tab, sort by time and find the **first** `CREATE_FAILED` or `UPDATE_FAILED` event. Later failures often only say "Resource creation cancelled".
- **UPDATE_ROLLBACK_FAILED**: the rollback itself failed, often because a resource was changed or deleted outside CloudFormation. Fix the cause, then run **continue-update-rollback**, if needed with `--resources-to-skip` for resources that cannot be rolled back.
- **DELETE_FAILED** on an S3 bucket: the bucket is not empty. Empty it, or use a retain policy.
- **InsufficientCapabilities**: templates that create IAM resources or use macros need `CAPABILITY_IAM`, `CAPABILITY_NAMED_IAM` or `CAPABILITY_AUTO_EXPAND`.

```bash
aws cloudformation describe-stack-events --stack-name web-prod \
  --query "StackEvents[].[ResourceStatus,LogicalResourceId,ResourceStatusReason]" --output text
```

## Signals after the deployment

A deployment can succeed and still break the application. **CloudWatch Synthetics canaries** run scripted checks against your endpoints; if a canary starts failing after a release, alarm on it and use the alarm to roll back.

## A fixed order

1. Read the failing action and its error message.
2. Open its logs: build log, agent and script logs, or stack events.
3. If it looks like permissions, check **CloudTrail** for `AccessDenied` events from the role involved.
4. Then check what changed recently: the commit, the template, the role, the AMI.

## A worked example

The deploy stage fails. The Details link opens a CodeDeploy deployment where `ValidateService` failed on two instances. The scripts log shows the health check script could not connect to the application's port. The agent log shows the application start script ran, but the new version needs an environment variable that was never added. The team adds it to the parameter store path that the start script reads, and the next release passes.

## Try it

1. Create a CodeBuild project with a buildspec whose `build` phase runs `exit 1`.
2. Start a build and open **Phase details** to see which phase failed and why.
3. Open the build log and find the failing command.
4. Clean up: delete the project and its CloudWatch log group.

## Exam tips

- CodeDeploy stuck or failing on every instance: check that the **agent** is running and the **instance profile** can read S3.
- CloudFormation failures: the **first** failed event holds the cause; `UPDATE_ROLLBACK_FAILED` needs **continue-update-rollback**.
- CodeBuild in a VPC timing out: add a **NAT gateway or VPC endpoints**; Docker builds need **privileged mode**.
- Roll back automatically when the release hurts users: **CloudWatch alarms** on the deployment group, including Synthetics canary alarms.

## Key terms

- **Lifecycle event**: a step of a CodeDeploy deployment where hook scripts run.
- **Phase details**: CodeBuild's record of each build phase and its result.
- **continue-update-rollback**: resumes a failed CloudFormation rollback.
- **Canary (Synthetics)**: a scripted check that runs against an endpoint on a schedule.
