# Choosing and configuring an identity provider for GitHub

A company already signs its staff in to email, chat and HR tools through one identity provider. Now it is adopting GitHub Enterprise and asks you: can we use the same provider, which GitHub option should we connect it to, and what are the setup steps? The answer changes with the deployment: GitHub Enterprise Cloud with personal accounts, Enterprise Cloud with Enterprise Managed Users, or GitHub Enterprise Server.

## What an identity provider does here

An **identity provider (IdP)** is the system that holds employee accounts and checks their sign-in, such as Microsoft Entra ID, Okta or PingFederate. For GitHub it can do two jobs:

- **Authentication**: confirming who a person is, through SAML, OIDC, LDAP or CAS depending on the deployment.
- **Provisioning**: creating, updating and removing accounts and group membership, usually through **SCIM**.

## The options at a glance

| | GHEC, personal accounts | GHEC, Enterprise Managed Users | GHES |
|---|---|---|---|
| Sign-in methods | SAML SSO on organizations or the enterprise | SAML, or OIDC with Microsoft Entra ID | Built-in, LDAP, SAML or CAS |
| Provisioning | Optional SCIM per organization (supported IdPs); team sync with Entra ID or Okta | SCIM required | LDAP sync, or SCIM with SAML where supported (check the current documentation) |
| Where you configure it | Enterprise or organization **Settings > Authentication security** | Signed in as the setup user, enterprise settings | **Management Console** |

## Partner identity providers for EMU

For Enterprise Managed Users, GitHub has **partner identity providers**: **Microsoft Entra ID**, **Okta** and **PingFederate**. "Partner" means a paved-path integration: GitHub works with the IdP's developers, and when you use **one partner IdP for both authentication and provisioning**, GitHub Support helps with the IdP application and its integration with GitHub.

### Other SAML 2.0 and SCIM 2.0 providers

You can use another system, or a combination of systems, if it:

- authenticates with **SAML 2.0**, and
- provisions users with **SCIM 2.0** through GitHub's REST API, following GitHub's integration guidelines.

The limit is support. GitHub does not test every system, and GitHub Support may not be able to help with mixed or untested setups, so you rely on the vendor's documentation and support. Some combinations are explicitly unsupported; for example, Okta for one job and Entra ID for the other. Check the current documentation before you plan a mixed setup.

## Microsoft Entra ID with OIDC

With EMU, **Microsoft Entra ID** is the only IdP that supports **OIDC** (OpenID Connect) sign-in. The reason to choose it is **conditional access policy (CAP)** support. GitHub checks Entra's policies, including **IP conditions**:

- on web sign-in,
- on each use of a personal access token or SSH key that belongs to a managed user,
- when an app acts on a user's behalf, using the app server's IP address.

GitHub cannot enforce device compliance conditions, and requests authenticated with a deploy key, or by a GitHub App acting as itself, are not checked against CAP. Multi-factor authentication is enforced by Entra at sign-in.

## GitHub Enterprise Server

GHES runs on your own infrastructure, and you choose its authentication in the **Management Console** (`https://HOSTNAME/setup`), under **Authentication**:

- **Built-in authentication**: accounts and passwords stored on the appliance.
- **LDAP**: sign-in against an existing directory such as Active Directory. **LDAP sync** keeps users and team membership in step with directory groups on a schedule.
- **SAML**: sign-in through a SAML IdP.
- **CAS**: sign-in through a Central Authentication Service server.

You can allow some users who are not in the external provider to keep built-in accounts, which is useful for service and emergency accounts.

## The configuration outline

Whatever the IdP, the order is similar:

1. **Create the GitHub application in the IdP.** Partner IdPs offer a ready-made GitHub app; otherwise create a SAML application.
2. **Map attributes.** Send a stable unique identifier as the `NameID`, plus username, email and display name. For SCIM, the SAML `NameID` and SCIM `userName` must match.
3. **Assign users and groups** to the application.
4. **Enter the IdP's values in GitHub**: sign on URL, issuer and certificate, or the OIDC connection for Entra ID.
5. **Test with one user** before anyone else depends on it. On Enterprise Cloud, the SAML form has a **Test SAML configuration** step.
6. **Enforce**, save the SSO recovery codes, then turn on provisioning for everyone.

## Decision points

| If the company... | Consider |
|---|---|
| Already runs Entra ID, Okta or PingFederate | That IdP as a partner IdP, for both jobs |
| Needs conditional access, such as IP-based rules | EMU with Entra ID and OIDC |
| Has an on-premises directory and self-hosts | GHES with LDAP and LDAP sync |
| Needs data stored in a specific region | GHEC with data residency on GHE.com, which uses EMU, so pick a supported IdP |
| Needs MFA everywhere | Enforce it in the IdP, since sign-in happens there |

## Worked example

A retailer uses Entra ID for all staff, must block sign-ins from outside its networks, and wants accounts removed the moment HR offboards someone. It chooses EMU, connects Entra ID with **OIDC** for conditional access and **SCIM** for provisioning, and tests with one pilot user before assigning everyone. A separate engineering lab that runs GHES on premises connects that server to the company's Active Directory with **LDAP** and LDAP sync.

## Try it

1. Open the GitHub documentation page "About Enterprise Managed Users" and find the table of partner IdPs and the protocols each supports.
2. Open "About support for your IdP's Conditional Access Policy" and list what CAP does and does not check.
3. If you have a GitHub Enterprise Cloud trial with personal accounts, open the enterprise **Settings > Authentication security** page and read the SAML fields without saving.

Nothing was created, so there is nothing to clean up.

## Exam tips

- Partner IdPs for EMU: **Entra ID, Okta and PingFederate**. Use one partner IdP for both authentication and provisioning for full support.
- Other IdPs must support **SAML 2.0 and SCIM 2.0**, with limited help from GitHub Support.
- **OIDC and conditional access** are available only with **Microsoft Entra ID**.
- GHES authentication is set in the **Management Console**: built-in, LDAP, SAML or CAS.
- Test with one user before enforcing, and keep recovery codes.

## Key terms

- **Partner IdP**: an IdP with a paved-path, supported integration for EMU.
- **OIDC**: OpenID Connect, a sign-in standard built on OAuth 2.0.
- **Conditional access policy (CAP)**: Entra ID rules, such as IP conditions, that GitHub enforces with OIDC.
- **LDAP sync**: GHES feature that updates users and teams from directory groups.
- **CAS**: Central Authentication Service, a single sign-on protocol GHES supports.
