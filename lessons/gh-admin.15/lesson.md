# Strengthening enterprise security posture and protecting data

A developer's laptop is stolen from a café. On it: a saved GitHub session, an SSH key and a personal access token. What stops the thief from cloning your company's private repositories tonight? The answer is not one setting but a set of them, layered: who can sign in, from where, with which keys, and what data is allowed to leave. That set is your enterprise's **security posture**.

## Layer 1: strong sign-in

- **Require two-factor authentication (2FA)** for everyone in the organization or enterprise. Members without 2FA lose access to the organization's resources until they turn it on.
- On GitHub.com organizations you can go further and **require secure methods of 2FA**: passkeys, security keys, authenticator apps and GitHub Mobile. Anyone who still has SMS configured is blocked until they remove it.
- On **GitHub Enterprise Cloud**, require **SAML single sign-on** for the organization or the whole enterprise, so access also depends on your identity provider, where you can enforce multifactor authentication and remove leavers in one place. With Enterprise Managed Users, every account comes from the identity provider.

## Layer 2: where people connect from

An **IP allow list** (GitHub Enterprise Cloud, for an enterprise or an organization) refuses access to private resources from addresses that are not on the list. It covers the web interface, Git over HTTPS and SSH, and API calls with personal access tokens, OAuth app tokens, SSH keys and GitHub App tokens. Entries on the enterprise list are inherited by every organization.

Points to know:

- **GitHub Apps**: their requests come from the app's servers, not your office. Turn on **Enable IP allow list configuration for installed GitHub Apps** to add the addresses an app's owner has declared. This only covers requests made by app installations, not people connecting from those addresses, and it does not apply to OAuth apps.
- **Codespaces**: an organization IP allow list stops Codespaces from working for that organization's repositories.
- **Lock-out risk**: keep at least two owners and a stable network range on the list.
- With **Enterprise Managed Users and Microsoft Entra ID using OIDC**, you can rely on Entra **conditional access policies** for IP conditions instead of GitHub's own list.

## Layer 3: which keys work

Personal SSH keys live on laptops for years. An **SSH certificate authority** (CA) changes that. You add your CA's public key to the organization or enterprise (GitHub Enterprise Cloud and GitHub Enterprise Server), and your own system signs short-lived SSH certificates for each user. You can then **require SSH certificates**, so personal SSH keys no longer reach your repositories. A CA added to the enterprise covers every organization in it.

A stolen certificate expires on its own, often within a day, which is the point.

## Layer 4: where data can go

Several policies stop code and information from leaving:

| Policy | What it prevents |
|---|---|
| Disable forking of private and internal repositories | Copies of private code in other accounts |
| Restrict repository visibility changes to owners | A private repository being made public by mistake |
| Restrict or disable deploy keys | Long-lived keys that keep working after their creator leaves; disabling them disables existing keys too |
| Restrict email notifications to verified or approved domains | Organization activity being emailed to personal inboxes |
| Enterprise Managed Users | Managed users cannot create public repositories or other public content |

To restrict email notifications, an owner first **verifies** (with a DNS TXT record) or **approves** a domain such as `example.com` for the organization or enterprise. After that, members can only receive notifications about organization activity at addresses on those domains. Outside collaborators are not covered by the restriction. Verified domains also let owners see members' email addresses on that domain. Restricting notifications is available on GitHub Enterprise Cloud and GitHub Enterprise Server.

## Layer 5: detection and response

Access controls are only half of a posture. The other half is noticing and reacting:

- **GitHub Advanced Security** products (GitHub Secret Protection and GitHub Code Security) find leaked secrets, vulnerable dependencies and code flaws, and push protection blocks secrets before they land.
- **Audit log streaming** (GitHub Enterprise Cloud, and recent GitHub Enterprise Server releases) sends every event to your security monitoring system for long retention and alerts.
- A clear **incident process**: who revokes access, who rotates credentials, who searches the audit log and who tells whom.

## Worked example

Back to the stolen laptop, in an enterprise with this posture:

1. The saved session needs SAML SSO, which the identity provider ends when IT disables the user.
2. The token and SSH key are refused from the café, because the IP allow list only accepts the company's ranges.
3. The SSH key is useless anyway: the enterprise requires SSH certificates, and the user's certificate expired last night.
4. Audit log streaming shows the failed attempts in the security monitoring system, and the incident process revokes the token.

## Try it

In a free organization you own:

1. Open **Settings > Authentication security** and read the 2FA options, including the option for secure methods.
2. Look for the **IP allow list** and **SSH certificate authorities** sections, and **Verified and approved domains**. Note which need GitHub Enterprise Cloud.
3. Open **Settings > Member privileges** and confirm that forking of private repositories is off.
4. Nothing to clean up if you only read; undo any setting you changed in an organization that is not for practice.

## Exam tips

- IP allow lists are a GitHub Enterprise Cloud feature; enable the option for installed GitHub Apps so app traffic is not blocked.
- An organization IP allow list stops Codespaces for its repositories.
- An SSH certificate authority lets you require short-lived, company-signed SSH certificates instead of personal keys.
- Restricting email notifications needs a verified or approved domain first.
- With EMU and Entra ID OIDC, conditional access policies can replace the IP allow list.

## Key terms

- **Security posture**: the combined settings and processes that protect an enterprise.
- **IP allow list**: a list of addresses allowed to reach private resources.
- **SSH certificate authority**: a key that signs short-lived SSH certificates for users.
- **Verified domain**: a domain proven to belong to the organization or enterprise.
- **Conditional access policy**: an identity provider rule that decides when sign-in is allowed.
