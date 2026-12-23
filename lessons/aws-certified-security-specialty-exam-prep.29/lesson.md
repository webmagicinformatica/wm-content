# An incident response plan on AWS: preparation, runbooks and OpsCenter

It is 2 a.m. and an alert says an access key for a production account has been used from an unfamiliar country. Who gets the call? Who is allowed to disable the key? Where do people write down what they find? If the answers are "we'll work it out", the first hour goes on arguments instead of containment. An incident response (IR) plan settles those questions before anything happens.

## The incident response lifecycle

Most plans, including the AWS Security Incident Response Guide, follow the same cycle:

| Phase | What you do |
|---|---|
| Prepare | People, access, tools, logs and practice, all in place before an incident |
| Detect and analyse | Receive the alert, confirm it is real, work out scope and impact |
| Contain | Stop the damage spreading: isolate instances, disable credentials |
| Eradicate | Remove the cause: malware, backdoor users, bad policies |
| Recover | Return to normal service from known-good images and backups |
| Learn | A post-incident review that changes the plan and the controls |

The last phase feeds the first. Every incident and every test should leave the preparation stronger.

## Playbooks and runbooks

The two words are often mixed up, and the difference matters:

- A **playbook** covers one type of incident and the **decisions** in it: when to escalate, who must approve shutting down a production system, when to involve legal, when the incident is over.
- A **runbook** is the **exact, repeatable steps** for one task: "deactivate an access key", "snapshot the volumes of an instance". A good runbook can be followed by anyone on the rota, and often it can be automated.

A playbook for a compromised instance might call three runbooks: isolate the instance, capture evidence, rebuild the service.

## Tracking incidents with Systems Manager OpsCenter

AWS Systems Manager **OpsCenter** gives you one place to track operational and security issues as **OpsItems**.

- OpsItems can be created by hand, from the API, or automatically from EventBridge rules, CloudWatch alarms and Security Hub findings.
- Each OpsItem keeps the related resources, notes, status (Open, In progress, Resolved) and similar past OpsItems.
- From an OpsItem you can run **Systems Manager Automation runbooks**, so the steps and their results are recorded next to the incident.

Automation runbooks are documents of steps that Systems Manager runs for you. AWS provides many (for example `AWS-StopEC2Instance`), and you can write your own. Check the current Systems Manager documentation for which features are available to new customers, as AWS changes some of them over time.

## Notebooks for repeatable investigation

Investigations repeat the same queries: "everything this access key did", "every rejected flow to this address". A **Jupyter notebook**, for example in Amazon SageMaker AI, keeps those queries (often Athena SQL over CloudTrail and flow logs) together with their results and the analyst's notes. The next responder runs the same notebook instead of rewriting queries under pressure, and the notebook becomes part of the record.

## People, communication and evidence

A plan names roles, not just tools:

- an **incident lead** who makes the calls, a technical lead, and someone who handles communication;
- contacts for legal, privacy and management, and when each must be told;
- the **security alternate contact** on every AWS account, so AWS can reach the right team;
- an out-of-band channel in case your normal chat or email is part of the incident.

Evidence handling is part of the plan too. Decide where evidence goes (a separate forensics account), who may touch it, and how you record **chain of custody**: who collected what, when, and its hash.

## Scenarios to plan for

Write a playbook for at least these common AWS scenarios:

- leaked IAM access keys;
- a compromised EC2 instance;
- an S3 bucket that became public;
- a compromised root user.

## Worked example: a leaked key, from alert to OpsItem

A secret scanner reports an access key in a public repository. The playbook for leaked keys says: open an incident record, page the on-call engineer, run the "deactivate key" runbook without waiting for approval, then review CloudTrail.

The on-call engineer opens the record from AWS CloudShell:

```bash
aws ssm create-ops-item \
  --title "Leaked access key in public repository" \
  --description "Key reported by secret scanning. Playbook: leaked-keys." \
  --source "ir-playbook" \
  --priority 1 \
  --severity "1"
```

The command returns an `OpsItemId` such as `oi-0123456789ab`. The engineer adds findings as notes, runs the runbooks, and finally sets the status to Resolved. The post-incident review then asks why a long-term key existed at all.

## Try it

OpsCenter charges per OpsItem; one test item costs very little, but check the current Systems Manager pricing page.

1. Open AWS CloudShell in us-east-1.
2. Run the `create-ops-item` command above and note the `OpsItemId`.
3. In the console, open **Systems Manager > OpsCenter** and find your OpsItem. Open it and look at the Overview and the Runbooks tab.
4. Mark it resolved: `aws ssm update-ops-item --ops-item-id <your-id> --status Resolved`.
5. Clean up: `aws ssm delete-ops-item --ops-item-id <your-id>`.

## Exam tips

- "What to decide" is a **playbook**; "exact steps" is a **runbook**. Questions about automating the steps point to **Systems Manager Automation**.
- "Track incidents and run runbooks from one place" points to **Systems Manager OpsCenter**.
- "Repeatable investigation queries with documented results" points to **notebooks**, for example in SageMaker AI.
- Preparation is a phase of its own. If logs, access or tools are missing when the incident starts, the plan failed in Prepare.
- Set the **security alternate contact** so AWS notices about your account reach the security team.

## Key terms

- **Incident response plan**: the roles, phases, playbooks and runbooks agreed before an incident.
- **Playbook**: the decisions and overall approach for one incident type.
- **Runbook**: exact steps for one task, manual or automated.
- **OpsItem**: a record of an issue in Systems Manager OpsCenter.
- **Chain of custody**: a record of who handled each piece of evidence, when and how.
