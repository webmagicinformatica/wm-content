# Lab: Grant and check access with Azure role-based access control

## Goal

Create a test user in Microsoft Entra ID, give it read-only access to one resource group with an Azure role assignment, check that access, and then look at your security posture in Microsoft Defender for Cloud.

## Where and cost

- **Where:** your own Azure subscription, in the Azure portal in your browser.
- **Time:** about 20 minutes.
- **Cost:** nothing. Users, role assignments and the free foundational cloud security posture management (CSPM) in Defender for Cloud cost nothing. Don't turn on paid Defender plans for this lab.

## Before you start

You need `rg-az900-labs`. In a personal free account you are an administrator of your own directory and can create users. On a work or school account you may lack permission to create users: then skip the first part and use **Check access** on your own account only.

## Create a test user

1. In the search bar, type `Microsoft Entra ID` and open it.
2. In the left menu, select **Manage > Users**, then **+ New user > Create new user**.
3. On the **Basics** tab, enter:
   - **User principal name:** `az900-reader`, with your directory's domain after the `@` (selected for you)
   - **Display name:** `AZ-900 Reader`
   - **Password:** keep **Auto-generate password** ticked
   - **Account enabled:** ticked
4. Select **Review + create**, then **Create**. The user appears in the **All users** list. You don't need to sign in as this user.

## Assign the Reader role on the resource group

5. Open **Resource groups > rg-az900-labs > Access control (IAM)**.
6. Select **+ Add > Add role assignment**.
7. On the **Role** tab, select **Job function roles**, search for `Reader`, select **Reader** ("View all resources, but does not allow you to make any changes") and select **Next**.
8. On the **Members** tab, keep **Assign access to: User, group, or service principal**, select **+ Select members**, search for `az900-reader`, select the user and then **Select**.
9. Select **Review + assign**. Review the three parts of the assignment: the **Role** (Reader), the **Members** (the test user) and the **Scope** (this resource group). Select **Review + assign** again.

CLI fallback (Azure Cloud Shell, Bash), with your directory's domain in place of `<your-domain>`:

```bash
az role assignment create --assignee "az900-reader@<your-domain>" --role Reader \
  --scope "$(az group show --name rg-az900-labs --query id --output tsv)"
```

## Check the user's access

10. Still on **Access control (IAM)**, select the **Check access** tab and then **Check access**.
11. Search for `az900-reader` and select the user. The pane lists **Current role assignments**: **Reader** with the scope **This resource**, which is the resource group. Everything inside the group inherits it, but the user has no access to the rest of the subscription.
12. Close the pane and select the **Role assignments** tab. Open the **Role** filter and choose **Reader**. The test user is listed under **Reader** with the scope **This resource**.

CLI fallback:

```bash
az role assignment list --resource-group rg-az900-labs --role Reader --output table
```

## Look at Defender for Cloud

13. In the search bar, type `Microsoft Defender for Cloud` and open it. Select **Overview**.
14. Find **Secure score**: a percentage that shows your security posture. Fixing recommendations raises it. In a new subscription the first assessment can take some hours: if the score is not shown yet, come back later.
15. Select **Recommendations** (in the left menu or from the Overview tile). Note the top recommendation, its affected resource and its risk or severity.
16. Leave the **Environment settings** and Defender plans as they are. The free foundational CSPM needs no setup; paid plans such as Defender for Servers are enabled per workload and are not needed here.

## Check your work

- **Check access** on `rg-az900-labs` shows the test user with **Reader** at the resource group scope.
- You can name your secure score (or say that it is still being calculated) and one recommendation.

## Clean up

1. Open `rg-az900-labs > Access control (IAM) > Role assignments`, tick the test user's **Reader** row and select **Remove**, then **Yes**.
2. Open **Microsoft Entra ID > Users**, tick `AZ-900 Reader`, select **Delete** and confirm. A deleted user stays under **Deleted users** for 30 days before it is removed for good.
3. Don't enable any paid Defender plans. Keep `rg-az900-labs` for the next labs.
