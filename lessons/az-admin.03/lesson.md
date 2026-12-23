# Managing external users: B2B invitations, guest settings and cross-tenant access

A consultant from a partner company needs to review the resources in one resource group for two weeks. You could create a new account for them, with a password to remember and an account to remember to delete. A better way is **Microsoft Entra B2B collaboration**: you invite the consultant, they sign in with the account they already have, and you control their access in your own tenant.

## How B2B collaboration works

When you invite someone, Microsoft Entra ID creates a **guest user** object in your tenant. The person keeps signing in with their **home identity**:

- a work account in another Microsoft Entra tenant,
- a Microsoft account,
- a Google account, or another identity provider set up for federation,
- or **email one-time passcode**, when none of those apply.

Their password and MFA stay with their home organization. Your tenant decides what they can access. Two properties are separate: the **user type** (Guest or Member) and where the identity lives (internal or external). An external user can be a **Member** when you want them to have member-level directory access, for example in a multi-tenant organization.

## Inviting guests

- **Portal**: **Microsoft Entra ID > Users > New user > Invite external user**. Enter the email address, an optional personal message, and optionally groups and roles.
- **Bulk invite**: download the CSV template under **Bulk operations**, add one row per guest, and upload it.
- **Microsoft Graph**: the `invitations` API, for example from Cloud Shell:

```bash
az rest --method post \
  --url https://graph.microsoft.com/v1.0/invitations \
  --body '{"invitedUserEmailAddress":"ravi@partner.example.com","inviteRedirectUrl":"https://myapps.microsoft.com","sendInvitationMessage":true}'
```

The guest **redeems** the invitation from the email link (or by signing in to an app shared with them). Until then, the guest's invitation state is pending acceptance; you can resend it.

## External collaboration settings

In **Microsoft Entra ID > External Identities > External collaboration settings** you decide:

| Setting | Options |
|---|---|
| Guest user access | Same as members; **limited access to properties and memberships of directory objects** (default); restricted to their own directory objects (most restrictive) |
| Guest invite settings | From anyone in the organization, through members and specific admin roles, only users with specific admin roles such as **Guest Inviter**, to no one |
| Collaboration restrictions | Allow any domain; **deny** listed domains; or **allow only** listed domains |

## Cross-tenant access settings

For other Microsoft Entra organizations, **cross-tenant access settings** add finer control. There are **default settings** and **per-organization settings**, each with **inbound** (their users coming to you) and **outbound** (your users going to them) rules for B2B collaboration and **B2B direct connect** (used for Teams shared channels). Inbound **trust settings** can accept the other tenant's **MFA** and device compliance claims, so a guest isn't asked for MFA twice.

## Giving a guest access to Azure resources

A guest is a security principal like any other. Assign an Azure role at the smallest scope that works, for example **Reader** on one resource group, or add the guest to a group that has the role. Avoid Microsoft Entra directory roles for this: they manage the directory, not Azure resources.

To keep guest access tidy, review it regularly. **Access reviews** (Microsoft Entra ID P2 or ID Governance) can ask group owners or the guests themselves to confirm access, and remove guests who don't.

## Worked example

You invite ravi@partner.example.com, add the guest to a group **Partner reviewers**, and assign that group **Reader** on `rg-sales`. The partner's tenant is added to cross-tenant access settings with inbound MFA trust. External collaboration settings allow invitations only to the partner's domain. After two weeks, you remove the guest from the group, or delete the guest user.

## Try it

1. In the portal, open **External Identities > External collaboration settings** and read the current guest access and invite settings.
2. Invite an email address you own (**Users > New user > Invite external user**) and redeem the invitation in a private browser window.
3. Open the guest user and note **User type: Guest** and the identity issuer.
4. Clean up: delete the guest user.

## Exam tips

- "Partner signs in with their own account" points to **B2B collaboration** (invite a guest), not a new member account.
- "Only allow invitations to one partner's domain" points to the **allow list** in collaboration restrictions.
- "Don't prompt guests from a trusted partner for MFA again" points to **inbound trust settings** in cross-tenant access.
- Give guests **Azure roles** at a narrow scope for Azure resources; directory roles are for managing the directory.

## Key terms

- **Guest user**: a user object for an external person who signs in with their home identity.
- **Redemption**: the guest accepting the invitation.
- **External collaboration settings**: tenant-wide rules for guest access and invitations.
- **Cross-tenant access settings**: inbound and outbound rules and trust for other Microsoft Entra tenants.
- **Email one-time passcode**: a code sent by email for guests without another supported identity.
