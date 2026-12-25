# Lab: Organise subscriptions with management groups, scope a budget and analyse costs by tag

**Goal:** practise the governance and cost tasks around subscriptions: build a small management group hierarchy, move your subscription into it and see how role assignments inherit, then create a budget at resource group scope with an action group and analyse costs by tag.

**Where and cost:** your own Azure subscription, in the Azure portal and Azure Cloud Shell (Bash). About 30 minutes. Management groups, budgets and cost analysis cost nothing; an action group's few emails cost a fraction of a cent at most.

**Before you start:**

- You need `rg-az104-labs` and **Owner** on the subscription. The first time anyone uses management groups in a tenant, your account also needs permission to create them; on your own tenant, a Global Administrator can always do this after **elevating access** if needed (see Troubleshooting).
- Watch the lessons on subscriptions, management groups and costs in this section.

## 1. Create a management group hierarchy

```bash
az account management-group create --name mg-az104 --display-name "AZ-104 Labs"
az account management-group create --name mg-az104-dev --display-name "AZ-104 Dev" --parent mg-az104
az account management-group list --query "[].{name:name, display:displayName}" -o table
```

Expected: the tenant root group (named after your tenant ID), `mg-az104` and `mg-az104-dev`. Every tenant has one root management group; groups can nest up to six levels below it.

## 2. Move your subscription and see inheritance

```bash
SUB=$(az account show --query id -o tsv)
az account management-group subscription add --name mg-az104-dev --subscription $SUB
az account management-group show --name mg-az104 --expand --recurse \
  --query "{name:displayName, children:children[].{name:displayName, children:children[].displayName}}" -o json
```

Expected: `AZ-104 Labs` contains `AZ-104 Dev`, which contains your subscription.

Now assign a role at the top group and see it inherited:

```bash
MG_ID=$(az account management-group show --name mg-az104 --query id -o tsv)
ME=$(az ad signed-in-user show --query id -o tsv)
az role assignment create --assignee-object-id $ME --assignee-principal-type User --role "Reader" --scope $MG_ID
```

In the portal, open **Resource groups** > `rg-az104-labs` > **Access control (IAM)** > **Role assignments**. Your **Reader** assignment is listed with **Scope** showing the management group and **(Inherited)**. Policies assigned at a management group inherit the same way.

## 3. Tag resources for cost reporting

```bash
az group update -n rg-az104-labs --tags costCenter=cc-104 env=lab
az tag list --resource-id $(az group show -n rg-az104-labs --query id -o tsv)
```

Tags on a resource group don't flow down to the resources in it automatically: an Azure Policy such as **Inherit a tag from the resource group** can copy them, and on EA and Microsoft Customer Agreement billing accounts Cost Management's **tag inheritance** setting applies them to cost records. On a pay-as-you-go subscription, cost analysis groups only by tags on the resources themselves, so in a real environment you'd tag resources (or use the policy).

## 4. Create a budget at resource group scope with an action group

1. Open **Monitor > Alerts > Action groups** > **+ Create**. Resource group `rg-az104-labs`, name `ag-az104-cost`, display name `az104cost`. On **Notifications**, add **Email/SMS message/Push/Voice** with your email address, name it `email-me`. Select **Review + create** > **Create**.
2. Open **Resource groups** > `rg-az104-labs` > **Cost Management > Budgets** > **+ Add**. Name `rg-az104-budget`, reset period **Monthly**, amount `5`.
3. Add alert conditions: **Actual** at `80`% and **Forecasted** at `100`%. Under **Action group**, choose `ag-az104-cost`. Select **Create**.

A budget scoped to a resource group only counts that group's costs. Forecasted alerts warn before you've actually spent the amount. Budgets never stop resources; an action group could run an automation runbook or a function to do that.

## 5. Analyse costs

1. Open **Cost Management > Cost analysis** for the subscription.
2. Change the view to **Cost by resource** (or use **Group by**) and group by **Resource group name**, then try **Tag**. With little spending, numbers are small or zero, and a tag appears only on costs of resources that carry it, but the grouping shows how chargeback reports are built.
3. Open **Advisor > Cost** and read any recommendations, such as resizing or shutting down underused VMs or buying reservations.

## Check your work

- `mg-az104` contains `mg-az104-dev`, which contains your subscription.
- `rg-az104-labs` shows the Reader assignment as inherited from `mg-az104`.
- `rg-az104-budget` exists on the resource group with the `ag-az104-cost` action group.

## Clean up

```bash
SUB=$(az account show --query id -o tsv)
ME=$(az ad signed-in-user show --query id -o tsv)
MG_ID=$(az account management-group show --name mg-az104 --query id -o tsv)
az role assignment delete --assignee $ME --role "Reader" --scope $MG_ID
az account management-group subscription remove --name mg-az104-dev --subscription $SUB
az account management-group delete --name mg-az104-dev
az account management-group delete --name mg-az104
```

Removing the subscription from a management group puts it back under the tenant root group. A management group must be empty before you delete it, so the child goes first. Keep the budget, the action group and the tags if you like (none costs anything), or delete them in the portal.

## Troubleshooting

- **`AuthorizationFailed` creating the first management group:** in the Entra admin center, open **Entra ID > Properties** and set **Access management for Azure resources** to **Yes** (this elevates a Global Administrator to User Access Administrator at the root), wait a few minutes, sign out and in, and try again. Set it back to **No** when you finish.
- **The subscription move fails:** you need Owner on the subscription and on the target management group (Management Group Contributor or higher).
- **Cost analysis shows nothing for the tag:** only resources tagged directly (or with tag inheritance on EA/MCA billing) carry the tag in cost data, and cost data takes up to a day to appear.
