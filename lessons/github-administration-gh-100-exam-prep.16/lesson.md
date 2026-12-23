# Rapid review: identities, access and the enterprise environment

A question describes a bank. Every account must be created and removed by the bank's identity provider, developers must not contribute to public projects with their work accounts, and the regulator wants the data stored in the European Union. Two answers look right: "GitHub Enterprise Cloud with Enterprise Managed Users" and "GitHub Enterprise Cloud with data residency". Only one meets every requirement. This review collects the facts that decide questions like this one about identities, access, deployment, licensing and support, arranged as pairs that are easy to mix up.

## Deployment options

| Option | Who owns the accounts | Where it runs | The deciding fact |
|---|---|---|---|
| Enterprise Cloud with personal accounts | Each developer brings a github.com account | github.com | SAML SSO can sit in front of the organizations; people keep one account for work and open source |
| Enterprise Cloud with Enterprise Managed Users (EMU) | The identity provider creates and controls every account through SCIM | github.com | Managed users cannot create public content or contribute outside the enterprise |
| Enterprise Cloud with data residency | Always EMU | The enterprise's own GHE.com subdomain, data stored in a chosen region | Choose it when data location is a requirement; some features differ (check the current documentation) |
| Enterprise Server (GHES) | Built-in accounts, LDAP, SAML or CAS | Your data centre or your own cloud | You install, upgrade, back up and scale it yourself |

Two more facts often decide the answer:

- You cannot convert an enterprise between personal accounts and EMU in place.
- GitHub Connect links GHES to Enterprise Cloud for license sync, Dependabot advisory data, actions from github.com and unified search.

In the bank example, the data location requirement decides it: Enterprise Cloud with data residency, which always uses managed users.

## Authentication look-alikes

- **SAML SSO on one organization vs on the enterprise.** Both need Enterprise Cloud. Enterprise-level SSO applies to every organization in the enterprise. Test the configuration before you enforce it.
- **SSO recovery codes.** They are the way back in when the identity provider is down or misconfigured. Save them before you enforce SSO.
- **Authorizing credentials.** In an organization that uses SAML SSO with personal accounts, a member must authorize each personal access token (classic) and SSH key for that organization before it can reach the organization's resources.
- **2FA and SSO.** An organization can require 2FA for its members. With SSO, the identity provider should enforce multi-factor authentication too.
- **OIDC with Microsoft Entra ID.** For EMU enterprises, OIDC lets GitHub respect Entra conditional access policies, such as IP conditions. SAML does not give you that.
- **GHES sign-in.** Built-in authentication, LDAP, SAML or CAS, chosen in the Management Console.

## SCIM vs team synchronization

| | SCIM provisioning | Team synchronization |
|---|---|---|
| What it manages | User accounts and group membership: create, update, suspend | Team membership only |
| With EMU | Required; IdP groups connect to teams | Not used |
| With personal accounts and SAML | Can remove access when someone leaves (supported providers only) | Maps an IdP group to a team (Microsoft Entra ID and Okta) |

The trap: team synchronization with EMU. In a managed enterprise, teams follow identity provider groups through SCIM instead.

## Roles: match the need

| Need | Role |
|---|---|
| Full control of the organization | Owner (keep at least two, but few) |
| Billing only, no repository access | Billing manager |
| Block users, hide comments, lock conversations | Moderator |
| Manage security alerts and settings without being an admin | Security manager: read access to every repository plus write access to security alerts |
| A bundle of organization permissions | Custom organization role (Enterprise Cloud) |
| Label and close issues without pushing code | Triage repository role |
| One extra permission on top of a base role | Custom repository role (Enterprise Cloud) |
| The same group of people across several organizations | Enterprise team |

Rules that decide questions:

- Access adds up: base permission, team grants and direct grants combine, and the highest one wins.
- Enterprise owners set policies for every organization but do not automatically see repository contents. They can add themselves to an organization as an owner when they need to.

## Licenses

- One license per unique person, however many organizations in the enterprise they belong to.
- Outside collaborators on private or internal repositories consume a license.
- Pending invitations consume a license until they are accepted or cancelled.
- License sync through GitHub Connect counts a person who uses both GHES and Enterprise Cloud once.
- The dormant users report shows seats you may be able to recover.

## Admin or GitHub Support

Admins fix access, roles, SSO linking, policies, runner configuration and license assignment. GitHub Support handles platform incidents, suspected bugs, data restores, account recovery and billing disputes. Before opening a ticket, check the GitHub status page and your own audit log.

On GHES, attach a support bundle and the diagnostics file. You can download both from the Management Console's **Support** page, or use the administrative shell on port 122:

```bash
ssh -p 122 admin@github.example.com -- 'ghe-support-bundle -o' > support-bundle.tgz
ssh -p 122 admin@github.example.com -- 'ghe-diagnostics' > diagnostics.txt
```

Clustered or geo-replicated instances use `ghe-cluster-support-bundle` instead. Enterprise Cloud has no support bundle: you give the enterprise name, times, request IDs, screenshots and, if asked, HAR files.

## Worked example

A company moves to Enterprise Cloud with EMU and Microsoft Entra ID.

1. Accounts come from Entra through SCIM, with the enterprise short code as a username suffix.
2. Team membership follows Entra groups through SCIM groups, not team synchronization.
3. The security team must manage alerts in every repository without admin rights, so they get the security manager role.
4. Contractors join as guest collaborators, who can see internal repositories only in the organizations they are members of.
5. Sign-in must respect an IP-based conditional access policy, so the enterprise uses OIDC rather than SAML.

## Try it

1. Cover the right-hand column of each table above and say the deciding fact out loud.
2. Write the four deployment options on cards, and for each one write one requirement that would make you choose it.
3. Open your practice organization's **People** page and name the role of each member.
4. Make a list of the pairs you missed and reread those topics before your mock exam.

## Exam tips

- Data location in the question points to Enterprise Cloud with data residency, and that always means EMU.
- Team synchronization is never the answer in an EMU enterprise; SCIM groups are.
- Classic tokens and SSH keys need SSO authorization in a SAML organization with personal accounts.
- Outside collaborators on private repositories and pending invitations both consume licenses.
- Support bundles are a GHES tool. On Enterprise Cloud there is nothing to generate.

## Key terms

- **Enterprise Managed Users (EMU)**: accounts created and controlled by the company's identity provider.
- **GHE.com**: Enterprise Cloud with data residency, on its own subdomain.
- **SCIM**: a standard the identity provider uses to create, update and remove accounts.
- **Team synchronization**: mapping an identity provider group to a team's membership.
- **Security manager**: an organization role for managing security alerts and settings.
- **License sync**: counting a person once across GHES and Enterprise Cloud.
- **Support bundle**: a GHES archive of logs and settings for GitHub Support.
