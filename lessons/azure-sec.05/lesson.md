# OAuth permissions and consent: delegated and application permissions, user consent settings and the admin consent workflow

A user gets an email: "Your shared document needs a quick sign-in." The link opens a real Microsoft sign-in page, then a prompt asking a new app called "Doc Viewer Pro" to read their mail and files. They select Accept. No password was stolen, yet the attacker's app can now read that mailbox for as long as the grant exists. This is **consent phishing**, and your consent settings decide how far it can go.

## Two kinds of permission

When an app calls an API such as Microsoft Graph, it asks for **permissions**.

| | Delegated permissions | Application permissions |
|---|---|---|
| Acts as | The signed-in user | The app itself, with no user |
| Limit | The user's own rights | The whole tenant |
| Consent | User or admin, depending on the permission | **Always admin consent** |
| Example | `Mail.Read` reads my mail | `Mail.Read` reads every mailbox |

Delegated consent is like lending your house key to a friend: they can open only the doors you can. Application permissions are a master key for the whole building.

Permissions are written as **scopes** such as `User.Read` (sign in and read the user's profile), `Mail.Read`, or `Files.ReadWrite.All`. Names ending in `.All` usually reach beyond one user's data. Treat these as high-privilege and review them closely: `Mail.ReadWrite`, `Files.ReadWrite.All`, `Directory.ReadWrite.All`, `Application.ReadWrite.All`, `AppRoleAssignment.ReadWrite.All` and `RoleManagement.ReadWrite.Directory`. The last three can be used to grant more privilege, so an app holding them is effectively an admin.

## User consent settings

In the Microsoft Entra admin center, go to **Enterprise apps > Consent and permissions > User consent settings**. The main choices are:

- **Do not allow user consent**: every app needs an admin. Safest, but creates many requests.
- **Allow user consent for apps from verified publishers, for selected permissions**: users can consent only to apps from **verified publishers** (or registered in your tenant) and only for permissions you classify as **low impact**. Microsoft recommends this option.
- **Allow user consent for apps**: users can consent to any app for any permission that doesn't need an admin. Avoid it.

**Permission classifications** (on the same page) let you mark low-impact delegated permissions, such as `User.Read`, `openid`, `profile`, `email` and `offline_access`. **Publisher verification** means the app's publisher proved their identity through the Microsoft partner program, and a verified badge appears on the consent prompt.

For finer control, **app consent policies** define conditions (publisher, permissions, client app) for what users may consent to. Apps that require user assignment always need admin consent. A change to consent settings affects only future consents; existing grants stay until you revoke them.

## The admin consent workflow

When users can't consent, they shouldn't be stuck or tempted to use something unofficial. Under **Consent and permissions > Admin consent settings**:

- **Users can request admin consent to apps they are unable to consent to**: Yes.
- **Who can review admin consent requests**: users, groups or roles.
- Email notifications and expiration reminders for reviewers.
- **Consent request expires after (days)**.

The flow is **request, review, approve or deny**. The user writes a reason; reviewers see it under **Admin consent requests**. Being a reviewer doesn't grant any power: to approve, the reviewer needs a role that can grant that consent, and Microsoft Graph application permissions need a highly privileged role.

## Granting and revoking

To grant tenant-wide admin consent, open the enterprise application, select **Permissions** and **Grant admin consent for <tenant>**. Read every permission before you select it.

The **Permissions** page lists admin consent and user consent grants separately. You can revoke from there, or use Microsoft Graph PowerShell:

```powershell
Connect-MgGraph -Scopes "Application.Read.All","DelegatedPermissionGrant.ReadWrite.All","AppRoleAssignment.ReadWrite.All"
$sp = Get-MgServicePrincipal -Filter "displayName eq 'Doc Viewer Pro'"
Get-MgServicePrincipalOauth2PermissionGrant -ServicePrincipalId $sp.Id      # delegated grants
Get-MgServicePrincipalAppRoleAssignment -ServicePrincipalId $sp.Id          # application permissions
Remove-MgOauth2PermissionGrant -OAuth2PermissionGrantId <grant-id>
Remove-MgServicePrincipalAppRoleAssignment -ServicePrincipalId $sp.Id -AppRoleAssignmentId <assignment-id>
```

Revoking removes the grant, but tokens already issued can work until they expire. To stop an app at once, set **Enabled for users to sign in** to **No** on the enterprise application, which disables its service principal.

## Finding risky grants

- **Audit logs**: filter on the activity **Consent to application**, and also on adding delegated permission grants and app role assignments.
- **Microsoft Defender for Cloud Apps app governance**: inventories OAuth apps, flags overprivileged or unusual apps, and can disable them through policies.
- **Enterprise applications** list: sort by recent creation and look for unfamiliar multitenant apps with broad scopes.

## Worked example

Contoso allows users to consent to any app. After a consent phishing incident, the engineer:

1. Finds "Doc Viewer Pro" in the audit log under **Consent to application**, with `Mail.Read` and `Files.Read.All` granted by 14 users.
2. Sets **Enabled for users to sign in** to **No**, then removes its delegated grants.
3. Changes user consent to **verified publishers, selected permissions**, and classifies `User.Read`, `openid`, `profile`, `email` and `offline_access` as low impact.
4. Turns on the admin consent workflow, with the identity team as reviewers and a 7-day expiry.

The next unverified app asking for mail access produces a request for review, not a grant.

## Try it

Use a test tenant where you hold the Global Administrator role, or another role that can change consent settings.

1. Open **Enterprise apps > Consent and permissions > User consent settings** and note the current option.
2. Open **Permission classifications** and add `User.Read` as low impact.
3. Open **Admin consent settings**, set requests to **Yes**, choose yourself as reviewer, and save.
4. Open any enterprise application, select **Permissions**, and compare the admin consent and user consent tabs.
5. Clean up: restore the consent and admin consent settings you changed, and remove the classification if you added it only for this test.

## Exam tips

- Application permissions **always** need admin consent; delegated ones are capped by the signed-in user's rights.
- The recommended user consent setting is **verified publishers, selected (low-impact) permissions**, plus the **admin consent workflow**.
- Revoke grants on the app's **Permissions** page or with Graph PowerShell; disable sign-in to stop the app quickly.
- "Investigate consent phishing" points to the **Consent to application** audit events and Defender for Cloud Apps app governance.

## Key terms

- **Delegated permission**: access on behalf of a signed-in user.
- **Application permission**: tenant-wide access with no user.
- **Admin consent workflow**: users request, reviewers approve or deny.
- **Consent phishing**: tricking users into granting a malicious app access.
- **Publisher verification**: proof of the app publisher's identity.
