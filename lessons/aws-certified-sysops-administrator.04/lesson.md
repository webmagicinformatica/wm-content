# AI help for operations: AWS DevOps Agent and Kiro

The SOA-C03 exam guide names two AI tools in its monitoring and automation tasks: **AWS DevOps Agent** and **Kiro**. You don't need to know their menus. You do need to know what each one is for, where it fits next to CloudWatch, Systems Manager and EventBridge, and how to use it without giving up control.

## AWS DevOps Agent

AWS DevOps Agent became generally available in March 2026. It is an AI agent that helps during and after incidents.

- **Starts an investigation** from an alarm, a ticket or a person's request.
- **Gathers evidence**: metrics, logs and traces from CloudWatch and other observability tools, plus recent changes such as deployments and configuration updates from your code and pipeline tools.
- **Builds a timeline** and a likely root cause, with the evidence it used.
- **Suggests mitigations**, such as rolling back a deployment or scaling a resource, and longer-term **prevention** ideas once the incident is over.

You set it up in an **agent space**: a boundary that says which AWS accounts it can see, which tools it connects to (observability, source control, pipelines, ticketing and chat), and who can use it. Access to AWS resources is through IAM roles you grant.

The important operating rule: **the agent investigates and recommends; people approve changes**. Treat a proposed rollback like any other change request.

## Kiro

Kiro is an AI development environment, with a command line interface, that turns a request into a **spec** (requirements, a design and tasks) and then into code. For a CloudOps engineer it is useful for:

- writing or fixing a **Systems Manager Automation runbook** in YAML
- writing a **Lambda remediation function** for an EventBridge rule
- drafting **CloudFormation, AWS CDK or Terraform** for a fix you want to make repeatable
- explaining an unfamiliar script before you run it

## Where they fit

| Need | First choice | Where AI helps |
|---|---|---|
| Know something is wrong | CloudWatch alarms, AWS Health | DevOps Agent starts from the alarm |
| Find the cause quickly | Logs Insights, X-Ray, CloudTrail | DevOps Agent correlates them into a timeline |
| Fix it automatically next time | EventBridge, Systems Manager Automation, Config remediation | Kiro drafts the runbook or function |
| Make the fix repeatable | CloudFormation, AWS CDK, Terraform | Kiro drafts the template |

The managed services still do the detecting, routing and fixing. AI tools shorten the human parts: investigating, and writing automation.

## Using AI output safely

- **Review before running.** Read every command, policy and template an AI tool produces.
- **Least privilege.** Give the agent read access for investigation; keep write access with people or with reviewed automation.
- **Test in a sandbox account** before production, and deploy through your normal pipeline.
- **Keep an audit trail.** CloudTrail still records what was changed and by whom.
- **Check facts.** A suggested root cause is a hypothesis backed by evidence; confirm it.

## Reading exam questions

If a question asks how to **speed up investigation** of operational incidents by correlating telemetry and recent deployments with little effort, AWS DevOps Agent is the fit. If it asks how to **create or update automation code**, such as a runbook or an IaC template, faster, Kiro fits. If it asks how to **automatically fix** a known condition, the answer is still EventBridge, Systems Manager Automation, Lambda or Config remediation.

Pricing, supported Regions and integrations change often. Check the current product pages before you plan a rollout.

## Try it

1. Open the AWS DevOps Agent console (if available in your Region) and read the steps to create an agent space; note which accounts and tools it asks for.
2. In Kiro, or any editor, ask for a Systems Manager Automation runbook that restarts a service on an instance, then review the steps and permissions line by line.
3. Don't run anything you haven't reviewed; delete anything you created.

## Exam tips

- DevOps Agent: AI investigation and mitigation suggestions from alarms and tickets; people approve changes.
- Kiro: AI development environment and CLI for specs, scripts, runbooks and IaC.
- Automatic fixes still use EventBridge, Systems Manager, Lambda and Config.
- AI output is reviewed, least-privilege and tested before production.

## Key terms

- **Agent space**: the scope of accounts, tools and users an AWS DevOps Agent works within.
- **Spec**: Kiro's written requirements, design and task list for a change.
- **Human in the loop**: a person approves an action before it runs.
