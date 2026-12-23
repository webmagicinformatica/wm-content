# Lab: Enforce allowed locations with Azure Policy and protect a resource group with a lock

## Goal

Use Azure Policy to refuse deployments outside your region, and a resource lock to stop anyone, even an Owner, from deleting your practice resource group by accident. Then read the compliance state of your policy assignment.

## Where and cost

- **Where:** your own Azure subscription, in the Azure portal in your browser.
- **Time:** about 20 minutes.
- **Cost:** nothing. Azure Policy and resource locks are free, and the test storage account is refused before it is created.

## Before you start

You need `rg-az900-labs` and your region (`<your-region>`). The clean-up at the end matters: until you remove the policy and the lock, later labs could be blocked.

## Assign the Allowed locations policy

1. In the search bar, type `Policy` and open **Policy**.
2. In the left menu, select **Authoring > Definitions**. In the search box, type `Allowed locations`.
3. Select the built-in definition named exactly **Allowed locations** (category **General**). Don't pick **Allowed locations for resource groups**, which is a different policy.
4. Read the definition: its effect is **deny**, so non-compliant requests are blocked. Select **Assign policy**.
5. On the **Basics** tab:
   - **Scope:** select the **...** button, choose your subscription and, under **Resource Group**, `rg-az900-labs`, then **Select**
   - **Exclusions:** leave empty
   - **Assignment name:** keep **Allowed locations**
   - **Policy enforcement:** **Enabled**
6. Select **Next** to open **Parameters**. If the parameter is hidden, untick **Only show parameters that need input or review**. In **Allowed locations**, select only `<your-region>`.
7. Select **Review + create**, then **Create**. A notification confirms the assignment.

## Test the policy

8. Wait a few minutes for the assignment to take effect.
9. Open **Storage accounts > + Create** and fill in:
   - **Resource group:** `rg-az900-labs`
   - **Storage account name:** a unique name, for example `staz900policy<digits>`
   - **Region:** any region other than yours
10. Select **Review + create**. Validation fails, and the error says the resource was disallowed by policy and names the **Allowed locations** assignment. Select the error to read the details. If validation passes, the assignment is not active yet: don't select **Create**; go back, wait a few more minutes and try again.
11. Close the form without creating anything.

## Lock the resource group

12. Open **Resource groups > rg-az900-labs** and select **Settings > Locks**.
13. Select **+ Add** and enter:
    - **Lock name:** `no-delete`
    - **Lock type:** **Delete** (this is the CanNotDelete lock: you can read and change resources but not delete them)
    - **Notes:** `Protects the AZ-900 practice group`
14. Select **OK**. The lock is listed.
15. Refresh **Locks** and check that `no-delete` is listed. **If it isn't listed, stop here and don't try the delete.** Then go to the group's **Overview**, select **Delete resource group**, type `rg-az900-labs` to confirm and select **Delete**.
16. The request is refused. The notification says the group can't be deleted because the scope is locked. Locks apply to everyone, including Owners: to delete the group you would first have to remove the lock.

CLI fallback (Azure Cloud Shell, Bash) for the lock:

```bash
az lock create --name no-delete --lock-type CanNotDelete --resource-group rg-az900-labs --notes "Protects the AZ-900 practice group"
az lock list --resource-group rg-az900-labs --output table
```

## Read the compliance state

17. Open **Policy > Compliance**.
18. Find the **Allowed locations** assignment with the scope `rg-az900-labs`. Its **Compliance state** shows **Compliant** or **Non-compliant**, with counts of resources. Right after you assign a policy, the first evaluation may not have run yet, and the state can show **Not started** for a while.
19. Select the assignment to see the resources it evaluated and any that are non-compliant.

## Check your work

- The out-of-region storage account was refused by the **Allowed locations** policy at **Review + create**.
- Deleting `rg-az900-labs` was refused because of the `no-delete` lock.

## Clean up

Remove both, so later labs aren't blocked. Policy and locks cost nothing, but they would get in the way.

1. Open `rg-az900-labs > Settings > Locks`, select the **Delete** (bin) icon on the `no-delete` row and confirm. Or run `az lock delete --name no-delete --resource-group rg-az900-labs`.
2. Open **Policy > Authoring > Assignments**, select the **...** on the **Allowed locations** row for `rg-az900-labs`, choose **Delete assignment** and confirm with **Yes**.

Keep `rg-az900-labs` itself for the next labs.
