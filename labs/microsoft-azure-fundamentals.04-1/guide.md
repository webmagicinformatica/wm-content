# Lab: Explore regions, availability zones and the resource hierarchy in the Azure portal

## Goal

See the Azure resource hierarchy in your own account: the tenant your subscription trusts, where the subscription sits under the tenant root group, which regions near you offer availability zones, and how a resource group is created and deleted.

## Where and cost

- **Where:** your own Azure subscription, in the Azure portal in your browser.
- **Time:** about 15 minutes.
- **Cost:** nothing. You start a virtual machine form but never create the VM, and the extra resource group is empty.

## Before you start

You need the subscription and the `rg-az900-labs` resource group from the lab that prepared your Azure account, and an account with the Owner role on the subscription.

## Find your subscription and its tenant

1. In the Azure portal, type `Subscriptions` in the search bar and select **Subscriptions**.
2. Select your subscription. On **Overview**, under **Essentials**, note:
   - **Subscription ID**: the unique ID of this billing and management boundary.
   - **Directory**: the Microsoft Entra tenant that the subscription trusts for sign-in.
   - **My role**: your role on this subscription (for example **Owner**).
3. To see the tenant itself, type `Microsoft Entra ID` in the search bar, open it and look at **Overview**: the **Tenant ID** and **Primary domain** describe the directory your subscription trusts.

## Find the tenant root group

4. In the search bar, type `Management groups` and select **Management groups**.
5. If the page shows **Start using management groups**, select it. Azure creates the **Tenant Root Group**. This can take a few minutes; refresh the page if nothing appears. On a work account you may not have permission: then just read what is shown.
6. Expand **Tenant Root Group**. Your subscription is listed under it. In a new account it sits directly under the root; in a company it may sit under groups such as `Production` or `Non-production`.
7. Note the order you are looking at: management groups contain subscriptions, subscriptions contain resource groups, and resource groups contain resources. Policies and role assignments set at a higher level are inherited by everything below.

## Check which regions offer availability zones

You will start the Create a virtual machine form only to read its lists. Don't select **Create**.

8. In the search bar, type `Virtual machines`, select **Virtual machines**, then **+ Create > Azure virtual machine** (on some portals: **+ Create > Virtual machine**).
9. On the **Basics** tab, set **Resource group** to `rg-az900-labs`.
10. Open the **Region** list and select a region near you.
11. Open the **Availability options** list. If the region supports availability zones, it offers **Availability zone**. Select it and open **Availability zone**: you see zones such as **Zone 1**, **Zone 2** and **Zone 3**.
12. Change **Region** to another region near you and open **Availability options** again. Some regions offer only **No infrastructure redundancy required** and **Availability set**, which means they have no availability zones. Write down one region near you that has zones.
13. Select **Cancel** (or close the page) and confirm that you want to discard your changes. Nothing was created.

CLI fallback: in Azure Cloud Shell (Bash), this lists the zones in which a small VM size is offered in a region (no rows means that size is not offered with zones there):

```bash
az vm list-skus --location <your-region> --size Standard_B2ats_v2 --zone --output table
```

## Create and delete a resource group

14. In the search bar, select **Resource groups** and open `rg-az900-labs`. Note its **Location** and that it holds no resources (or only those you kept from earlier labs).
15. Go back to **Resource groups** and select **+ Create**. Enter:
    - **Subscription:** your subscription
    - **Resource group:** `rg-az900-temp`
    - **Region:** `<your-region>`
16. Select **Review + create**, then **Create**. Open `rg-az900-temp` when it appears.
17. Select **Delete resource group**. In the pane, type `rg-az900-temp` in the confirmation box, then select **Delete** (and confirm again if asked).
18. Select the bell icon (**Notifications**) at the top right. You see **Deleting resource group rg-az900-temp**, followed by a message that it was deleted. Deleting a group deletes everything in it, which is why each exercise keeps its resources in one group.

## Check your work

You are done when you can:

- name the directory (tenant) your subscription trusts;
- show your subscription under **Tenant Root Group** on the Management groups page;
- name one region near you that offers availability zones;
- point to the notifications showing that you created and deleted `rg-az900-temp`.

## Clean up

Nothing to remove: `rg-az900-temp` is deleted and the VM was never created. Keep `rg-az900-labs` for the next labs.
