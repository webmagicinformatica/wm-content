# Choosing configuration management: Systems Manager, AWS Config, AWS AppConfig and the end of AWS OpsWorks

"Configuration management" means three different jobs on AWS, and each one has its own service. Configuring what runs on your servers is one job. Checking how your AWS resources are configured is another. Changing how an application behaves while it runs is a third. Pick the wrong service and you end up fighting it, so this lesson sorts the three jobs out first.

## Three jobs, three services

| Job | Question it answers | Service |
|---|---|---|
| Server state | Is the agent installed, the patch applied, the file in place? | **AWS Systems Manager** |
| Resource compliance | Is this bucket encrypted? Has this security group changed? | **AWS Config** |
| Application settings | Should this feature be on for 10% of users? | **AWS AppConfig** |

## AWS Systems Manager: servers

Systems Manager manages EC2 instances and on-premises servers (managed nodes) through the SSM Agent.

- **State Manager** keeps nodes in a desired state by running an **association** (a document with targets and a schedule) again and again, so drift is corrected.
- **Run Command** runs a document once across many nodes, with rate and error controls.
- **Automation** runs runbooks: multi-step workflows that can call AWS APIs, wait for approval and run scripts.
- **Patch Manager** applies patch baselines during maintenance windows and reports patch compliance.
- **Distributor** packages and installs software agents.
- **Parameter Store** holds configuration values and secrets (`SecureString`) for applications and scripts.

## AWS Config: resources

AWS Config records the configuration of your AWS resources over time.

- The **configuration recorder** captures each change as a configuration item, so you can see a resource's history and relationships.
- **Config rules** (AWS managed or custom with Lambda or Guard) evaluate resources and mark them compliant or noncompliant.
- **Conformance packs** bundle rules and remediation actions and can be deployed across an organization.
- **Remediation** runs a Systems Manager Automation runbook, manually or automatically, to fix a noncompliant resource.

AWS Config does not change resources by itself: it records and evaluates, and remediation does the fixing.

## AWS AppConfig: applications

AWS AppConfig (a capability of Systems Manager) changes application behaviour at runtime without a redeploy.

- **Feature flags** and free-form configuration (JSON, YAML, text) stored in AppConfig, S3, Parameter Store or Secrets Manager.
- **Validators** (JSON Schema or a Lambda function) reject bad configuration before it is deployed.
- **Deployment strategies** roll out a change gradually: linear (for example 20% every 2 minutes) or exponential, with a bake time.
- **Rollback**: if a CloudWatch alarm fires during a deployment, AppConfig rolls back automatically.
- Applications fetch configuration through the **AppConfig Agent** (a Lambda extension or a sidecar) or the data API, with caching.

## The end of AWS OpsWorks

AWS OpsWorks Stacks, OpsWorks for Chef Automate and OpsWorks for Puppet Enterprise reached **end of life on 26 May 2024**. They can't be used any more.

- Existing Ansible playbooks run through the Systems Manager document **AWS-ApplyAnsiblePlaybooks**, and Chef recipes through **AWS-ApplyChefRecipes**, often as State Manager associations.
- Many teams move instead to immutable images (EC2 Image Builder) or containers, so there's less to configure on running servers.

If an exam answer suggests OpsWorks for a new design, treat it as out of date.

## Where infrastructure as code stops

- **CloudFormation and the CDK** create and update the resources themselves: the VPC, the instances, the bucket.
- **Configuration management** takes over after that: what runs inside the instance (Systems Manager), whether resources stay compliant (AWS Config) and how the application behaves (AppConfig).
- A common pattern: CloudFormation creates the instances and a State Manager association, and the association keeps them configured for their whole life.

## Try it

1. In Systems Manager, create a State Manager association that runs `AWS-RunShellScript` every 30 minutes on instances with a tag, and watch its compliance status.
2. In AWS Config, turn on the managed rule `s3-bucket-versioning-enabled` and look at its results.
3. In AppConfig, create a feature flag profile, deploy it with the `AppConfig.Linear20PercentEvery6Minutes` strategy and an alarm.
4. Clean up: delete the association, the rule and the AppConfig application.

## Exam tips

- "Keep instances in a desired state" or "reapply configuration on a schedule": **State Manager**.
- "Audit configuration over time", "who changed this security group", "compliance of resources": **AWS Config**.
- "Turn a feature on without redeploying", "roll out configuration gradually with automatic rollback": **AppConfig**.
- "Run existing Ansible or Chef code on AWS": Systems Manager documents, not OpsWorks.

## Key terms

- **Association**: a State Manager binding of a document to targets on a schedule.
- **Configuration item**: AWS Config's record of a resource's configuration at a point in time.
- **Feature flag**: a setting that turns application behaviour on or off at runtime.
- **Deployment strategy**: how fast AppConfig rolls a change out and how long it bakes.
