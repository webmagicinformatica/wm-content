# Testing the plan: game days, AWS Fault Injection Service and AWS Resilience Hub

A plan that has never been tested is a guess. The phone list is out of date, a runbook assumes a role that was renamed, and nobody knows that the containment step takes forty minutes instead of five. Testing finds those gaps while the stakes are low.

## Two kinds of exercise

**Tabletop exercises** are discussions. The team sits together (or on a call), a facilitator describes a realistic scenario step by step ("GuardDuty reports an instance talking to a known command-and-control address"), and people say what they would do. Tabletops are cheap and good at finding gaps in decisions, roles and communication.

**Game days** are hands-on. The team responds to a simulated incident in a real (non-production or carefully scoped) environment: alerts fire, runbooks are run, instances are isolated. Game days find technical gaps: missing permissions, broken automation, logs that aren't where people expected.

Good scenarios come from your own threat model and past incidents: a leaked key, a crypto-mining instance, a public bucket, a DDoS against the public site, an AZ that becomes unreachable.

## AWS Fault Injection Service (FIS)

**AWS Fault Injection Service** is a managed service for controlled fault injection (chaos engineering). You describe an **experiment template**:

- **Actions**: what to break, for example `aws:ec2:stop-instances`, `aws:ec2:terminate-instances`, `aws:fis:inject-api-throttle-error` (throttle API calls made by a role) or `aws:network:disrupt-connectivity` (break network paths in a subnet).
- **Targets**: which resources, by ID or by tag, and how many (all, a count or a percentage).
- **Stop conditions**: CloudWatch alarms that end the experiment automatically if things go further than planned.
- **An IAM role** that FIS uses to act on your resources, so you control exactly what it can touch.

For incident response, FIS lets you check that your detection fires, your automation reacts and your team follows the runbook when a real fault happens, not just in theory.

## AWS Resilience Hub

**AWS Resilience Hub** assesses an application rather than breaking it.

- You describe the application from CloudFormation stacks, Terraform state, resource groups, AppRegistry or EKS clusters.
- You attach a **resiliency policy** with **RTO** (recovery time objective: how long recovery may take) and **RPO** (recovery point objective: how much data you may lose) targets for disruptions to the application, the infrastructure, an Availability Zone and a Region.
- An **assessment** estimates whether the current design meets those targets and gives **recommendations**: architecture changes, alarms, standard operating procedures and FIS experiments to run.

So the two work together: Resilience Hub says where you are weak and suggests tests; FIS runs the tests.

| | AWS Fault Injection Service | AWS Resilience Hub |
|---|---|---|
| What it does | Injects real faults | Assesses design against RTO and RPO |
| Output | What actually happened | A score and recommendations |
| Safety | Stop conditions, IAM role, tag targeting | Read-only analysis |

## Measuring the response

Every exercise should produce numbers and a list:

- **time to detect**: from the fault to the first alert someone saw;
- **time to contain**: from the alert to the moment the damage stopped;
- **runbook gaps**: steps that were missing, wrong or needed access nobody had;
- communication problems: who wasn't told, or was told late.

Then **update the plan**: fix the runbooks, the roles and the alerts, and test the change. A test that doesn't change anything was a missed chance.

## Worked example: a game day with FIS

A team wants to know whether its "instance down" alert and runbook work. They tag two test instances `GameDay=true` and write this template:

```json
{
  "description": "Stop one tagged instance for five minutes",
  "targets": {
    "web": {
      "resourceType": "aws:ec2:instance",
      "resourceTags": {"GameDay": "true"},
      "selectionMode": "COUNT(1)"
    }
  },
  "actions": {
    "stop": {
      "actionId": "aws:ec2:stop-instances",
      "parameters": {"startInstancesAfterDuration": "PT5M"},
      "targets": {"Instances": "web"}
    }
  },
  "stopConditions": [
    {"source": "aws:cloudwatch:alarm", "value": "arn:aws:cloudwatch:us-east-1:111122223333:alarm:HighErrorRate"}
  ],
  "roleArn": "arn:aws:iam::111122223333:role/fis-experiment-role"
}
```

They create it with `aws fis create-experiment-template --cli-input-json file://template.json` and start it with `aws fis start-experiment --experiment-template-id <id>`. During the run they record when the alert fired (2 minutes) and when someone acknowledged it (11 minutes). The gap was the paging rule, not the technology, so the plan changes.

## Try it

Nothing here creates resources.

1. In CloudShell (us-east-1), list the FIS actions for EC2: `aws fis list-actions --query "actions[?starts_with(id, 'aws:ec2')].id" --output text`.
2. In the console, open **AWS FIS > Experiment templates > Create experiment template** and look at the Actions, Targets and Stop conditions sections. Cancel without saving.
3. Open **AWS Resilience Hub > Resiliency policies** and look at the RTO and RPO fields for each disruption type.
4. Clean up: nothing was created.

## Exam tips

- "Inject real failures safely, with automatic stop" points to **FIS** with **stop conditions** (CloudWatch alarms).
- "Check whether the application meets RTO and RPO targets and get recommendations" points to **Resilience Hub**.
- "Practise roles and decisions with little cost" points to a **tabletop exercise**; "practise the technical response" points to a **game day**.
- After every test, **update the plan and runbooks**; the exam treats that as part of the test.

## Key terms

- **Tabletop exercise**: a discussion-based walk-through of a scenario.
- **Game day**: a hands-on simulated incident.
- **Experiment template**: the FIS definition of actions, targets, stop conditions and role.
- **Stop condition**: an alarm that ends an FIS experiment automatically.
- **RTO / RPO**: maximum recovery time / maximum data loss you accept.
