# Lab: Invite a B2B guest, restrict external collaboration and give access through a group

**Goal:** design access for a partner: tighten the tenant's external collaboration settings, invite a guest with Microsoft Entra B2B, give them access to one resource group through a group (not directly), and see what a guest can and can't see.

**Where and cost:** your own Azure subscription and its Microsoft Entra tenant: the Microsoft Entra admin center, the Azure portal and Azure Cloud Shell (Bash). About 25 minutes. A single guest costs nothing in practice; external users are billed per monthly active user at scale, so check the current Microsoft Entra External ID pricing before inviting many.

**Before you start:** you're a Global Administrator or External Identity Provider Administrator in the tenant (to change external collaboration settings) and Owner of the practice subscription. You need a second email address you can open (a personal mailbox works) to play the partner. Watch the lessons on authentication and identity management in this section.

## 1. Check the external collaboration settings

1. Open the Microsoft Entra admin center > **Entra ID > External Identities > External collaboration settings**.
2. Read and set:
   - **Guest user access:** **Guest users have limited access to properties and memberships of directory objects** (the default; the most restrictive option hides other users entirely).
   - **Guest invite settings:** **Only users assigned to specific admin roles can invite guest users** (stops every member from inviting).
   - **Collaboration restrictions:** leave **Allow invitations to be sent to any domain**, and note the option to allow or deny specific domains for a real partner.
3. Select **Save**.
4. Open **Cross-tenant access settings** and read the **Default settings**: inbound and outbound B2B collaboration, and **Trust settings** (whether you accept MFA from the partner's tenant). Leave them as they are.

## 2. Create a resource group and a group for the partner

```bash
RG=rg-az305-b2b
LOC=westeurope
az group create -n $RG -l $LOC
GRP_ID=$(az ad group create --display-name "Partner Contoso Readers" --mail-nickname partner-contoso-readers --query id -o tsv)
az role assignment create --assignee-object-id $GRP_ID --assignee-principal-type Group \
  --role Reader --scope $(az group show -n $RG --query id -o tsv)
```

Giving roles to groups instead of people means access follows membership: removing someone from the group removes everything at once.

## 3. Invite the guest

1. In the Entra admin center, open **Entra ID > Users > + New user > Invite external user**.
2. **Email:** your second address. **Display name:** `Partner Test`. Under **Assignments**, add the group **Partner Contoso Readers**. Select **Review + invite** > **Invite**.
3. Open the user: **User type** is **Guest** and **Invitation state** is **PendingAcceptance**; the user principal name contains `#EXT#`.
4. In the second mailbox, open the invitation and accept it. Back in the admin center, the state becomes **Accepted**.

## 4. See what the guest can do

1. In a private browser window, sign in to the Azure portal with the second address. Use **Settings > Directories + subscriptions** to switch to your tenant.
2. **Resource groups** lists only `rg-az305-b2b`, read-only.
3. Search for **Microsoft Entra ID > Users**: with the limited guest setting, the guest can't browse the directory's users.

## 5. Plan the lifecycle

Guests should not outlive the project. Note how you'd handle it in a real design:

- **Access reviews** (Microsoft Entra ID Governance) that ask the sponsor every quarter whether the guest still needs access.
- **Entitlement management access packages** with an expiry date, so the partner requests access and it ends by itself.
- **Conditional Access** requiring MFA for guests (accepting the partner's MFA through cross-tenant trust settings).

These need Microsoft Entra ID P1 or P2 or ID Governance licences; you don't need them for this lab.

## Check your work

- External collaboration settings allow only admins to invite, and guests have limited access.
- The guest's state is **Accepted**, it's a member of **Partner Contoso Readers**, and it sees only `rg-az305-b2b`.

## Clean up

```bash
az group delete -n rg-az305-b2b --yes
az ad group delete --group "Partner Contoso Readers"
```

Delete the guest in **Entra ID > Users** (select it > **Delete**). Put the guest invite setting back if your tenant needs members to invite guests.

## Troubleshooting

- **No invitation email:** check the junk folder, or copy the **redemption URL** from the user's page and open it while signed in as the guest.
- **The guest sees no subscriptions:** they must switch directory to your tenant; role assignments can also take a few minutes.
- **You can't change External collaboration settings:** you need Global Administrator or External Identity Provider Administrator.
