# Enterprise Managed Users vs personal accounts: what changes for users and admins

A developer joins a company that uses GitHub Enterprise Cloud. On her first day she asks a simple question: do I use my own GitHub account, the one with my open source work on it, or does the company give me a new one? The answer depends on a choice the company made when it set up its enterprise: personal accounts or **Enterprise Managed Users** (EMU). That one choice changes how people sign in, what they can do on the rest of GitHub, and how administrators add and remove them.

## Two models on GitHub Enterprise Cloud

Both models are options of **GitHub Enterprise Cloud** and need an enterprise account. GitHub Enterprise Server is a different product with its own sign-in options, so this page does not apply to it.

- **Personal accounts.** Each developer brings their own github.com account. The company invites that account into its organizations. The account belongs to the developer and exists before and after the job.
- **Enterprise Managed Users.** The company's identity provider (IdP), the system that holds employee accounts, creates the GitHub accounts. They are called **managed user accounts**, or managed users. The company owns and controls them completely.

An enterprise with managed users is a separate type of enterprise account. It is also the model used by GitHub Enterprise Cloud with data residency on GHE.com.

## How managed users are created and removed

With EMU, nobody signs up. The IdP **provisions** each account through SCIM (System for Cross-domain Identity Management), a standard for creating, updating and removing users automatically.

- **Create**: assigning a person to the GitHub application in the IdP creates their managed user.
- **Update**: name or email changes in the IdP flow through to GitHub.
- **Suspend**: removing the person in the IdP suspends the managed user, so they cannot reach the enterprise any more.

GitHub builds the username from the IdP's identifier plus an underscore and the enterprise's **short code**. With the short code `octo`, a person called Mona might become `mona_octo`. The short code is chosen when the enterprise is set up.

## What managed users cannot do

Managed users live inside the enterprise. They can view public repositories on GitHub, but they cannot take part in anything outside the enterprise.

| Activity | Managed user |
|---|---|
| Create public repositories, or gists | No |
| Push, open issues or pull requests, comment or react outside the enterprise | No |
| Star, watch or fork repositories outside the enterprise | No |
| Follow users outside the enterprise | No |
| Be invited to organizations or repositories of other enterprises | No |
| Fork private or internal repositories inside the enterprise | Yes, if enterprise policy allows |
| Own repositories in their own namespace | Only private ones, if the enterprise allows it |

This is the point of EMU: code and conversations cannot leak to public GitHub through a work account.

## How managed users sign in

A managed user never has a GitHub password of their own. **Authentication always goes through the IdP.**

- **SAML** single sign-on works with every supported IdP.
- With **Microsoft Entra ID**, you can use **OIDC** (OpenID Connect) instead. Then GitHub respects Entra **conditional access policies**, for example a rule that allows sign-in only from company IP addresses.

GitHub's partner identity providers for EMU are Microsoft Entra ID, Okta and PingFederate. Other providers can work if they support SAML 2.0 and SCIM 2.0; check the current documentation for what is supported.

## The setup user and guest collaborators

Two special cases are worth knowing.

- **The setup user.** When the enterprise is created, GitHub gives you one account named after the short code with `_admin` added, for example `octo_admin`. It is the only account not created by SCIM. You use it to configure SAML or OIDC and provisioning. Store its password and the enterprise's SSO recovery codes in a password manager, because you need them if the IdP ever fails.
- **Guest collaborators.** Contractors still need a managed user, provisioned from the IdP, but you assign them the **guest collaborator** role. A guest collaborator can see internal repositories only in organizations where they are a member, instead of across the whole enterprise.

## Personal accounts with SAML SSO

With personal accounts, one account serves both work and open source. The company can still add control:

- **SAML SSO** on the enterprise or its organizations links each personal account to a corporate identity. The link applies only to the protected organizations. The rest of GitHub is unaffected.
- When someone leaves, the IdP stops their SSO sessions for company resources, but the personal account itself keeps existing.
- Developers can keep contributing to open source projects with the same account.

## How to choose

| Question | Points to |
|---|---|
| Must the company create, own and remove every account? | EMU |
| Do developers need to contribute to public open source with their work identity? | Personal accounts |
| Is data residency on GHE.com required? | EMU (it always uses managed users) |
| Do you want the lightest change for people who already have accounts? | Personal accounts with SAML SSO |

Decide early. You **cannot convert** an existing enterprise between the two models in place: moving to EMU means a new enterprise account and migrating repositories and people into it.

## Worked example

Example Bank must prove that every account is issued and removed by HR systems, and that no code can be pushed to public repositories. It chooses EMU with Microsoft Entra ID and OIDC, so conditional access blocks sign-ins from unknown networks. Its developer relations team, which maintains public open source projects, works from personal accounts in a separate setup, because managed users cannot contribute outside the enterprise.

## Try it

You can explore this without an enterprise.

1. Open the GitHub documentation page "About Enterprise Managed Users" and find the list of partner identity providers.
2. Open the page on abilities and restrictions of managed user accounts. Compare it with the table above.
3. In a free organization you own, open **Settings > Authentication security** and note that SAML single sign-on is offered only with GitHub Enterprise Cloud.
4. Write down which model you would choose for your own company, and one reason.

Nothing was created, so there is nothing to clean up.

## Exam tips

- "The company must own and control every account" or "users must not contribute to public repositories" points to **Enterprise Managed Users**.
- Managed usernames end with an underscore and the enterprise **short code**, such as `mona_octo`; the setup user is `<shortcode>_admin`.
- **OIDC** with **Microsoft Entra ID** is what lets GitHub enforce conditional access policies for managed users.
- With personal accounts, SAML SSO controls access to the protected organizations only; the account still belongs to the user.
- You cannot convert between personal accounts and EMU in place.

## Key terms

- **Enterprise Managed Users (EMU)**: an enterprise whose accounts are created and controlled by the company's IdP.
- **Managed user account**: an account provisioned by the IdP, limited to the enterprise.
- **Short code**: the enterprise's identifier, added to every managed username.
- **Setup user**: the first enterprise owner of an EMU enterprise, `<shortcode>_admin`.
- **Guest collaborator**: a managed user role for people such as contractors, with narrower access to internal repositories.
- **Provisioning**: creating, updating and removing accounts from the IdP, usually through SCIM.
