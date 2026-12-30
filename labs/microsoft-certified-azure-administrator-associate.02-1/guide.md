# Lab: Bulk-create users, invite a guest and manage user settings in Microsoft Entra ID

**Goal:** do the identity admin tasks the exam expects: create users in bulk from a CSV file, edit their properties, invite an external guest, restrict who can invite guests, and review self-service password reset (SSPR) and licence assignment.

**Where and cost:** your own Azure subscription's Microsoft Entra tenant, in the Microsoft Entra admin center (entra.microsoft.com) and Azure Cloud Shell (Bash). About 30 minutes. Nothing here costs money: users, guests and the settings in this lab are part of Microsoft Entra ID Free.

**Before you start:**

- You are a Global Administrator of the tenant (the account that created the subscription is) or a User Administrator.
- You need a second email address you can open (a personal mailbox works) to accept the guest invitation.
- Watch the lessons on users, groups, licences and SSPR in this section.

## 1. Find your tenant's domain

In Cloud Shell:

```bash
az rest --method get --url "https://graph.microsoft.com/v1.0/domains" --query "value[?isDefault].id" -o tsv
```

Expected: your default domain, such as `yourname.onmicrosoft.com`. You'll use it in the user names below.

## 2. Bulk-create three users

1. In https://entra.microsoft.com, open **Entra ID > Users > All users** and select **Bulk operations > Bulk create**.
2. Select **Download** to get the CSV template. Open it in a spreadsheet. Keep the first two rows (the version line and the column headings) exactly as they are.
3. Add three rows, replacing `yourdomain.onmicrosoft.com` with your domain, and invent a strong password for each:

   | Name [displayName] | User name [userPrincipalName] | Initial password [passwordProfile] | Block sign in (Yes/No) [accountEnabled] | Department [department] | Usage location [usageLocation] |
   |---|---|---|---|---|---|
   | Asha Rao | asha.rao@yourdomain.onmicrosoft.com | (your password) | No | Finance | IN |
   | Ben Ortiz | ben.ortiz@yourdomain.onmicrosoft.com | (your password) | No | Finance | US |
   | Chen Li | chen.li@yourdomain.onmicrosoft.com | (your password) | Yes | Sales | GB |

   Use the template's own column order; fill only these columns and leave the rest empty.
4. Save as CSV, upload it in **Bulk create**, and select **Submit**. Open **Bulk operation results** (or the notification) until the job shows **Completed** with 3 succeeded.
5. Back in **All users**, filter or search for the three users. Chen Li shows **Account enabled: No** because you blocked sign-in.

The **usage location** matters for licences: a licence can't be assigned to a user without one.

## 3. Edit properties and create a group

1. Open **Chen Li > Edit properties**, set **Job title** to `Sales manager` and, under **Settings**, tick **Account enabled**. Save.
2. In Cloud Shell, read the users back with the Graph API:

   ```bash
   az rest --method get --url "https://graph.microsoft.com/v1.0/users?\$filter=department eq 'Finance'&\$select=displayName,userPrincipalName,usageLocation" --query "value[].[displayName,userPrincipalName,usageLocation]" -o tsv
   ```

   Expected: Asha Rao and Ben Ortiz with their usage locations.
3. Create a security group `Finance Team` (**Groups > All groups > New group**, type **Security**, membership type **Assigned**) and add Asha and Ben. Note the **Dynamic User** membership type: it would add users with `department eq "Finance"` automatically, but it needs Microsoft Entra ID P1.

## 4. Invite an external guest and restrict invitations

1. Open **Entra ID > External Identities > External collaboration settings**. Under **Guest invite settings**, choose **Only users assigned to specific admin roles can invite guest users**. Under **Guest user access**, keep **Guest users have limited access to properties and memberships of directory objects**. Select **Save**.
2. Open **Users > All users > New user > Invite external user**. Enter your second email address, a display name such as `Partner Test`, and select **Review + invite** > **Invite**.
3. Open the invitation email in your other mailbox and accept it. The user's **User type** is **Guest** and, after acceptance, its invitation state shows **Accepted**.
4. Add the guest to `Finance Team`. Guests get access the same way as members: through groups and role assignments.

## 5. Review SSPR and licences

1. Open **Entra ID > Password reset > Properties**. Read the options: **None**, **Selected** (a group) or **All**. To turn on SSPR for users you'd choose **Selected** and pick `Finance Team`, then set **Authentication methods** (number of methods required, and which). Turning on SSPR for regular users needs Microsoft Entra ID P1 (or a Microsoft 365 plan that includes it); administrators always have SSPR. Don't save if your tenant doesn't have the licence.
2. Open **Entra ID > Billing > Licenses > All products** (or **Licenses**). On a tenant with no licences the list is empty. You can view licences here, but you now assign them in the **Microsoft 365 admin center** (`admin.microsoft.com`, under **Billing > Licenses**) or with Microsoft Graph. You assign a product to a user (who must have a usage location) or to a group (group-based licensing, which needs P1).

## Check your work

- Asha Rao, Ben Ortiz and Chen Li exist with their departments and usage locations; Chen Li is enabled with job title `Sales manager`.
- `Finance Team` contains Asha, Ben and the guest, whose state is **Accepted**.
- Only admins can invite guests.

## Clean up

1. Delete the three users and the guest: tick them in **All users** and select **Delete**. Deleted users stay in **Deleted users** for 30 days; select them there and **Delete permanently** if you want them gone now.
2. Delete the `Finance Team` group.
3. If other people in your tenant need to invite guests, set **Guest invite settings** back to what it was.

## Troubleshooting

- **Bulk create fails with a template error:** you changed or removed the first two rows. Download the template again and paste your rows below them.
- **A row fails with `The domain portion of the userPrincipalName property is invalid`:** use your tenant's domain from step 1.
- **The guest invitation email doesn't arrive:** check spam, or open the guest's **Overview** and select **Resend invitation**.
