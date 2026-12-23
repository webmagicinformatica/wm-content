# Lab: Users, groups and a role assignment at resource group scope

**Goal:** create a test user and a security group in Microsoft Entra ID, give the group the **Reader** role on one resource group, and prove with **Check access** and the CLI that the user gets Reader through the group.

**Where and cost:** your own Azure subscription and its Microsoft Entra tenant, in the Azure portal and Azure Cloud Shell (Bash). About 25 minutes. Users, groups and role assignments are free.

**Before you start:**

- You need `rg-az104-labs` from the first lab. If you deleted it, run `az group create --name rg-az104-labs --location eastus`.
- You need permission to create users and groups in the tenant (for example the **User Administrator** role, or you are the tenant's Global Administrator, as on a personal free account) and **Owner** or **User Access Administrator** on the subscription to assign roles.
- Use a lab tenant. Don't create test users in your company's directory.

## 1. Find your tenant's default domain

In Cloud Shell, run:

```bash
DOMAIN=$(az rest --method get --url https://graph.microsoft.com/v1.0/domains \
  --query "value[?isDefault].id" -o tsv)
echo $DOMAIN
```

You see a domain such as `yourname.onmicrosoft.com`. New users must use a verified domain of the tenant.

## 2. Create a test user

Choose a strong temporary password (at least 12 characters with upper and lower case, a number and a symbol) and put it in place of the placeholder:

```bash
az ad user create --display-name "Lab Reader" \
  --user-principal-name labreader@$DOMAIN \
  --password '<a strong temporary password>' \
  --force-change-password-next-sign-in true
```

The output is JSON with the user's `id` and `userPrincipalName`. The user must change the password at first sign-in.

## 3. Create a security group and add the user

```bash
az ad group create --display-name "Lab Readers" --mail-nickname labreaders
USER_ID=$(az ad user show --id labreader@$DOMAIN --query id -o tsv)
GROUP_ID=$(az ad group show --group "Lab Readers" --query id -o tsv)
az ad group member add --group "Lab Readers" --member-id $USER_ID
az ad group member list --group "Lab Readers" --query "[].displayName" -o tsv
```

The last command prints `Lab Reader`. In the portal you can see the same under **Microsoft Entra ID > Groups > Lab Readers > Members**.

## 4. Assign Reader to the group at resource group scope

```bash
RG_ID=$(az group show -n rg-az104-labs --query id -o tsv)
az role assignment create --assignee-object-id $GROUP_ID \
  --assignee-principal-type Group --role Reader --scope $RG_ID
```

The output shows `"roleDefinitionName": "Reader"` and a `scope` ending in `/resourceGroups/rg-az104-labs`. Assigning roles to **groups** rather than to individual users keeps access easy to review: add or remove people from the group, and the role follows.

## 5. Check access in the portal

1. Open **Resource groups > rg-az104-labs > Access control (IAM)**.
2. Choose the **Check access** tab, then **Check access**.
3. Search for `Lab Reader` and select the user.
4. Read the result: the user has the **Reader** role, and the assignment comes from the **Lab Readers** group at this resource group scope.
5. Open the **Role assignments** tab and find **Lab Readers** under **Reader**.

## 6. Compare with the CLI

```bash
az role assignment list --scope $RG_ID --output table
```

The table shows the `Lab Readers` group (as its object ID or name) with role `Reader` at the resource group scope. Assignments inherited from the subscription don't appear unless you add `--include-inherited`; try it and spot your own Owner assignment at subscription scope.

## 7. Look at the self-service password reset scope

1. Open **Microsoft Entra ID > Password reset > Properties**.
2. Note the value of **Self service password reset enabled**: **None**, **Selected** (with a group) or **All**.
3. Don't change it. Choose **Discard** if you touched anything.

This is the setting that decides who can reset their own password. In a company you usually start with **Selected** and a pilot group.

## Check your work

- **Check access** shows **Lab Reader** with **Reader** through the **Lab Readers** group at `rg-az104-labs`.
- `az role assignment list --scope $RG_ID --output table` shows the same assignment.

## Clean up

Remove the role assignment, then the group and the user:

```bash
az role assignment delete --assignee $GROUP_ID --role Reader --scope $RG_ID
az ad group delete --group "Lab Readers"
az ad user delete --id labreader@$DOMAIN
```

Each command prints nothing when it works. Keep `rg-az104-labs` for the next labs. A deleted user stays in **Microsoft Entra ID > Users > Deleted users** for 30 days and can be restored from there.
