# Identity-based access for Azure Files: AD DS, Microsoft Entra Domain Services and Microsoft Entra Kerberos

A team moves its old file server to an **Azure file share**. Mounting it with the **storage account key** works, but that key is like a master password: everyone using it has full control, and you can't tell who changed what. Instead, users should open the share with **their own identity**, and the familiar folder permissions should keep working.

## The three identity sources

Azure Files SMB shares can use **Kerberos** authentication from one of these sources:

| Source | Use it when |
|---|---|
| **On-premises AD DS** | You have Active Directory domain controllers (on premises or in Azure VMs) and domain-joined clients. The storage account is joined to the domain, for example with the **AzFilesHybrid** PowerShell module. |
| **Microsoft Entra Domain Services** | You use the managed domain service in Azure; clients are joined to that managed domain. |
| **Microsoft Entra Kerberos** | You have **hybrid user identities** (synced from AD to Microsoft Entra ID) and want clients joined to Microsoft Entra ID to get tickets **without line of sight to domain controllers**. Support for cloud-only identities was added in preview. |

**Only one** identity source can be enabled on a storage account at a time.

## Two layers of permission

1. **Share-level permissions** use **Azure RBAC** roles assigned to users or groups, at the share or the account:
   - **Storage File Data SMB Share Reader**: read access.
   - **Storage File Data SMB Share Contributor**: read, write and delete.
   - **Storage File Data SMB Share Elevated Contributor**: also change Windows ACLs.
   - Or a **default share-level permission** that applies to **all authenticated identities**, handy when you only want to manage access with ACLs.
2. **Directory and file-level permissions** use **Windows ACLs** (NTFS-style), set with File Explorer or `icacls`.

A request must pass **both** layers. The more restrictive result wins.

## The flow

A user signs in to a domain-joined PC, opens `\\stfiles.file.core.windows.net\finance`, and the client gets a **Kerberos ticket** for the storage account. Azure Files checks the **share-level role**, then the **Windows ACL** on the folder, and only then opens the file.

## Mounting

- SMB uses **TCP port 445**, which many home and corporate networks block outbound. If it's blocked, use a VPN, ExpressRoute, or Azure File Sync.
- The portal's **Connect** button gives a ready script, which mounts with `net use` (Windows) or `mount` (Linux).
- To set ACLs the first time, an admin can mount once with the account key, or use the Elevated Contributor role.

## NFS shares

**NFS** shares (on SSD, Premium file shares) don't use identity-based authentication. They're secured with **network** controls: a private endpoint or a virtual network rule. Encryption in transit for NFS uses TLS through the **AzNFS** mount helper, controlled by the account's **Require encryption in transit for NFS** setting.

## Worked example

A company has on-premises AD synced with Microsoft Entra Connect and laptops joined to Microsoft Entra ID that often work from home. Mounting the share should not need a VPN to a domain controller, so the admin picks **Microsoft Entra Kerberos**, grants the finance group **Storage File Data SMB Share Contributor** on the `finance` share, and keeps the existing folder ACLs that were copied from the old server.

## Try it

1. In the portal, open a storage account that has a file share, go to **Data storage > File shares**, and read the **Identity-based access** setting: whether it is configured, and with which source.
2. Open the share, choose **Access control (IAM) > Add > Add role assignment**, and assign **Storage File Data SMB Share Reader** to a test group.
3. Confirm it: `az role assignment list --scope <share-resource-id> --output table`, where the share's ID ends in `/fileServices/default/fileshares/<share>`.
4. Clean up: `az role assignment delete --assignee <group-object-id> --role "Storage File Data SMB Share Reader" --scope <share-resource-id>`.

## Exam tips

- Hybrid users, clients joined to Microsoft Entra ID, no domain controller line of sight: **Microsoft Entra Kerberos**.
- Share-level access is an **Azure role**; file-level access is a **Windows ACL**. Both apply.
- "Let a user change NTFS permissions" points to **Storage File Data SMB Share Elevated Contributor**.
- One identity source per storage account.
- Can't mount from a branch office: check **port 445**.

## Key terms

- **Identity-based authentication**: SMB access with users' own Kerberos tickets.
- **AzFilesHybrid**: PowerShell module that joins a storage account to AD DS.
- **Share-level permission**: an Azure role that controls access to a whole share.
- **Windows ACL**: file and folder permissions checked after share-level permissions.
- **Default share-level permission**: one share-level role applied to all authenticated identities.
