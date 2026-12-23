# Systems Manager Automation runbooks: AWS-owned and custom, approvals and rate control

At 2 a.m. a web server stops responding. The fix is always the same: create a snapshot for later analysis, stop the instance, start it again, check the health check. Done by a tired person, steps get skipped. **Systems Manager Automation** runs those steps as a **runbook**, the same way every time.

## What a runbook is

An **Automation runbook** is an SSM document of type Automation, written in YAML or JSON. It has:

- **Parameters**: inputs such as `InstanceId`
- **assumeRole**: the IAM role the automation uses to call AWS APIs
- **mainSteps**: a list of steps, each with an **action**

Common actions:

| Action | What it does |
|---|---|
| `aws:executeAwsApi` | Calls any AWS API, such as `CreateSnapshot` |
| `aws:changeInstanceState` | Stops, starts or terminates instances and waits |
| `aws:runCommand` | Runs a Run Command document on instances |
| `aws:executeScript` | Runs a Python or PowerShell script |
| `aws:waitForAwsResourceProperty` | Waits until a resource reaches a state |
| `aws:branch` | Chooses the next step from a condition |
| `aws:approve` | Pauses until named people approve |
| `aws:sleep`, `aws:assertAwsResourceProperty` | Waits, or checks a value |

## AWS-owned runbooks

AWS publishes hundreds of runbooks you can run as they are, such as:

- `AWS-RestartEC2Instance`, `AWS-StopEC2Instance`, `AWS-StartEC2Instance`
- `AWS-CreateImage`, `AWS-UpdateLinuxAmi`
- `AWS-EnableS3BucketEncryption`, `AWS-DisablePublicAccessForSecurityGroup`
- `AWSSupport-TroubleshootSSH`, `AWSSupport-ExecuteEC2Rescue`

Look in **Systems Manager > Documents > Owned by Amazon** before writing your own.

## A custom runbook

```yaml
schemaVersion: '0.3'
assumeRole: '{{ AutomationAssumeRole }}'
parameters:
  InstanceId: { type: String }
  AutomationAssumeRole: { type: String }
mainSteps:
  - name: snapshotRoot
    action: aws:executeScript
    # (script that snapshots the root volume, omitted here)
  - name: approve
    action: aws:approve
    inputs:
      Approvers: ['arn:aws:iam::111122223333:role/OnCallLead']
      MinRequiredApprovals: 1
  - name: restart
    action: aws:changeInstanceState
    inputs: { InstanceIds: ['{{ InstanceId }}'], DesiredState: stopped }
  - name: start
    action: aws:changeInstanceState
    inputs: { InstanceIds: ['{{ InstanceId }}'], DesiredState: running }
```

Each step's output can feed later steps, and `onFailure` decides whether a failed step aborts the run or moves to a clean-up step.

## Running runbooks

You can start an automation from the console, the AWS CLI (`aws ssm start-automation-execution`) or an SDK, and you can run one against many resources:

- **Targets** by tag or resource group, with a **target parameter** such as `InstanceId`
- **Concurrency** (how many at a time) and **error threshold** (when to stop)
- **Multi-account and multi-Region** execution from a central account, using roles in each target account

The **assume role** needs permission for every API the runbook calls, and the person starting it needs `iam:PassRole` for that role.

## What triggers runbooks

- An **EventBridge rule** with Systems Manager Automation as the target
- **AWS Config** remediation, manual or automatic, for non-compliant resources
- **CloudWatch alarms** through OpsCenter OpsItems or Incident Manager response plans
- **Maintenance windows** on a schedule
- **Change Manager** templates for changes that need approval

## Designing safe runbooks

A runbook that restarts the wrong instances at the wrong time does damage quickly. A few habits keep automation safe:

- **Make steps idempotent.** Running the runbook twice should leave things in the same state as running it once; check the current state before changing it.
- **Give the assume role least privilege.** Allow only the actions and resources the runbook needs, not administrator access.
- **Test on one resource first**, then widen the targets, and keep concurrency low for changes that interrupt service.
- **Add an approval** for anything destructive or customer-facing, and use `onFailure` to roll back or clean up.
- **Version your documents.** Each update creates a new version; set the default version on purpose, and keep runbooks in source control alongside your infrastructure code.
- **Write outputs** that the next step or a person can read, so a failed run is easy to understand.

## Watching an execution

Each execution shows every step's status, inputs and outputs in **Systems Manager > Automation**. Failed steps show the error, which is often a missing permission on the assume role.

## Try it

1. Launch a test instance with an SSM instance profile.
2. Open **Systems Manager > Automation > Execute automation**, choose `AWS-RestartEC2Instance`, and enter the instance ID.
3. Watch the steps run, then open each step's output.
4. Clean up: terminate the instance.

## Exam tips

- Repeatable multi-step fixes on AWS resources: Systems Manager Automation runbooks.
- Check for an AWS-owned runbook before writing a custom one.
- `aws:approve` adds a human approval; rate control limits blast radius.
- A failed step with AccessDenied usually means the automation's assume role lacks a permission.

## Key terms

- **Automation runbook**: an SSM document whose steps call AWS APIs, scripts and commands.
- **Assume role**: the IAM role an automation uses for its API calls.
- **Rate control**: concurrency and error thresholds for running against many targets.
- **aws:approve**: a step that waits for approval from named principals.
