# Azure Policy in practice: effects, parameters, exemptions and remediation

An audit finds storage accounts in regions the company has never approved, VMs without the required tags, and resources missing diagnostic settings. Telling people to "follow the standards" hasn't worked. **Azure Policy** turns the standards into rules that Azure Resource Manager checks on every request, and can fix what is already wrong.

## Definitions, initiatives and assignments

- A **policy definition** is a rule: a condition (if) and an **effect** (then).
- An **initiative** (policy set) groups definitions for one goal, such as a security benchmark.
- An **assignment** applies a definition or initiative to a **scope**: a management group, a subscription or a resource group. It inherits down to everything below, except **excluded** scopes.
- **Parameters** make one definition reusable: the same "Allowed locations" definition takes a list of regions per assignment.

Built-in definitions you will use often: **Allowed locations**, **Allowed resource types**, **Allowed virtual machine size SKUs**, **Require a tag on resources**, **Require a tag on resource groups** and **Inherit a tag from the resource group if missing**.

Azure Policy decides **what** may exist and how it must be configured. Azure RBAC decides **who** may act. RBAC decides who may drive; Azure Policy decides which roads exist and the speed limit, whoever is driving. Even an Owner is stopped by a Deny policy.

## Effects

| Effect | What it does |
|---|---|
| **Deny** | Blocks a create or update request that doesn't comply |
| **Audit** | Allows the request, marks the resource non-compliant |
| **Append** | Adds fields to the request, such as an IP rule |
| **Modify** | Adds, changes or removes properties or tags on create or update |
| **AuditIfNotExists** | Marks non-compliant when a related resource is missing, such as an extension |
| **DeployIfNotExists** | Deploys the missing related resource, such as a diagnostic setting |
| **DenyAction** | Blocks specific actions, such as deleting a resource |
| **Disabled** | Turns the rule off, often through a parameter |

A sensible rollout is **Audit first**, read the compliance results, then switch to **Deny** once you know the impact.

## Remediation

**Modify** and **DeployIfNotExists** change resources, so the assignment needs a **managed identity** (system-assigned or user-assigned) with the roles the definition lists. The portal creates it on the **Remediation** tab.

New and updated resources are fixed when they are created or updated. **Existing** non-compliant resources are fixed only by a **remediation task**: on the assignment's compliance page choose **Create remediation task**, or run:

```bash
az policy remediation create --name fix-tags \
  --policy-assignment <assignment-id> --resource-group rg-app
```

## When compliance is evaluated

- When a resource is **created or updated** in an assigned scope.
- After a **new assignment** is made (it can take a little while to show results).
- In a full **compliance scan** about once every 24 hours.
- **On demand**: `az policy state trigger-scan --resource-group rg-app`.

## Exemptions and exclusions

- An **exclusion** is part of the assignment: a scope below it where the assignment doesn't apply.
- An **exemption** is a separate object on a scope or resource, with a category (**Waiver** or **Mitigated**), a reason and an optional **expiry date**. It shows in compliance reports as exempt, which makes exceptions visible and temporary.

## Worked example

At the Landing zones management group, you assign an initiative with **Allowed locations** (parameter: Central India, South India), **Require a tag on resource groups** (CostCenter) and **Inherit a tag from the resource group if missing** (CostCenter). The first two use Deny; the third uses Modify with a system-assigned managed identity that has **Tag Contributor**. A remediation task tags the 300 existing resources. One legacy subscription gets an **exemption** (Waiver) that expires in three months.

## Try it

1. Assign **Allowed locations** to a test resource group with one allowed region.
2. Try `az storage account create` in another region and read the `RequestDisallowedByPolicy` error.
3. Open **Policy > Compliance** and find the assignment.
4. Clean up: `az policy assignment delete --name <name> --resource-group <rg>`.

## Exam tips

- "Prevent" means **Deny**; "report only" means **Audit**; "add a missing tag" means **Modify**; "deploy a missing setting" means **DeployIfNotExists**.
- Existing resources are fixed only by a **remediation task**, and Modify and DeployIfNotExists need a **managed identity**.
- Group related definitions in an **initiative** to assign and report on them together.
- Policy applies to everyone, including Owners; RBAC can't override a Deny.
- Use an **exemption** with an expiry for a temporary exception.

## Key terms

- **Policy definition**: a rule with a condition and an effect.
- **Initiative**: a group of policy definitions.
- **Assignment**: a definition or initiative applied to a scope, with parameters and exclusions.
- **Remediation task**: a job that applies Modify or DeployIfNotExists to existing resources.
- **Exemption**: a recorded, optionally time-limited exception.
