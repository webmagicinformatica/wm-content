# SCIM provisioning and team synchronization: how they differ

An engineer leaves the company on Friday. HR disables her account in the identity provider within the hour. On Monday, an auditor asks whether she still has any access to GitHub, and whether she is still on the `payments` team. Whether the answer is "no, automatically" or "someone has to check by hand" depends on two integrations that people often mix up: **SCIM provisioning** and **team synchronization**.

## Two different jobs

| | SCIM provisioning | Team synchronization |
|---|---|---|
| What it manages | Identities and membership: who exists, who is in the organization or enterprise | Team membership only |
| Direction | IdP creates, updates and removes users through GitHub's SCIM API | IdP groups mapped to GitHub teams |
| Adds people to the organization | Yes | No: it only adds existing members to teams |
| Used with Enterprise Managed Users | Yes, it is how every managed user is created | No, not needed |
| Used with personal accounts and SAML | Optional, at organization level, supported IdPs | Optional, Microsoft Entra ID and Okta |

Short version: **SCIM manages people; team sync manages teams.**

Both are **GitHub Enterprise Cloud** features that build on SAML or OIDC single sign-on. GitHub Enterprise Server has its own directory options, such as LDAP sync.

## SCIM: provisioning identities

SCIM (System for Cross-domain Identity Management) is an open standard. The identity provider (IdP) calls GitHub's SCIM API whenever something changes:

- **Create**: a person is assigned to the GitHub application in the IdP.
- **Update**: their name, email or group membership changes.
- **Remove**: they are unassigned or disabled, and GitHub removes or suspends their access.

### With Enterprise Managed Users

In an enterprise with managed users, SCIM is not optional. Every managed user account except the setup user is created by SCIM, and users and groups come **only** from the IdP. You connect an IdP group to a GitHub team, and the team's members follow the group. You never invite anyone by hand.

### With personal accounts and SAML

When people bring their own personal accounts, an organization that uses SAML SSO can also turn on SCIM with a supported IdP. The documentation names Microsoft Entra ID, Okta and OneLogin; check the current list. SCIM then invites new members and, more importantly, **removes them from the organization** when they are unassigned in the IdP.

Without SCIM, disabling someone in the IdP only stops their SSO sessions. They are not removed from the organization; an owner has to remove them by hand.

## Team synchronization

Team synchronization maps one or more IdP groups to a GitHub team. When someone joins or leaves the group, GitHub adds them to the team or removes them.

- It supports **Microsoft Entra ID** and **Okta**, and needs SAML SSO with the **Issuer** field filled in.
- You can turn it on for one organization or for the whole enterprise. If SAML is set at the enterprise level, team sync is set there too.
- It is **not a provisioning service**. In most cases it adds someone to a team only if they are already an organization member.
- With **Enterprise Managed Users** you do not use it: SCIM already manages team membership from IdP groups.

## Choosing

- **EMU enterprise**: SCIM is required, and IdP groups drive teams. No team sync.
- **Personal accounts, and you want leavers removed automatically**: SCIM at organization level, if your IdP supports it.
- **Personal accounts, and you only want team membership to follow IdP groups**: team synchronization.
- Some organizations with personal accounts use **both**: SCIM for joining and leaving, team sync for teams.

## Deprovisioning in practice

What happens when someone is removed depends on the model.

**Personal accounts with organization SCIM**

- The person is removed from the organization, but the account itself stays theirs.
- Their access to private organization repositories ends, including access through tokens and SSH keys authorized for the organization.
- Once they have no access left anywhere in the enterprise, they stop using a licence. Check the current documentation for how licences are counted.

**Enterprise Managed Users**

- The managed user is **suspended**, not deleted, and the username is replaced with a hash plus the short code.
- A **soft deprovision**, such as unassigning the user, can be reversed. Forks of private or internal repositories are deleted within 24 hours and restored if the user is unsuspended within 90 days.
- A **hard deprovision**, deleting the user in the IdP, cannot be reversed. Repositories the user owns are deleted, and so are their personal access tokens, SSH keys and GPG keys. Comments and other content they created stay.

## Worked example

`my-org` uses personal accounts with SAML SSO through Microsoft Entra ID. The owner:

1. Turns on SCIM for the organization, so assigning a person in Entra ID invites them and unassigning removes them.
2. Turns on team synchronization and maps the Entra group `Payments Engineers` to the GitHub team `payments`.
3. When the engineer from the opening leaves, HR disables her in Entra ID. SCIM removes her from `my-org`, and she drops out of `payments` because she is no longer a member at all.

## Try it

These features need GitHub Enterprise Cloud; a trial works for team sync if you connect a test IdP.

1. In a free organization you own, open **Settings > Authentication security** and note that SAML, and therefore SCIM and team sync, need Enterprise Cloud.
2. Open the GitHub documentation page "About SCIM for organizations" and find the supported IdPs.
3. Open "Managing team synchronization for your organization" and note the requirements, such as the Issuer field.

Nothing was created, so there is nothing to clean up.

## Exam tips

- **SCIM** creates, updates and removes identities and membership; **team sync** changes team membership only.
- With **EMU**, SCIM is required and team sync is not used: IdP groups connect to teams through SCIM.
- Team sync supports **Microsoft Entra ID and Okta** and does not invite non-members.
- Without SCIM, disabling a user in the IdP does not remove them from the organization.
- Deprovisioning a managed user **suspends** the account; it is not deleted.

## Key terms

- **SCIM**: an open standard for provisioning users from an IdP.
- **Provisioning / deprovisioning**: creating and removing user access automatically.
- **Team synchronization**: mapping IdP groups to GitHub teams.
- **Soft and hard deprovision**: reversible suspension vs permanent removal of a managed user.
