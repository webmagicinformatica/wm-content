# Scoping and root cause: validating findings and investigating with Amazon Detective

GuardDuty reports that an IAM role made API calls from an IP address on a threat list. Before anyone isolates anything, three questions need answers. Is it real? How far does it reach? And how did it happen? Answering them well is the difference between closing one door and finding out, a month later, that the attacker had three.

## Triage: is the finding real?

A **true positive** is real malicious activity. A **false positive** is a wrong alert. A **benign positive** is real activity that matches the pattern but is expected, such as an approved penetration test.

Check:

- **Context**: which principal, which resource, which account and Region, and what normally happens there.
- **Expected behaviour**: a scheduled vulnerability scanner, a new deployment tool or a red team exercise. Known-good sources can go in GuardDuty trusted IP lists or suppression rules later.
- **Sample or real**: GuardDuty sample findings, created to test alerts, have `[SAMPLE]` in their title. They are not evidence of anything.
- **Corroboration**: do CloudTrail, flow logs or other findings show the same story?

## Scope: how far does it reach?

Write down, and keep updating:

- **principals**: users, roles and sessions involved, including roles assumed from them;
- **resources**: instances, buckets, keys, functions;
- **accounts and Regions**: attackers often use Regions you don't;
- **data touched**: which objects or tables were read or changed;
- **time window**: the first and last malicious activity.

Scope decides the size of the containment and whether legal or customers must be told.

## Amazon Detective

**Amazon Detective** builds a **behaviour graph** from data it collects for you:

- core sources: **CloudTrail** management events, **VPC Flow Logs** and **GuardDuty findings**;
- optional source packages: **EKS audit logs** and findings from other AWS security services through Security Hub.

From that graph it shows **entity profiles** (for a role, an instance or an IP address): what it normally does, what changed, which IPs it used and which resources it touched, with up to a year of history. Useful features:

- **Finding groups**: Detective links related findings and entities into one group, so one attack shows up as one story, not twenty separate alerts.
- **Investigations** for IAM users and roles: a report of indicators of compromise and the tactics and techniques involved.

Detective works best with GuardDuty turned on, because GuardDuty findings are one of its core sources, and it only has data from the time you enable it, so it belongs in your preparation. It is managed per Region from a delegated administrator account. It has a 30-day free trial; check the current pricing page for the rest.

## Correlating across services

Detective answers "what is connected to this?". For other questions you query the logs directly:

- **CloudTrail Lake**: SQL over CloudTrail events across accounts and Regions (closed to new customers since 31 May 2026; new accounts use Athena over the trail or CloudWatch).
- **Amazon Security Lake** with **Athena**: queries over normalised (OCSF) logs from many AWS and third-party sources.
- **CloudWatch Logs Insights**: fast queries over log groups, such as a trail delivered to CloudWatch Logs or application logs.

## Root cause analysis

Containment fixes this incident; root cause analysis stops the next one.

1. Build a **timeline** of every event from the first sign to containment.
2. Ask **five whys**: why could the role be used from outside? Because its keys leaked. Why did it have keys? Because the app ran outside AWS. Why... until you reach a process or control.
3. Name the **control that failed** or was missing.
4. Agree the **fix** that stops it happening again, with an owner and a date, and record it in a blameless post-incident review.

## Worked example

The finding names the role `scs-app-role`. In Detective, its profile shows API calls from two new IP addresses in the last day, and a finding group links the threat-list finding to a second finding about unusual S3 access from the same IP address. Scope: one role, two IP addresses, one bucket, one Region, 26 hours. A Logs Insights query over the trail's log group confirms the calls:

```
fields @timestamp, eventName, sourceIPAddress
| filter userIdentity.arn like /scs-app-role/
| stats count(*) as calls by eventName, sourceIPAddress
| sort calls desc
```

Five whys lead to long-term keys used by a build server to assume the role; the fix is IAM Roles Anywhere and an alarm on new source IPs.

## Try it

Detective has a 30-day free trial per Region (only the first time you enable it). It works without GuardDuty, but the GuardDuty sample findings in step 1 give it something to show.

1. In the console (us-east-1), open **GuardDuty > Settings** and choose **Generate sample findings** if you still have GuardDuty from the detection labs.
2. Open **Amazon Detective** and choose **Get started**, then **Enable Amazon Detective**.
3. Open **Finding groups** and **Search**, and look up an IAM role or IP address from your account. New behaviour graphs take time to fill, so expect little data at first.
4. Clean up: in **Detective > Settings > General**, choose **Disable Amazon Detective**, and archive the sample findings in GuardDuty.

## Exam tips

- "Visualise relationships between findings, roles, instances and IPs" points to **Amazon Detective**. It builds its graph from **CloudTrail, VPC Flow Logs and GuardDuty findings** (EKS audit logs optional).
- Detective is for **investigation**; it doesn't detect threats on its own or remediate anything.
- "Validate before acting" questions: check for **sample** findings, expected behaviour and corroborating logs.
- Root cause analysis ends with a **control that prevents recurrence**, not just cleaned-up resources.

## Key terms

- **True / false / benign positive**: real and malicious / wrong / real but expected.
- **Scope**: the principals, resources, accounts, Regions, data and time window involved.
- **Behaviour graph**: Detective's linked model of entities and their activity.
- **Finding group**: related findings and entities grouped as one event.
- **Five whys**: asking why repeatedly to reach the underlying cause.
