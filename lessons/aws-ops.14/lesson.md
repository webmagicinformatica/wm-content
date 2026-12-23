# Patch Manager, State Manager and maintenance windows

An auditor asks a simple question: "Which of your servers are missing critical security updates today?" Without a system, the honest answer is "we'd have to check each one". With **Patch Manager**, **State Manager** and **maintenance windows** in AWS Systems Manager, the answer is a compliance report, and the fix runs on a schedule you chose.

## Patch baselines

A **patch baseline** defines which patches are approved for installation:

- **AWS predefined baselines** exist for each supported operating system, such as `AWS-AmazonLinux2023DefaultPatchBaseline` and `AWS-DefaultPatchBaseline` for Windows. They typically approve critical and important security updates a few days after release.
- **Custom baselines** let you set **approval rules** by classification and severity, an **auto-approval delay** (for example, seven days after release, so others find the bad patches first) or a fixed cut-off date, plus explicitly approved and rejected patches.
- You can make a custom baseline the **default** for an operating system.

Nodes join a baseline through **patch groups** (the tag key `Patch Group` or `PatchGroup`) or, more simply today, through **patch policies**.

## Scanning and installing

The `AWS-RunPatchBaseline` document does the work, with an **Operation** of:

- **Scan**: report which approved patches are missing, change nothing
- **Install**: install missing approved patches, then reboot if needed (`RebootOption`: `RebootIfNeeded` or `NoReboot`)

**Patch policies**, created with **Quick Setup**, are the recommended way to patch at scale: one policy sets scan and install schedules, the baselines to use and the targets, across many accounts and Regions of an organization.

## Patch compliance

After each scan or install, nodes report their **patch compliance**: compliant, or non-compliant with counts of missing critical, security and other patches. You see it in **Patch Manager**'s dashboard and in **Compliance**, and you can sync it to Amazon S3 with a **resource data sync** and query it with Amazon Athena. **Inventory** collects software, applications and configuration from nodes for the same kind of reporting.

## Maintenance windows

A **maintenance window** is a schedule for disruptive work:

- **Schedule**: a cron or rate expression, a duration (for example 3 hours) and a cutoff (stop starting new tasks 1 hour before the end)
- **Targets**: nodes by ID, tag or resource group
- **Tasks**: Run Command (such as `AWS-RunPatchBaseline`), Automation runbooks, Lambda functions or Step Functions
- **Concurrency** and **error thresholds** per task

Maintenance windows suit teams that want patching inside an agreed change window.

## State Manager

**State Manager** keeps nodes in a defined state with **associations**: a document, targets and a schedule. Examples:

- keep the CloudWatch agent installed and configured on every instance with a tag
- run `AWS-GatherSoftwareInventory` daily
- make sure a security tool is installed, and reinstall it if someone removes it

Associations also run when a new node matches the targets, so new instances get the same setup.

## Troubleshooting missed patches

| Symptom | Check |
|---|---|
| Node not in the report | Not a managed node (agent, instance profile, network) |
| Patches never installed | The task runs Scan, not Install; or no window or policy covers the node |
| Patch installed later than expected | The baseline's auto-approval delay |
| Install failed | The node can't reach its OS repositories (for example, no NAT gateway) |
| Reboot didn't happen | `RebootOption` set to `NoReboot` |

## Try it

1. Open **Systems Manager > Patch Manager** and view the predefined baselines.
2. Choose **Patch now** with **Scan** for a test managed instance.
3. Open the compliance report and see the missing patch counts.
4. Clean up: terminate the test instance if you launched one.

## Exam tips

- Approval delays and approval rules belong to the patch baseline.
- Scan reports, Install changes; check which one a task uses.
- Patch policies in Quick Setup patch across accounts and Regions; maintenance windows control when.
- State Manager associations keep software installed and configuration consistent, including on new nodes.

## Key terms

- **Patch baseline**: the rules that decide which patches are approved.
- **AWS-RunPatchBaseline**: the document that scans for or installs approved patches.
- **Maintenance window**: a scheduled period with targets and tasks for disruptive work.
- **Association**: a State Manager link between a document, targets and a schedule.
