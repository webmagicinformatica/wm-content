# Patching at scale: Systems Manager Patch Manager and continuous validation

Inspector reports a critical vulnerability on 400 instances across three accounts. Logging in to each one is not an option, and patching all of them at once could take the whole application down. You need patching that follows rules, runs in safe waves, and proves afterwards that it worked. That is the job of AWS Systems Manager Patch Manager.

## Patch baselines: which patches are approved

A **patch baseline** decides which patches count as approved for an operating system.

- AWS provides a **predefined baseline** for each supported operating system. You can use it, or create a **custom baseline**.
- **Approval rules** select patches by properties such as classification (for example `Security`) and severity (for example `Critical`, `Important`).
- **Auto-approval delay**: approve a patch a set number of days after its release, for example 7. This gives you time to test before production picks it up. You can also approve patches released up to a cut-off date.
- **Approved and rejected patch lists** let you name exceptions, such as a patch known to break your application.
- A **compliance level** marks how serious it is when an approved patch is missing.

## Which instances get which baseline

- **Patch policies** created with **Quick Setup** are the recommended way. One policy sets the baseline, the scan and install schedules and the targets, across accounts and Regions in an AWS Organizations organization.
- The older way is **patch groups**: a tag (`Patch Group` or `PatchGroup`) on instances, registered to a baseline.

Instances must be **managed nodes**: the SSM Agent is running, the instance profile allows Systems Manager (for example the `AmazonSSMManagedInstanceCore` policy), and it can reach the Systems Manager endpoints.

## Maintenance windows and rate controls

A **maintenance window** is a schedule with a duration and a cut-off time, when changes are allowed. Its task runs the `AWS-RunPatchBaseline` document on the targets.

**Rate controls** keep a bad patch from breaking everything:

- **Concurrency**: how many targets, or what percentage, run at once.
- **Error threshold**: stop the task when this many targets fail.

So patching moves through the fleet in waves, and a broken patch stops after a few instances rather than all of them.

## Scan and Install

`AWS-RunPatchBaseline` has two operations:

- **Scan** checks which approved patches are missing and reports compliance. It changes nothing. Run it often, for example daily.
- **Install** installs missing approved patches and, depending on the reboot option, reboots the instance. Run it in a maintenance window.

The results become **patch compliance data**: each instance is compliant or non-compliant, with the missing patches listed. You can see it in **Systems Manager > Compliance** and in Patch Manager's dashboard. AWS Config has a managed rule for patch compliance, and an AWS Security Hub CSPM control checks it too, so non-compliant instances appear with your other findings.

## Immutable patching

For stateless workloads, a better approach is to not patch running instances at all:

1. Build a new, patched AMI with EC2 Image Builder.
2. Replace the instances, for example with an Auto Scaling group instance refresh.

Every instance then matches a tested image, and nothing drifts. Use in-place patching for long-lived servers that can't be replaced easily.

## Closing the loop

Patching is only finished when you have proof:

1. **Amazon Inspector finds** the vulnerability and names the fixed version.
2. **Patch Manager fixes** it: the patch is approved by the baseline and installed in a maintenance window.
3. **Inspector confirms**: it rescans the instance, and the finding moves to Closed. Patch compliance shows the instance as compliant.

## Worked example

A company creates a custom Amazon Linux 2023 baseline that approves security patches of critical and important severity seven days after release:

```bash
aws ssm create-patch-baseline \
  --name al2023-security-7d \
  --operating-system AMAZON_LINUX_2023 \
  --approval-rules '{"PatchRules":[{"PatchFilterGroup":{"PatchFilters":[{"Key":"CLASSIFICATION","Values":["Security"]},{"Key":"SEVERITY","Values":["Critical","Important"]}]},"ApproveAfterDays":7,"ComplianceLevel":"CRITICAL"}]}'
```

A patch policy uses this baseline, scans every day, and installs on Sunday night in a maintenance window, with a concurrency of 25 percent and an error threshold of one. To check the web tier before the window, the team runs a scan on demand:

```bash
aws ssm send-command --document-name "AWS-RunPatchBaseline" \
  --targets "Key=tag:PatchGroup,Values=web-prod" \
  --parameters "Operation=Scan" \
  --max-concurrency "25%" --max-errors "1"
```

On Monday, the compliance dashboard is green, and Inspector has closed the findings.

## Try it

A patch baseline is free to create.

1. In AWS CloudShell (us-east-1), run the `create-patch-baseline` command above. It returns a `BaselineId` starting with `pb-`.
2. Read it back: `aws ssm get-patch-baseline --baseline-id <baseline-id>`. Find the approval rule and the seven-day delay.
3. In the console, open **Systems Manager > Patch Manager** and look at the predefined baselines for comparison.
4. Clean up: `aws ssm delete-patch-baseline --baseline-id <baseline-id>`

## Exam tips

- Scan reports; Install changes. A scenario that wants compliance reporting without changes uses Scan.
- Rate controls (concurrency and error threshold) limit the impact of a bad patch.
- An auto-approval delay gives testing time before production installs a patch.
- For least operational overhead across an organization, choose Quick Setup patch policies.
- Instances that don't report patch data are usually not managed nodes: check the SSM Agent, the instance profile and the route to Systems Manager.

## Key terms

- **Patch baseline**: rules that decide which patches are approved.
- **Patch policy**: a Quick Setup configuration for patching across accounts and Regions.
- **Maintenance window**: a scheduled period when changes may run.
- **Rate control**: concurrency and error limits for a task.
- **Immutable patching**: replacing instances with a new patched image instead of patching in place.
