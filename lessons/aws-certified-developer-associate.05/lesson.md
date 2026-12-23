# Final review: Testing, Deployment, Troubleshooting and Optimization (Domains 3 and 4)

Domains 3 and 4 are **44%** of the scored questions, and they reward people who have actually deployed and debugged applications. This review lists the facts and traps worth having at your fingertips. Anything unfamiliar: reread that lesson's Exam tips.

## Packaging

- Lambda **.zip**: 50 MB zipped direct upload, **250 MB unzipped** including layers. **Layers**: up to five, extracted to `/opt`, pinned by version. **Container images**: up to **10 GB**, from Amazon ECR.
- Build dependencies for the function's **architecture** (x86_64 or arm64).
- **ECR**: immutable tags (commit SHA) and **tag immutability**; **enhanced scanning** with Amazon Inspector; **lifecycle policies** for old images; CodeBuild needs **privileged mode** for Docker.

## Configuration

- **Build once, configure per environment**.
- **Parameter Store** hierarchies (`/app/prod/...`), SecureString with KMS; **Secrets Manager** for rotation; dynamic references in CloudFormation.
- **AppConfig** feature flags with gradual deployment strategies and **rollback on an alarm**.
- **Lambda aliases** per environment; **API Gateway stage variables**; **Amplify** variables per branch.

## Testing

- **SAM**: the Transform line; `sam build`, `sam local invoke` with events, `sam local generate-event`; `sam sync` only for development.
- **CDK**: `cdk bootstrap` once per account and Region; `synth`, `diff`, `deploy`; **assertions** and snapshot tests.
- **Mocks** for unit tests; **API Gateway mock integrations** for external dependencies; **integration tests** against real services in isolated stacks per branch or pull request.
- AI assistants can draft tests and fixtures; review what they generate.

## Deployment

- **CloudFormation**: **change sets** preview replacements; **DeletionPolicy/UpdateReplacePolicy** protect data; the **first failed event** explains a failure; `continue-update-rollback` for `UPDATE_ROLLBACK_FAILED`.
- **CodeBuild**: phases install, pre_build, build, post_build; secrets from Parameter Store or Secrets Manager; caching; test reports.
- **CodePipeline**: build once, promote the same artifact; manual approvals with SNS; cross-account roles with KMS and bucket access.
- **CodeDeploy**: EC2 hooks ApplicationStop → BeforeInstall → AfterInstall → ApplicationStart → ValidateService; Lambda **canary/linear/all at once** with BeforeAllowTraffic and AfterAllowTraffic; **alarm-based rollback**.
- **ECS**: **task execution role** (pull, logs, injected secrets) vs **task role** (your code); minimumHealthyPercent and maximumPercent; **deployment circuit breaker**.
- **Elastic Beanstalk**: all at once, rolling, rolling with additional batch, **immutable**, traffic splitting; blue/green by **swapping URLs**.

## Observability

- **Structured JSON logs** with request and business IDs; never log secrets.
- **Logs Insights** for queries; **metric filters** for alarms on log patterns; **subscription filters** to stream logs.
- **EMF** for custom metrics without API calls; **high-resolution** for one-second data; alarms with **missing data** handling; **EventBridge** for deployment and pipeline events; **Service Quotas** alarms.
- **Tracing**: segments and subsegments; **annotations** are indexed, metadata isn't; active tracing for Lambda; X-Ray SDK in maintenance mode, move to **OpenTelemetry/ADOT**.

## Troubleshooting

- **403**: the role in use, resource and key policies, `decode-authorization-message`.
- **429**: throttling; backoff with jitter, caching, queues, quotas.
- **502**: Lambda proxy response shape. **504**: integration timeout. `Task timed out`: slow downstream or VPC without a route.
- **Duplicates from SQS**: visibility timeout too short.
- **ECS stopped reason**, **CodeDeploy hook logs**, **CodeBuild phase**, **stack events**.

## Optimization

- Measure first: Duration, Throttles, **IteratorAge**, oldest message age, IntegrationLatency.
- Memory tuning; provisioned and reserved concurrency; batch size and window; parallelization factor.
- Clients outside the handler; **RDS Proxy** for many functions.
- Caching layers: **CloudFront**, **API Gateway** (REST, default TTL 300 s), **ElastiCache** (lazy loading, write-through), **DAX**.

## Worked example

"After a deployment, ECS tasks stop with `CannotPullContainerError`." It's a start-up failure: check the image tag exists in ECR and the **task execution role** can pull from ECR (and, in private subnets, that there's a route to ECR through endpoints or NAT). The task role isn't involved yet.

## Try it

1. Write the five CodeDeploy EC2 hooks in order from memory, then check.
2. Name the first place to look for each of 403, 429, 502 and 504.
3. Nothing to clean up.

## Exam tips

- Start-up failures (pull, logs, injected secrets) point to the **execution role**; runtime AWS calls point to the **task role**.
- Immutable is the safest Beanstalk policy on EC2; swap URLs for blue/green.
- Treat missing data as breaching when silence is a problem.

## Key terms

- **Change set**: a preview of a stack update.
- **Circuit breaker**: ECS's automatic stop and rollback of failing deployments.
- **IteratorAge**: how far a stream consumer is behind.
