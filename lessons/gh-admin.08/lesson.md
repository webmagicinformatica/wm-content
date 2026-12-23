# SAML single sign-on: configure, enforce and recover

Your company's security team asks for one rule: nobody reaches company code on GitHub without first signing in through the corporate identity provider. Two weeks later, someone changes a certificate in that identity provider, sign-ins start failing, and every owner is locked out. Both situations come down to SAML single sign-on: how you set it up, how you switch it on safely, and how you get back in when it breaks.

## What SAML SSO does

SAML (Security Assertion Markup Language) is a standard that lets one system, the **identity provider (IdP)**, tell another, the **service provider**, who a user is. Here GitHub is the service provider, and the IdP is a system such as Microsoft Entra ID or Okta.

With SAML SSO on GitHub, people still sign in to GitHub with their own accounts. Before they can reach the protected organization's resources, GitHub sends them to the IdP. If the IdP confirms them, GitHub lets them in for a session. By default that session lasts 24 hours, unless the IdP sets a different length.

SAML SSO is a **GitHub Enterprise Cloud** feature. This page is about enterprises and organizations that use personal accounts; managed user enterprises always authenticate through their IdP. GitHub Enterprise Server configures SAML separately, in its Management Console.

## Organization or enterprise

| | Organization SAML | Enterprise SAML |
|---|---|---|
| Where | Organization **Settings > Authentication security** | Enterprise **Settings > Authentication security** |
| Applies to | That one organization | Every organization in the enterprise |
| Effect on existing organization SAML | None | Overrides it |
| Enforcing | Members without a linked identity are **removed** | Members are not removed; they must authenticate next time they open enterprise resources |

If several organizations should use the same IdP, configure it once at the enterprise. Check the current documentation before switching an enterprise that already has organization-level SAML, because the enterprise setting replaces those configurations.

## The settings

The form asks for values that come from the GitHub application you create in your IdP:

- **Sign on URL**: the IdP's HTTPS endpoint for single sign-on requests. Required.
- **Issuer**: the IdP's identifier, used to check that responses come from it. Optional, but needed for team synchronization.
- **Public certificate**: the IdP's X.509 certificate, used to verify the signature on SAML responses. If the IdP rotates its certificate and you forget to update GitHub, sign-ins fail.
- **Signature method** and **Digest method**: the hashing algorithms your IdP uses.

## Test before you enforce

The safe order is always the same:

1. Enter the settings and select **Test SAML configuration**. GitHub sends you through the IdP. The test must succeed before you can save.
2. Save **without** enforcement first. Members can now link their identities, and nobody is removed.
3. Ask members to sign in through SSO once, and check who has a linked identity.
4. Then turn on enforcement. For an organization, that is **Require SAML SSO authentication for all members**. Members who have not authenticated through the IdP are removed from the organization. Outside collaborators are not required to use SSO.

## Linked identities and sessions

When a member signs in through SSO for the first time, GitHub creates a **linked identity**: their GitHub account joined to their IdP account. An organization owner can see it under **People**, then the member's name, then **SAML identity linked**. That page shows:

- **Linked SSO identity**, with a **Revoke** button.
- **Active SAML sessions**, each with **Revoke**.
- **Authorized credentials**, the tokens and SSH keys the member has authorized, each with **Revoke**.

Revoking a linked identity is useful when it was linked to the wrong IdP account. If you also use SCIM, revoke through the IdP instead, because revoking on GitHub removes the SCIM data and the IdP can no longer deprovision that person.

## Tokens, keys and apps

SSO protects the API and Git too, not just the web.

- **Personal access tokens (classic)** and **SSH keys** must be authorized for each SSO organization. The user opens **Settings > Developer settings > Personal access tokens** (or **SSH and GPG keys**), selects **Configure SSO** next to the credential and then **Authorize** for the organization.
- **Fine-grained personal access tokens** are authorized when they are created, before they get access to the organization.
- **OAuth apps and GitHub Apps** acting for a user need that user to have an active SSO session when they authorize the app. After SSO is enabled, users may need to authorize apps again.

## 2FA and the identity provider

You can require two-factor authentication on the organization as well as SSO. But the SSO step is only as strong as the IdP's own sign-in, so the IdP should enforce **multi-factor authentication** (MFA) for everyone who reaches GitHub through it.

## Recovery codes

After you enable SAML, download the **SSO recovery codes**. They let an owner reach the organization or enterprise when the IdP is misconfigured or down, for example after a certificate change. Each code works only once. Store them in a password manager, outside the IdP itself. Without them, an IdP outage can lock every owner out.

## Worked example

`my-org` enables SAML with Okta. The owner tests the configuration, saves it unenforced and downloads the recovery codes. Over a week, members link their identities; the owner checks People and follows up with two who have not. Only then is enforcement switched on. A developer's script stops working with an SSO error: their classic token was never authorized, so they select **Configure SSO > Authorize**.

## Try it

SAML needs GitHub Enterprise Cloud; a trial enterprise works.

1. In a free organization you own, open **Settings > Authentication security** and see that SAML is offered only on Enterprise Cloud.
2. Open **Settings > Developer settings > Personal access tokens** on your account and find where **Configure SSO** would appear for a classic token.
3. In a trial enterprise, open **Settings > Authentication security**, read the SAML fields, but do not save anything without a working IdP.

Nothing was created, so there is nothing to clean up.

## Exam tips

- Always **test** the SAML configuration and link identities before enforcing it.
- Enforcing at the **organization** removes members without a linked identity; at the **enterprise**, members must authenticate next time.
- Classic PATs and SSH keys need **Configure SSO > Authorize**; fine-grained tokens are authorized when created.
- **SSO recovery codes** are the way back in when the IdP fails.
- Enterprise SAML overrides organization SAML settings.

## Key terms

- **SAML**: a standard for an identity provider to vouch for a user to another service.
- **Identity provider (IdP)**: the system that authenticates employees.
- **Linked identity**: a GitHub account joined to an IdP account for an organization or enterprise.
- **SAML session**: a period after SSO sign-in when the user can reach protected resources.
- **SSO recovery codes**: one-off codes that let an owner bypass a broken IdP.
