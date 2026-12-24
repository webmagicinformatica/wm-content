# Custom Azure Policy definitions for security: policy rules, aliases, effects and initiatives

Your security standard says storage accounts must not accept traffic from the public internet. Last week someone created one with public network access enabled anyway, and it took a month to notice. A built-in policy may cover this, but often your rule is more specific, or you want one definition you control and version. That's a **custom policy definition**.

## Anatomy of a definition

```json
{
  "mode": "Indexed",
  "parameters": {
    "effect": {
      "type": "String",
      "allowedValues": ["Audit", "Deny", "Disabled"],
      "defaultValue": "Deny"
    }
  },
  "policyRule": {
    "if": {
      "allOf": [
        { "field": "type", "equals": "Microsoft.Storage/storageAccounts" },
        { "field": "Microsoft.Storage/storageAccounts/publicNetworkAccess", "notEquals": "Disabled" }
      ]
    },
    "then": { "effect": "[parameters('effect')]" }
  }
}
```

- **mode**: `All` evaluates every resource type, including resource groups and subscriptions. `Indexed` evaluates only types that support tags and location; use it for rules about tags or location so other types don't show as non-compliant. Resource provider modes such as `Microsoft.Kubernetes.Data` exist for special cases.
- **parameters**: values set at assignment time, so one definition serves many assignments. Making the **effect** a parameter lets you assign it as Audit first and Deny later.
- **policyRule.if**: conditions built from `field` checks and logical operators `allOf` (and), `anyOf` (or) and `not`. Conditions include `equals`, `notEquals`, `in`, `like`, `contains`, `exists` and more.
- **policyRule.then**: the **effect**.

## Aliases

The `field` in a condition is an **alias**: a path to a resource property, such as `Microsoft.Storage/storageAccounts/publicNetworkAccess` or `Microsoft.Storage/storageAccounts/minimumTlsVersion`. Find aliases with:

```bash
az provider show --namespace Microsoft.Storage --expand "resourceTypes/aliases" \
  --query "resourceTypes[?resourceType=='storageAccounts'].aliases[].name" -o tsv
```

In PowerShell, use `Get-AzPolicyAlias -NamespaceMatch 'Microsoft.Storage'`. The **Azure Policy extension for Visual Studio Code** shows the aliases of a real resource as you hover over its properties, which is the quickest way to find the right one. A wrong alias doesn't cause an error; the policy simply never matches, so always test.

## Effects for security

| Effect | What it does |
| --- | --- |
| **Deny** | Blocks a create or update request that matches |
| **Audit** | Allows it, marks the resource non-compliant |
| **AuditIfNotExists** | Non-compliant if a related resource (for example a diagnostic setting) is missing |
| **DeployIfNotExists** | Deploys the missing related resource |
| **Modify** | Adds, changes or removes properties or tags on the request |
| **DenyAction** | Blocks specific actions, currently **delete**, on matching resources |
| **Disabled** | Turns the rule off, handy as a parameter value |

Other effects include Append, Manual, AuditAction, addToNetworkGroup and Mutate.

**Order of evaluation** on a request: Disabled first, then Append and Modify (because they change the request), then Deny, then Audit, Manual and AuditIfNotExists, with DenyAction last. After the resource provider succeeds, AuditIfNotExists and DeployIfNotExists run their existence checks.

**Deny vs DenyAction**: Deny stops resources being created or changed into a bad state. DenyAction protects resources that are already right from being **deleted**, for example blocking deletion of a production SQL database, and can also block a resource group delete that would remove it.

## Remediation

Deny and Audit only affect new requests or report on existing resources. To fix existing resources, use **DeployIfNotExists** or **Modify** with a **remediation task**. The assignment needs a **managed identity** (system- or user-assigned), and that identity needs the roles listed in the definition's `roleDefinitionIds`, assigned at the assignment scope. The portal assigns them when you create the assignment; with the CLI or IaC you assign them yourself.

## Initiatives and assignments

An **initiative** (policy set definition) groups definitions, for example "Contoso storage baseline", so you assign and report on them together. Initiative parameters can feed each definition's parameters.

- **Assign at management group scope** so every subscription underneath inherits it.
- **Exclusions** (`notScopes`) skip whole scopes at assignment time.
- **Exemptions** record why a specific scope or resource is excused, with a category, **Waiver** (risk accepted) or **Mitigated** (handled another way), and an optional expiry date.
- **Enforcement mode `DoNotEnforce`** evaluates and reports compliance without blocking anything. Use it to test a Deny policy against real traffic first.

## Policy as code

Treat definitions like application code: keep the JSON in Git, review changes in pull requests, and deploy with Bicep, the Azure CLI or GitHub Actions. **Enterprise Policy as Code (EPAC)**, an open-source project from Microsoft, manages definitions, assignments and exemptions across management groups from a repository.

## Built-in security initiatives

You don't start from zero. Defender for Cloud assigns the **Microsoft cloud security benchmark** initiative to each subscription, and its recommendations come from those policy assessments. Write custom definitions for what the benchmark doesn't cover, or where you need **Deny** instead of Audit.

## Worked example

Contoso saves the rule above as `rules.json` and its parameters as `params.json`, then creates and assigns it:

```bash
az policy definition create --name deny-storage-public-network \
  --display-name "Storage accounts must disable public network access" \
  --mode Indexed --rules rules.json --params params.json \
  --management-group mg-contoso

az policy assignment create --name deny-storage-public \
  --policy "/providers/Microsoft.Management/managementGroups/mg-contoso/providers/Microsoft.Authorization/policyDefinitions/deny-storage-public-network" \
  --scope "/providers/Microsoft.Management/managementGroups/mg-contoso" \
  --enforcement-mode DoNotEnforce
```

For two weeks it reports which accounts would be denied. The teams fix them, the one legacy account gets a **Waiver** exemption with an expiry date, and the assignment switches to `--enforcement-mode Default`. Now a request to create a storage account with public network access fails with a `RequestDisallowedByPolicy` error that names the policy.

## Try it

1. In Cloud Shell, save the definition's `policyRule` as `rules.json` and its `parameters` as `params.json`.
2. Create it at subscription scope: `az policy definition create --name deny-storage-public-network --mode Indexed --rules rules.json --params params.json`.
3. Assign it to a test resource group with `az policy assignment create --name deny-storage-public --policy deny-storage-public-network --resource-group <rg>`.
4. Wait a few minutes, then try `az storage account create -n <unique-name> -g <rg> -l eastus --public-network-access Enabled` and read the error.
5. Clean up: `az policy assignment delete --name deny-storage-public --resource-group <rg>`, then `az policy definition delete --name deny-storage-public-network`.

## Exam tips

- Use **Indexed** for tag and location rules; **All** otherwise.
- **DeployIfNotExists** and **Modify** need a **managed identity** with the right roles for remediation tasks.
- **DenyAction** blocks deletes; **Deny** blocks bad creates and updates.
- Test a Deny policy with **DoNotEnforce** before enforcing it.
- Exemption categories are **Waiver** and **Mitigated**.

## Key terms

- **Alias**: a path to a resource property used in a policy rule.
- **Initiative**: a set of policy definitions assigned together.
- **Remediation task**: a job that applies DeployIfNotExists or Modify to existing resources.
- **Enforcement mode**: whether an assignment enforces its effects or only reports.
