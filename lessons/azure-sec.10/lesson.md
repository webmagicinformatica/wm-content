# Finding and fixing overprivileged access with Azure RBAC: Owner sprawl, access reviews and least-privilege recommendations

A security review of Contoso's production subscription finds fourteen Owners. Some left the company years ago, one is a guest from a former supplier, and one is a service principal created for a deployment script that no longer runs. Nobody removed them because nobody was sure what would break. This is **Owner sprawl**, and it is one of the most common findings in Azure security reviews.

## Signs of overprivilege

- **Many Owners or Contributors** at subscription or management group scope.
- **Assignments to individual users** instead of groups, which are hard to review and forget to leave when people move.
- **Former classic administrators**: the Co-Administrator and Service Administrator roles retired in August 2024, and from December 2025 Azure converted the remaining holders to the **Owner** role at subscription scope, so old classic admins may now appear as Owners.
- **Service principals with Owner or Contributor**, especially ones that haven't signed in for months.
- **External and guest accounts** with write or owner permissions.
- **Standing** access to privileged roles that people use once a month.

## Finding it

**In the portal.** Open **Access control (IAM) > Role assignments** at the subscription and group by role. **Check access** shows one user's effective roles at a scope, including inherited and group-based ones.

**With the CLI.**

```bash
az role assignment list --all --include-inherited --role Owner \
  --query "[].{who:principalName, type:principalType, scope:scope}" -o table
```

**With Azure Resource Graph**, across every subscription you can read:

```kusto
authorizationresources
| where type =~ 'microsoft.authorization/roleassignments'
| extend roleId = tostring(properties.roleDefinitionId),
         principalType = tostring(properties.principalType),
         scope = tostring(properties.scope)
| where roleId endswith '8e3af657-a8ff-443c-a75c-2fe8c4bcb635'   // Owner
| project subscriptionId, principalId = tostring(properties.principalId), principalType, scope
```

Built-in role IDs are the same in every tenant. Before changing a principal you don't recognise, list everything it holds with `az role assignment list --all --include-inherited --assignee <object-id>`.

## Defender for Cloud recommendations

Defender for Cloud's identity recommendations flag the same problems for you:

- **A maximum of 3 owners should be designated for subscriptions** and **There should be more than one owner assigned to subscriptions**: aim for two or three Owners, never one.
- **External accounts with owner permissions should be removed from subscriptions** (and the matching read and write recommendations).
- **Guest accounts with owner permissions on Azure resources should be removed**.
- **Blocked accounts with owner permissions on Azure resources should be removed** and **Deprecated accounts should be removed from subscriptions**.
- **Service Principals should not be assigned with administrative roles at the subscription and resource group level**.
- With Defender CSPM, permissions management findings such as **Permissions of inactive identities in your Azure subscription should be revoked** and **Azure overprovisioned identities should have only the necessary permissions**.

## Access reviews and PIM

**Microsoft Entra ID Governance access reviews** ask reviewers (resource owners, managers, or the users themselves) to confirm that each assignment is still needed. You can review **Azure resource roles** directly through Privileged Identity Management, or review the **groups** that hold roles. Set the review to remove access automatically when a reviewer denies it or doesn't respond.

**Privileged Identity Management (PIM)** replaces standing assignments with **eligible** ones: users activate Owner or Contributor for a few hours, with MFA, a justification and optionally approval. PIM and access reviews need Microsoft Entra ID P2 or Microsoft Entra ID Governance licences; check the current licensing documentation.

## The remediation pattern

Removing a role can break things, so work in this order:

1. **Find what the principal really does**: Activity Log entries, and Defender CSPM's unused-permissions findings.
2. **Create a narrower role**: a built-in role such as **Virtual Machine Contributor** or **Website Contributor**, or a custom role.
3. **Assign it to a group** at the smallest scope that works.
4. **Test** with the people or pipelines that use it.
5. **Remove the broad assignment**.

Don't try to fix this with deny assignments: you can't create them directly. Azure creates them only through **deployment stacks** deny settings and **managed applications**.

### Who can grant access

- **User Access Administrator** manages all role assignments at its scope, including granting Owner. Treat it as privileged as Owner.
- **Role Based Access Control Administrator** also manages role assignments, and it supports **conditions** that constrain which roles a delegate can assign and to which principal types. Prefer it for delegation.

## Keep it fixed: audit and alert

Every role change writes an Activity Log entry with the operation **Microsoft.Authorization/roleAssignments/write** (and `.../delete` for removals). Send the Activity Log to a Log Analytics workspace and create an alert on new Owner assignments:

```kusto
AzureActivity
| where OperationNameValue =~ 'MICROSOFT.AUTHORIZATION/ROLEASSIGNMENTS/WRITE'
| where ActivityStatusValue =~ 'Success'
| where Properties has '8e3af657-a8ff-443c-a75c-2fe8c4bcb635'
```

## Worked example

Contoso runs the Resource Graph query and finds fourteen Owners on `sub-prod`. It keeps two named platform engineers as **eligible** Owners in PIM, plus a break-glass account. It removes the guest and the blocked accounts at once. The deployment service principal gets a custom role on two resource groups instead of Owner. Application teams move into groups with **Contributor** on their own resource groups. A quarterly access review covers the remaining roles, and an alert fires on any new Owner assignment. The Defender for Cloud owner recommendations turn healthy.

## Try it

1. In a test subscription, run the `az role assignment list` command above and count the Owners.
2. Open **Defender for Cloud > Recommendations** and search for *owner*. Note which recommendations apply.
3. Create a test group, assign it **Reader** on a resource group, then use **Check access** on one member.
4. In the **Activity log**, filter on *Create role assignment* and find your change.
5. Clean up: remove the Reader assignment and delete the test group.

## Exam tips

- Defender for Cloud recommends **at most 3** and **more than 1** subscription Owner.
- Prefer **groups**, **PIM eligible** assignments and **access reviews** over standing individual assignments.
- Replace before you remove: assign the narrower role, test, then delete the broad one.
- You can't create deny assignments yourself; they come from **deployment stacks** and **managed applications**.
- Watch **Microsoft.Authorization/roleAssignments/write** in the Activity Log for new assignments.

## Key terms

- **Owner sprawl**: too many Owner assignments at broad scopes.
- **Eligible assignment**: a PIM role a user must activate before using it.
- **Access review**: a scheduled check that each assignment is still needed.
- **Role Based Access Control Administrator**: a role that manages assignments and supports conditions.
