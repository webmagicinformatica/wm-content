# Microsoft Entra users and groups: creating users, group types, dynamic membership and bulk operations

A company hires twenty people for its sales team on Monday. Each one needs an account, the right licences and access to the sales apps and Azure resources. If you add every person to every app by hand, someone will be missed, and when people move teams the old access stays behind. **Microsoft Entra ID** solves this with users and groups: you create the accounts once, and you give access to groups, so access follows group membership.

## Users: members, guests, cloud and synchronized

Every Microsoft Entra tenant holds user objects. Two properties matter first:

- **User type**: a **member** belongs to your organization; a **guest** is an external person invited to collaborate.
- **Source of authority**: a **cloud-only** user is created and edited in Microsoft Entra ID. A **synchronized** user comes from on-premises Active Directory through **Microsoft Entra Connect Sync** or **Microsoft Entra Cloud Sync**. You edit most of a synchronized user's properties on premises; the next sync overwrites changes made in the cloud.

## Creating users

You can create a user in the Microsoft Entra admin center or the Azure portal (**Users > New user > Create new user**), with the Azure CLI, or with Microsoft Graph PowerShell.

```bash
az ad user create \
  --display-name "Asha Rao" \
  --user-principal-name asha@contoso.onmicrosoft.com \
  --password '<a strong temporary password>' \
  --force-change-password-next-sign-in true
```

```powershell
New-MgUser -DisplayName "Asha Rao" -UserPrincipalName "asha@contoso.onmicrosoft.com" `
  -MailNickname "asha" -AccountEnabled `
  -PasswordProfile @{ Password = "<a strong temporary password>"; ForceChangePasswordNextSignIn = $true }
```

The **user principal name (UPN)** is the sign-in name. Its domain must be a verified domain of the tenant. Properties you will manage often:

| Property | Why it matters |
|---|---|
| Job info (department, job title, manager) | Used by dynamic group rules and by people searching the directory |
| Usage location | Required before a licence can be assigned |
| Account enabled (block sign-in) | Stops sign-in without deleting the user |
| Contact info | Used for notifications and self-service password reset |

Deleted users go to **Deleted users** and can be **restored for 30 days**, with their group memberships and licences. After that they are deleted for good.

## Groups: types and membership

| Group type | Used for |
|---|---|
| **Security** | Access to Azure resources, apps and licences |
| **Microsoft 365** | Collaboration: a shared mailbox, calendar, files and a team; can also be used for access |

Each group also has a **membership type**:

- **Assigned**: an owner or administrator adds and removes members by hand.
- **Dynamic user**: members are added and removed automatically by a rule on user properties.
- **Dynamic device**: the same for device objects (Security groups only).

A simple picture helps: an assigned group is a guest list you write by hand, and a dynamic group is a bouncer who checks every badge against a rule.

## Dynamic membership rules

A rule compares user properties with operators such as `-eq`, `-ne`, `-contains`, `-startsWith` and `-in`, joined with `-and` and `-or`:

```text
(user.department -eq "Sales") -and (user.country -eq "India")
```

When a user's department changes, the user joins or leaves the group automatically, and the access and licences given to the group follow. Points to remember:

- Dynamic groups need **Microsoft Entra ID P1** (or higher) licences for the users they cover.
- You can't add or remove members of a dynamic group by hand.
- You can change a group's membership type from assigned to dynamic or back. Switching to dynamic replaces the current members with the rule's results.
- Processing a rule can take a while in a large tenant.

## Bulk operations and administrative units

For many users at once, use **Bulk operations**: download a CSV template, fill one row per user, and upload it to **Bulk create**, **Bulk invite** (guests) or **Bulk delete**. You can also **Download users** to a CSV for a report. Bulk results show which rows succeeded and which failed.

**Administrative units** let you delegate management of a subset of users or groups, for example letting a regional help desk reset passwords only for the Mumbai office.

## Worked example

The sales team: you set each new user's department to `Sales` during bulk create. A dynamic Security group **Sales staff** uses the rule `user.department -eq "Sales"`. You assign the group a licence, an app and an Azure role on the sales resource group. On Monday all twenty users have access within minutes, and when someone moves to marketing, HR changes the department and the access goes with it.

## Try it

1. In Cloud Shell, create a test user with `az ad user create` (as above, with your tenant's domain).
2. Create a Security group: `az ad group create --display-name "Test Sales" --mail-nickname testsales`.
3. Add the user: `az ad group member add --group "Test Sales" --member-id $(az ad user show --id <upn> --query id -o tsv)`.
4. In the portal, open the group and look at **Membership type**; if your tenant has P1, create a dynamic group with the rule builder.
5. Clean up: `az ad group delete --group "Test Sales"` and `az ad user delete --id <upn>`.

## Exam tips

- A synchronized user's properties are changed in on-premises Active Directory, not in the portal.
- "Automatically add users when their department changes" points to a **dynamic user group**, which needs **P1**.
- Members of a dynamic group can't be added by hand; change the rule or the user's properties instead.
- Deleted users can be restored for 30 days.
- Use **Security** groups for Azure role assignments and licences; Microsoft 365 groups are for collaboration.

## Key terms

- **User principal name (UPN)**: the user's sign-in name, such as asha@contoso.com.
- **Member / guest**: an internal user / an invited external user.
- **Dynamic group**: a group whose members come from a rule on user or device properties.
- **Bulk operations**: CSV-based create, invite and delete of many users at once.
- **Administrative unit**: a container that limits an administrator's scope to some users and groups.
