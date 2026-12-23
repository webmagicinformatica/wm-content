# Managing compliance with Azure Policy, initiatives and Microsoft Defender for Cloud

An auditor asks: "Show me that no storage account accepts unencrypted traffic, that every resource stays in the EU, and that you meet PCI DSS." You could check by hand, subscription by subscription. Or you could design compliance into the platform, so the answer is a dashboard and the rules are enforced before anyone can break them.

## Azure Policy

**Azure Policy** evaluates resources against rules and acts on the result. A **policy definition** describes a condition (for example "storage accounts where secure transfer is disabled") and an **effect**:

| Effect | What it does |
|---|---|
| `deny` | Refuses a create or update that breaks the rule |
| `audit` | Allows it, and marks the resource non-compliant |
| `append` | Adds fields to the request, for example an IP rule |
| `modify` | Adds, changes or removes tags or properties, with a managed identity |
| `deployIfNotExists` | Deploys a related resource if it is missing, such as a diagnostic setting |
| `auditIfNotExists` | Marks non-compliant if a related resource is missing |
| `denyAction` | Blocks an action, such as delete, on matching resources |
| `disabled` | Turns the definition off for this assignment |

Policies are **assigned** at a scope: a management group, a subscription or a resource group. Everything below inherits the assignment. **Exclusions** leave out child scopes, and **exemptions** record an approved exception for a resource or scope, with an expiry and a reason.

## Initiatives

An **initiative** (policy set definition) groups many policy definitions for one goal, such as "Enable Azure Monitor for VMs" or a regulatory standard. Assigning one initiative at a management group is simpler than assigning fifty policies.

## Remediation

`deny` stops new problems. Existing non-compliant resources stay non-compliant until you fix them. For `modify` and `deployIfNotExists` policies, a **remediation task** applies the fix to existing resources using the assignment's managed identity.

## The compliance view

**Policy > Compliance** shows each assignment's state, the non-compliant resources and the reason. Evaluation runs when resources are created or changed, and on a regular schedule; you can also trigger a scan.

## Regulatory compliance in Microsoft Defender for Cloud

**Microsoft Defender for Cloud** includes a **regulatory compliance** dashboard. The **Microsoft cloud security benchmark** is assigned by default. You can add standards such as **ISO 27001**, **PCI DSS**, **NIST SP 800-53** and others; each standard's controls are mapped to policies and recommendations, so you see a pass or fail per control and can download reports for auditors. Regulatory standards in Defender for Cloud generally need its paid plans.

## Other tools that help

- **Resource locks** (`CanNotDelete`, `ReadOnly`) protect critical resources from accidental change. They don't produce a compliance report.
- **Azure Policy machine configuration** (formerly guest configuration) audits and configures settings inside virtual machines, such as password rules.
- **Microsoft Purview** governs data: catalogues and classifies data across the estate and supports compliance management.

## Worked example

A payments company must keep resources in the EU, enforce HTTPS-only storage and report against PCI DSS. At the **Landing zones** management group it assigns:

- **Allowed locations** (`deny`) with EU regions only;
- **Secure transfer to storage accounts should be enabled** (`deny` for new accounts) and a remediation plan for old ones;
- **Configure diagnostic settings** (`deployIfNotExists`) to send logs to the central workspace, with a remediation task;
- the **PCI DSS** standard in Defender for Cloud's regulatory compliance.

The auditor gets the Defender for Cloud PCI DSS report and the Policy compliance view.

## Try it

1. In the Azure portal, open **Policy > Definitions** and filter by **Type: Built-in** and **Category: Storage**.
2. Open **Secure transfer to storage accounts should be enabled** and look at its effect parameter.
3. Open **Policy > Compliance** for your subscription and look at the default assignments.
4. Open **Defender for Cloud > Regulatory compliance** and see the Microsoft cloud security benchmark.
Nothing to clean up: you only viewed definitions.

## Exam tips

- "Prevent" means `deny`; "report" or "identify" means `audit`; "automatically configure" means `modify` or `deployIfNotExists`; "fix existing resources" means a remediation task.
- Assign at a management group to cover all current and future subscriptions below it.
- "Show compliance with ISO 27001 or PCI DSS" points to regulatory compliance in Defender for Cloud.
- Locks prevent deletion or change; they are not a policy and don't report compliance.

## Key terms

- **Policy definition:** a rule with a condition and an effect.
- **Initiative:** a set of policy definitions assigned together.
- **Assignment:** a definition or initiative applied at a scope.
- **Exemption:** an approved, recorded exception to an assignment.
- **Remediation task:** a job that applies a policy's fix to existing resources.
