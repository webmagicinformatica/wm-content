# AWS Security Hub: security standards, findings and automation

A security team runs Amazon GuardDuty, Amazon Inspector, Amazon Macie and IAM Access Analyzer across twenty accounts and four Regions. Each service has its own console and its own idea of severity. Every morning someone opens dozens of tabs to answer one question: what needs fixing first? AWS Security Hub answers that question in one place.

## Two jobs in one service

Security Hub does two related jobs:

1. **Posture management**: it checks your resources against security standards and tells you which controls pass or fail. This part is now called **Security Hub CSPM** (cloud security posture management).
2. **Finding aggregation**: it collects findings from AWS security services and partner tools, puts them in one format and lets you sort, track and automate them.

AWS has extended Security Hub with exposure and risk correlation, which links related findings into a view of what is actually at risk. Console names and menus have changed over time, so check the current documentation for the exact layout.

## Security standards and controls

A **standard** is a set of **controls**, each one an automated check. Security Hub CSPM offers:

| Standard | What it is |
|---|---|
| AWS Foundational Security Best Practices (FSBP) | AWS's own set of best-practice controls across many services |
| CIS AWS Foundations Benchmark | Industry benchmark for account basics such as root use, MFA and logging |
| PCI DSS | Controls that support payment card industry requirements |
| NIST SP 800-53 | Controls mapped to the US government security framework |

Most controls run as **AWS Config rules** that Security Hub creates and manages for you. That has one important consequence: **AWS Config must be enabled and recording** the relevant resource types in every account and Region, or those controls can't be evaluated. Controls run when a resource changes or on a schedule, and each standard gets a **security score**: the percentage of controls that pass.

You can disable individual controls that don't apply to you, with a reason, so they stop affecting your score.

## Findings in one place

Findings arrive from GuardDuty, Amazon Inspector, Macie, IAM Access Analyzer, AWS Config, AWS Firewall Manager and many partner products. Security Hub CSPM stores them in the **AWS Security Finding Format (ASFF)**, a common JSON structure. Each finding has:

- a **severity label**: Informational, Low, Medium, High or Critical;
- a **workflow status**: New, Notified, Suppressed or Resolved, which your team sets as it works;
- a **record state**: Active or Archived, which the source service sets.

**Insights** group findings, for example "EC2 instances with the most findings", to help you prioritise.

## Many accounts and Regions

- **Delegated administrator**: in AWS Organizations, the management account names one member account to run Security Hub for everyone. It sees every member's findings.
- **Cross-Region aggregation**: you choose a **home Region** (the aggregation Region) and link other Regions. Findings, insights and control status from linked Regions are replicated to the home Region, so one view covers everything.
- **Central configuration**: from the home Region, the delegated administrator creates **configuration policies** that turn Security Hub on, pick standards and enable or disable controls for whole organizational units (OUs) or single accounts. New accounts inherit the policy.

## Automation

There are two ways to act on findings automatically:

- **Automation rules** run inside Security Hub. Each rule has criteria (for example, product name, resource tag, finding type) and actions that update fields: change severity, add a note, or set the workflow status to **Suppressed**. They apply as findings are created or updated, so a known, accepted risk never reaches your queue.
- **Amazon EventBridge** receives every new and updated finding as a `Security Hub Findings - Imported` event. A rule can send critical findings to a chat channel, open a ticket or start a remediation Lambda function. **Custom actions** let an analyst select findings in the console and send them to EventBridge on demand.

Use automation rules to change findings; use EventBridge to do something outside Security Hub.

## Worked example

You want every new critical or high finding sent to an Amazon SNS topic. The EventBridge rule's event pattern is:

```json
{
  "source": ["aws.securityhub"],
  "detail-type": ["Security Hub Findings - Imported"],
  "detail": {
    "findings": {
      "Severity": { "Label": ["CRITICAL", "HIGH"] },
      "Workflow": { "Status": ["NEW"] }
    }
  }
}
```

Separately, an automation rule matches findings for a control you have accepted in development accounts (resource tag `env` = `dev`) and sets their workflow status to Suppressed. Those findings no longer match the `NEW` filter, so they don't page anyone.

## Try it

Security Hub CSPM has a 30-day free trial per account and Region; after that it is charged per check and per finding ingested. Check the current pricing page.

1. Make sure AWS Config is recording in US East (N. Virginia).
2. In the Security Hub console, enable Security Hub CSPM with the default standards (FSBP and CIS are offered).
3. Or from AWS CloudShell:

   ```bash
   aws securityhub enable-security-hub --enable-default-standards --region us-east-1
   ```

4. After a few hours, open the standard and look at failed controls sorted by severity.
5. List critical findings:

   ```bash
   aws securityhub get-findings --region us-east-1 \
     --filters '{"SeverityLabel":[{"Value":"CRITICAL","Comparison":"EQUALS"}]}' \
     --max-items 5
   ```

6. Clean up: if you don't want to keep it, disable it with `aws securityhub disable-security-hub --region us-east-1`, and turn off the Config recorder if you created it only for this.

## Exam tips

- Failed or missing control results often mean **AWS Config isn't recording** in that account or Region.
- "One view of findings from all Regions" is **cross-Region aggregation**; "all accounts" is a **delegated administrator**.
- "Automatically suppress known findings with no code" is an **automation rule**, not a Lambda function.
- "Notify or remediate when a finding arrives" is an **EventBridge** rule on Security Hub findings.
- Security Hub collects and checks; it does not detect threats itself. GuardDuty detects, Security Hub aggregates.

## Key terms

- **Control**: one automated security check, usually backed by an AWS Config rule.
- **Security score**: the share of a standard's controls that pass.
- **ASFF**: the common JSON format for Security Hub CSPM findings.
- **Workflow status**: your team's progress on a finding.
- **Automation rule**: criteria plus actions that update findings automatically.
