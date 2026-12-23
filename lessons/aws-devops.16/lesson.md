# Fleet inventory, desired state and compliance with Systems Manager

With five servers, you can log in and check each one. With five thousand across many accounts and Regions, you need three things done for you: know what's on every server, keep every server configured the way you want, and report which ones aren't. AWS Systems Manager does all three, and this lesson shows how the pieces fit.

## Making an instance a managed node

Systems Manager can only manage a server that runs the **SSM Agent** and can reach the Systems Manager service with valid credentials.

- **Instance profile**: an IAM role with the managed policy **AmazonSSMManagedInstanceCore** attached to the EC2 instance.
- **Default Host Management Configuration (DHMC)**: an account-level setting that gives every EC2 instance in a Region the permissions, without changing instance profiles (it needs IMDSv2).
- **Hybrid activations**: on-premises servers and VMs register with an activation code and ID, and appear with an `mi-` prefix.
- Private subnets need a NAT gateway or **VPC endpoints** for `ssm` and `ssmmessages` (older agent versions also need `ec2messages`).

## Inventory

**Inventory** collects metadata from managed nodes on a schedule (through a State Manager association):

- applications and versions, files, network configuration, Windows updates, services and registry keys
- **custom inventory**: your own JSON data, such as a rack location or an application version

**Resource Data Sync** sends inventory from many accounts and Regions to one **S3 bucket**. From there you can query it with **Amazon Athena** or build dashboards in Amazon Quick Sight. A typical question: "which servers in the whole organization still run this old OpenSSL version?"

## State Manager: desired state

A **State Manager association** binds a document to targets on a schedule.

- **Documents**: `AWS-RunShellScript` or `AWS-RunPowerShellScript` for scripts, `AWS-ApplyAnsiblePlaybooks` for Ansible, `AWS-ConfigureAWSPackage` to install a Distributor package, or your own document.
- **Targets**: tags, resource groups or all managed nodes, so new servers are picked up automatically.
- **Schedule**: a rate or cron expression; the association runs again and corrects drift.
- **Compliance severity**: how serious it is when the association fails on a node.

## Distributor

**Distributor** packages software (for example a monitoring agent) as versioned packages for Windows and Linux. A State Manager association with `AWS-ConfigureAWSPackage` keeps the package installed on every node, including new ones.

## Rate controls

Changing thousands of servers at once is risky. Run Command and State Manager offer **rate controls**:

- **Concurrency**: how many targets (or what percentage) run at the same time.
- **Error threshold**: stop sending to new targets after this many (or this percentage of) failures.

So a bad script fails on a few servers and stops, instead of breaking the whole fleet.

## Compliance

Systems Manager **Compliance** reports, per node:

- **patch compliance** from Patch Manager
- **association compliance** from State Manager
- **custom compliance** items you write with the `PutComplianceItems` API

You can view it in the Systems Manager console and in **Explorer** (an operations dashboard across accounts and Regions), sync it to S3 with Resource Data Sync, and record it in **AWS Config**, which tracks managed instance inventory and patch and association compliance as resources with history.

## Setting it up across an organization

- **Quick Setup** configures host management (agent updates, inventory, patching settings) across the accounts and Regions of an organization in a few clicks.
- The **unified Systems Manager console** shows managed nodes across an organization from a delegated administrator account, and can diagnose nodes that aren't reporting.

## Try it

1. Turn on DHMC in a test Region (or attach `AmazonSSMManagedInstanceCore`) and launch two small instances with a tag.
2. Create an inventory association, then an association that runs a shell script on the tag every 30 minutes, with concurrency 50% and error threshold 1.
3. Look at Compliance for both nodes, then break the script's state on one node and watch the next run fix it.
4. Clean up: delete the associations and terminate the instances.

## Exam tips

- "Instances don't appear in Systems Manager": check the agent, the IAM role or DHMC, and network access (VPC endpoints).
- "Query installed software across all accounts": **Inventory** with **Resource Data Sync** to S3 and **Athena**.
- "Keep a configuration applied, including on new instances": a **State Manager association** that targets a **tag**.
- "Stop a rollout if too many servers fail": **rate controls** (concurrency and error threshold).

## Key terms

- **Managed node**: a server Systems Manager can manage.
- **Resource Data Sync**: copies inventory and compliance data to one S3 bucket.
- **Association**: a document applied to targets on a schedule by State Manager.
- **Error threshold**: the failure count that stops a command or association.
