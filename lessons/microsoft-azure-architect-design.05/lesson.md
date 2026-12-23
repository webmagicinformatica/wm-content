# A tagging and naming strategy that scales

The finance director asks a simple question: how much did the payments platform cost last month? The answer is somewhere in 3,000 resources across twelve subscriptions, named by whoever created them. Without a tagging and naming strategy, that question takes a week. With one, it takes a filter in Cost Management.

## Tags

A **tag** is a name-value pair on a resource, resource group or subscription, such as `CostCenter = 4410` or `Environment = prod`. A resource can carry up to 50 tags. Tags are used for:

- **cost allocation:** grouping and filtering costs by team, project or cost centre;
- **ownership:** who to call when something breaks or looks unused;
- **environment and lifecycle:** prod, test, dev, and when a resource may be deleted;
- **data classification:** which resources hold confidential or regulated data;
- **automation:** scripts that start, stop or back up resources by tag.

A small, mandatory tag set beats a long optional one:

| Tag | Example | Why |
|---|---|---|
| `CostCenter` | `4410` | Charge-back and showback |
| `Owner` | `payments-team` | Who is responsible (a team, not a person who may leave) |
| `Environment` | `prod` | Policy and cost reports by environment |
| `Application` | `payments` | Group all parts of a workload |
| `DataClassification` | `confidential` | Security and compliance rules |

## Tags are not inherited by default

This is the most tested fact about tags. A tag on a resource group or subscription is **not** copied to the resources inside it. You enforce and inherit tags with **Azure Policy**:

- **Require a tag and its value on resources** (effect `deny`): new resources without the tag are refused.
- **Inherit a tag from the resource group if missing** or **from the subscription if missing** (effect `modify`): the tag is added automatically, and a **remediation task** fixes existing resources.
- **Add a tag to resources** (effect `modify`) for a fixed value.

For cost reports only, Cost Management can also apply **tag inheritance** to usage data, so subscription and resource group tags appear on the cost records of the resources below them, without changing the resources.

## Naming conventions

Names are harder to change than tags: many resources can't be renamed at all. The Cloud Adoption Framework recommends a pattern built from:

- a **resource type abbreviation** (`vm`, `st`, `kv`, `rg`, `vnet`),
- the **workload** or application,
- the **environment**,
- the **region**,
- an **instance** number.

For example `vm-payments-prod-weu-001` or `rg-payments-prod-weu`. Some names must be **globally unique** and have stricter rules: a storage account name is 3 to 24 lowercase letters and numbers, with no hyphens, for example `stpaymentsprodweu001`. Key Vault names and web app names are also global. Use Azure Policy to deny names that don't match a pattern where it matters.

## What not to put in tags

Tags appear in billing exports and to anyone with read access. Never store secrets, connection strings or personal data in them.

## Worked example

The payments platform adopts the five tags above. At the **Landing zones** management group, a policy requires `CostCenter` and `Environment` on resource groups (deny), and another inherits both from the resource group onto resources if missing (modify), with a remediation task for the existing estate. Next month the finance director opens **Cost analysis**, groups by the `CostCenter` tag, and filters `Application = payments`. The answer takes seconds.

## Try it

1. Create a resource group with a tag: `az group create -n rg-az305-tags -l westeurope --tags CostCenter=lab`.
2. Create a storage account in it with no tags (`az storage account create -n st<yourname>tags01 -g rg-az305-tags -l westeurope --sku Standard_LRS`, using a globally unique name), and check its tags with `az resource list -g rg-az305-tags --query "[].tags"`: the tag was not inherited.
3. In the portal, open **Policy > Definitions** and find **Inherit a tag from the resource group if missing**.
4. Clean up: `az group delete -n rg-az305-tags --yes`.

## Exam tips

- Tags are not inherited; use Azure Policy with `modify` to inherit them and a remediation task for existing resources.
- "Prevent resources without a cost centre" means a `deny` policy that requires the tag.
- Group costs by tag in Cost Management for charge-back.
- Global names (storage accounts, Key Vaults, web apps) must be unique and follow stricter rules.

## Key terms

- **Tag:** a name-value pair used to organise resources.
- **Tag inheritance:** copying tags from a parent scope, done by Azure Policy for resources or by Cost Management for cost data.
- **Naming convention:** an agreed pattern for resource names.
- **Remediation task:** an Azure Policy job that applies a `modify` or `deployIfNotExists` policy to existing resources.
