# AWS CloudFormation for operators: change sets, drift, stack policies, rollback and errors

Developers write CloudFormation templates; operators keep the stacks healthy. That means previewing updates before they replace a database, spotting changes someone made by hand, protecting critical resources, and getting a failed stack moving again. This lesson is about running CloudFormation, not just writing it.

## Template anatomy, briefly

| Section | Holds |
|---|---|
| `Parameters` | values supplied at deploy time, such as an instance type |
| `Mappings` | lookup tables, such as an AMI per Region |
| `Conditions` | true or false tests, such as `IsProduction` |
| `Resources` | the only required section: what to create |
| `Outputs` | values to show or export, such as a load balancer DNS name |

**Intrinsic functions** connect them: `!Ref`, `!GetAtt`, `!Sub`, `!Join`, `!FindInMap`, `!If`, `!ImportValue`. **Pseudo parameters** such as `AWS::Region`, `AWS::AccountId` and `AWS::StackName` make templates reusable.

## Update behaviour and change sets

Every property change has an update behaviour, listed in the resource reference:

- **No interruption**: changed in place, no downtime.
- **Some interruption**: changed in place, but the resource may restart (for example an EC2 instance type).
- **Replacement**: a **new physical resource** is created and the old one deleted. For a database or a bucket with a fixed name, this can mean data loss or a failed update.

A **change set** previews an update before you run it. It lists each resource with its action (Add, Modify, Remove) and, for modifications, whether **Replacement** is True, False or Conditional. Always create and review a change set for production stacks, then execute it.

## Protecting resources

- **DeletionPolicy**: what happens to a resource when it is removed from the template or the stack is deleted: `Delete` (default for most), `Retain` (keep it), `Snapshot` (for EBS volumes, RDS, ElastiCache, Redshift and others), or `RetainExceptOnCreate`.
- **UpdateReplacePolicy**: the same choices, for the **old** resource when an update replaces it.
- **Stack policy**: a JSON document that denies updates to chosen resources, for example `Update:Replace` or `Update:Delete` on the production database. Once set, a stack policy can be changed but not removed; you can supply a temporary overriding policy for one update.
- **Termination protection**: stops the whole stack being deleted until someone turns it off.
- **IAM**: give CloudFormation a **service role** with the permissions it needs, and let operators use CloudFormation without having those permissions directly.

## Drift detection

Changes made outside CloudFormation (in the console or CLI) cause **drift**. **Detect drift** compares each supported resource's actual configuration with the template and marks it `IN_SYNC`, `MODIFIED`, `DELETED` or `NOT_CHECKED`, showing the expected and actual values. Fix drift by updating the template to match, or by updating the stack to put the resource back. AWS Config's `cloudformation-stack-drift-detection-check` rule can check this regularly.

## Rollback

- **On create failure**, CloudFormation rolls back and deletes what it created. For troubleshooting you can choose **preserve successfully provisioned resources** (or `--disable-rollback`) and fix forward.
- **On update failure**, it rolls back to the last working state.
- **Rollback triggers** watch CloudWatch alarms during an update and for a monitoring period after it (up to 180 minutes); if an alarm fires, the stack rolls back.
- **UPDATE_ROLLBACK_FAILED**: the rollback itself failed, often because a resource was changed or deleted by hand, or a dependency blocks it. Fix the cause, then choose **Continue update rollback**, optionally **skipping** the resources that can't roll back. You can't update the stack until it leaves this state.

## Bootstrapping EC2

- **cfn-init** reads `AWS::CloudFormation::Init` metadata and installs packages, writes files and starts services.
- **cfn-signal** tells CloudFormation whether the instance finished setting up.
- A **CreationPolicy** with `ResourceSignal` (count and timeout) makes the stack wait for those signals. If they don't arrive in time, the resource fails and the stack rolls back: check the instance's `/var/log/cfn-init.log` and network access to the CloudFormation endpoint.

## Reading stack events

When a stack fails, open the **Events** tab and find the **first** event with a `CREATE_FAILED` or `UPDATE_FAILED` status, scrolling from the oldest; later failures are usually just "resource creation cancelled". Its **status reason** names the cause:

| Status reason | Fix |
|---|---|
| `... already exists` | a resource with that explicit name exists: remove the name and let CloudFormation generate one, or import the resource |
| `not authorized to perform` | the user's or service role's permissions; check CloudTrail for the denied call |
| `limit exceeded` | a Service Quotas limit: request an increase or clean up |
| `Property validation failure`, `invalid value` | a wrong property in the template |
| `Resource handler returned message` with a service error | the underlying service refused, for example an invalid AMI for the Region |
| `Received 0 SUCCESS signal(s)` | the CreationPolicy timed out: bootstrapping failed |

`aws cloudformation describe-stack-events` gives the same list from the command line.

## Try it

1. Create a stack from a small template with an S3 bucket.
2. Change a tag in the template, create a **change set**, and read it before executing.
3. Change the bucket by hand in the S3 console and run **Detect drift**.
4. Delete the stack.

## Exam tips

- Preview whether an update replaces a resource: change set.
- Keep data when a resource is deleted or replaced: `DeletionPolicy` and `UpdateReplacePolicy` set to `Retain` or `Snapshot`.
- Stop updates to one critical resource: stack policy. Stop stack deletion: termination protection.
- Manual changes: drift detection.
- `UPDATE_ROLLBACK_FAILED`: fix the cause, continue update rollback, skip resources if needed.
- Wait for instance setup: CreationPolicy with cfn-signal.

## Key terms

- **Change set**: a preview of a stack update.
- **Drift**: a difference between a resource and its template.
- **Stack policy**: rules that block updates to resources.
- **Creation policy**: a wait for success signals before a resource counts as created.
