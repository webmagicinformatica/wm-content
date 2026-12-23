# Azure Policy: policy definitions, initiatives and compliance

A company's data must stay in Europe. One afternoon, a developer in a hurry creates a database in East US. Nobody meant any harm, but the company has just broken its own rule. With **Azure Policy**, that deployment would have been **blocked** before it started, and the developer would have seen exactly why.

## What Azure Policy is

**Azure Policy** lets you **create, assign and manage rules** that keep resources **compliant** with your corporate standards and regulations. It **evaluates** resources against those rules, both when they're **created or changed** and continuously for resources that **already exist**.

Azure RBAC controls **who** can act. Azure Policy controls **what** is allowed: which regions, sizes, settings and tags.

## Policy definitions

A **policy definition** is a single rule. Azure has hundreds of **built-in** definitions, and you can write **custom** ones in JSON. Common built-ins:

- **Allowed locations**: resources may only be created in listed regions.
- **Allowed virtual machine size SKUs**: limit VM sizes to control cost.
- **Require a tag on resources**.
- **Storage accounts should restrict network access**.

## Effects

Each definition has an **effect**: what happens when a resource doesn't comply.

| Effect | What it does |
|---|---|
| **Deny** | Blocks the create or update request |
| **Audit** | Allows the request but marks the resource **non-compliant** |
| **Modify** / **Append** | Changes the request, for example adding a tag |
| **DeployIfNotExists** | Deploys a missing setting, such as a diagnostic setting or an agent |

For resources that already exist, **remediation tasks** can apply **Modify** or **DeployIfNotExists** fixes to them.

## Initiatives

An **initiative** (also called a **policy set**) is a **group of policy definitions** assigned together toward one goal. For example, an initiative for a regulatory standard can contain dozens of definitions. Assigning one initiative is easier than assigning each definition separately. The **Microsoft cloud security benchmark** is an initiative that Microsoft Defender for Cloud assigns by default.

## Assignments and scope

A definition or initiative does nothing until you **assign** it to a **scope**: a **management group**, **subscription** or **resource group**. Assignments are **inherited**: a policy on a management group applies to every subscription and resource below it. You can set **exclusions** for scopes that shouldn't be checked, and **exemptions** for individual cases.

## Compliance

The **compliance dashboard** shows, for every assignment, how many resources are **compliant** and **non-compliant**, and which ones. You can drill into a resource to see which rule it fails and why.

## Azure Blueprints is retiring

**Azure Blueprints** packaged policies, role assignments and templates together. It's **being retired** (final retirement on **31 January 2027**). Microsoft recommends **template specs** and **deployment stacks** instead, with Azure Policy for the rules themselves.

## A worked example

1. The company assigns the built-in **Allowed locations** policy, with West Europe and North Europe, to its **root management group**.
2. The developer tries to create a database in East US. The request is **denied** with a message naming the policy.
3. An **Audit** policy flags storage accounts that allow public network access; the dashboard shows three non-compliant accounts.
4. A **Modify** policy adds a costcenter tag, and a remediation task fixes existing resources.

## Try it

1. In the Azure portal, search for **Policy** and open **Definitions**.
2. Search for **Allowed locations** and read its definition and effect.
3. Open **Compliance** to see what's already assigned to your subscription.

## Exam tips

- **Azure Policy** = rules about **what** resources and settings are allowed; **RBAC** = **who** can act.
- **Initiative** = a group of policy definitions.
- **Deny** blocks; **Audit** reports; assignments are **inherited** down the hierarchy.

## Key terms

- **Policy definition**: a rule with a condition and an effect.
- **Initiative**: a set of policy definitions.
- **Assignment**: applying a policy or initiative to a scope.
