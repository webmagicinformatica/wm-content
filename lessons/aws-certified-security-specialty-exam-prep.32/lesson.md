# Automated remediation: EventBridge, Systems Manager Automation, Step Functions and Lambda

GuardDuty raises a high-severity finding at 3 a.m. Someone wakes up, reads it, logs in, finds the instance and changes its security group: perhaps forty minutes in all. The same change made by automation takes seconds. Automation doesn't replace responders, but for well-understood cases it closes the gap between detection and containment.

## The pattern: finding, rule, action

Almost every automated response on AWS has the same shape:

1. A **source** produces an event: GuardDuty, Security Hub, AWS Config, Macie, Inspector, or a CloudTrail API call.
2. An **Amazon EventBridge rule** matches the events you care about with an **event pattern**, for example GuardDuty findings with severity 7 or higher.
3. A **target** does something: a Systems Manager Automation runbook, a Step Functions state machine, a Lambda function, or an SNS topic that notifies people.

EventBridge only routes events. The intelligence is in the pattern you write and the action you choose.

## The actions

**Systems Manager Automation runbooks** are documents of steps that Systems Manager runs. AWS provides many (for example `AWS-StopEC2Instance` and `AWS-DisableS3BucketPublicReadWrite`), and you can write your own. A runbook can include an `aws:approve` step that pauses until named people approve, which is useful when the action could affect production. AWS Config remediation also uses these runbooks.

**AWS Step Functions** orchestrates multi-step responses: isolate, snapshot, notify, wait for a decision, then terminate or release. It keeps a visual history of every execution, handles retries and errors, and supports **human approval** with the callback pattern: the workflow sends a task token (for example in an email with approve and reject links) and waits until someone answers.

**AWS Lambda** is good for small, targeted fixes: remove one bad security group rule, deactivate one access key, tag a resource. Keep functions short and their roles narrow.

**Security Hub** adds two features:

- **Custom actions** let an analyst select findings in the console and send them to EventBridge on demand, so a human decides when the automation runs.
- **Automation rules** update findings automatically when they match criteria: change severity, set the workflow status, add a note or suppress them. They change the finding, not your resources.

## Ready-made and specialist tools

- The **Automated Forensics Orchestrator for Amazon EC2** is an AWS solution you deploy. Triggered from Security Hub, it isolates an instance and captures its memory and its disks (EBS snapshots) into a forensics account, using Step Functions and Lambda.
- **Amazon Application Recovery Controller (ARC)** moves traffic away during an incident. A **zonal shift** moves load balancer traffic away from one Availability Zone; **routing controls** act as switches that fail traffic over between replicas of an application, such as two Regions.

## When not to automate

Automation that is wrong breaks things at machine speed. A sensible path:

1. **Notify only**: send the finding to people with context.
2. **Semi-automatic**: automation prepares the fix and waits for approval.
3. **Fully automatic**: for high-confidence, low-risk cases, such as quarantining a non-production instance or blocking a public bucket that should never be public.

Watch for loops (a fix that triggers a new event that triggers the fix again), test in a non-production account, and log every action the automation takes.

## Worked example: high-severity GuardDuty findings

This event pattern matches GuardDuty findings with severity 7 or higher:

```json
{
  "source": ["aws.guardduty"],
  "detail-type": ["GuardDuty Finding"],
  "detail": {
    "severity": [{"numeric": [">=", 7]}]
  }
}
```

The rule's target is a Step Functions state machine. It tags the instance, applies the quarantine security group, snapshots the volumes, then sends an approval request. If the responder approves, the instance is stopped; if not, it stays isolated for investigation.

## Try it

EventBridge rules cost nothing to create; this test sends no real events.

1. In CloudShell (us-east-1), save the pattern above as `pattern.json`.
2. Save a test event as `event.json`:

```json
{"id": "1", "detail-type": "GuardDuty Finding", "source": "aws.guardduty", "account": "111122223333", "time": "2026-01-01T00:00:00Z", "region": "us-east-1", "resources": [], "detail": {"severity": 8}}
```

3. Run `aws events test-event-pattern --event-pattern file://pattern.json --event file://event.json`. The result is `"Result": true`. Change the severity to 5 and run it again: the result is `false`.
4. Create the rule without a target: `aws events put-rule --name scs-gd-high --event-pattern file://pattern.json`. Find it under **Amazon EventBridge > Rules**.
5. Clean up: `aws events delete-rule --name scs-gd-high`.

## Exam tips

- "Respond automatically to a finding" is **EventBridge rule + target**. EventBridge matches and routes; it does not fix anything itself.
- "Multi-step response with a human approval step" points to **Step Functions** (or an Automation runbook with `aws:approve` for a simpler flow).
- "Analyst chooses which findings to act on" points to **Security Hub custom actions**; "automatically change severity or suppress findings" points to **automation rules**.
- "Isolate and capture memory and disk of EC2 automatically" points to the **Automated Forensics Orchestrator for Amazon EC2**.
- "Move traffic away from an impaired Availability Zone" points to **ARC zonal shift**.

## Key terms

- **Event pattern**: the JSON filter an EventBridge rule uses to match events.
- **Automation runbook**: a Systems Manager document of steps, AWS-provided or custom.
- **Callback pattern**: a Step Functions task that waits for a token to be returned, for example by an approver.
- **Custom action**: a Security Hub button that sends chosen findings to EventBridge.
- **Zonal shift**: an ARC action that moves traffic away from one Availability Zone.
