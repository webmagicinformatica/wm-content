# GitHub Enterprise deployment options: GHEC with personal accounts, with EMU, with data residency, and GHES

A bank, a games studio and a government contractor all buy GitHub Enterprise. The games studio wants developers to keep contributing to open source with the accounts they already have. The bank wants every account created and removed by its own identity system. The contractor must keep its code in one country, or on its own servers. They all buy the same product name, but they need different deployments. This page explains the four options and how to choose between them.

## Four ways to run GitHub Enterprise

A useful picture is an office building:

- **Personal accounts** are staff bringing their own badges. The company lets them in, but the badge belongs to the person.
- **Enterprise Managed Users** is the company issuing every badge. It creates them, controls them and takes them back.
- **GitHub Enterprise Server** is building your own office. You control everything, and you also maintain everything.

### GitHub Enterprise Cloud with personal accounts

GitHub Enterprise Cloud (GHEC) is hosted by GitHub on github.com. In the default model, developers use their own github.com personal accounts and join the enterprise's organizations.

- One account can be used for work and for open source.
- The enterprise can put **SAML single sign-on (SSO)** in front of its organizations, on one organization or on the whole enterprise. Members then sign in through the company's identity provider (IdP) before they can reach company resources. The account itself still belongs to the person.
- When someone leaves, you remove their access to your organizations, but their GitHub account continues to exist.

### GitHub Enterprise Cloud with Enterprise Managed Users

With **Enterprise Managed Users (EMU)**, the company's identity provider creates, updates and suspends the accounts, usually through SCIM provisioning. Authentication always goes through the IdP.

- Usernames carry the enterprise's short code as a suffix, for example `mona_octo`.
- Managed users can only work inside the enterprise. They cannot create public content, contribute to repositories outside the enterprise or be invited to other enterprises.
- Leaving the company means the IdP suspends the account, so access ends in one place.

EMU suits companies that need tight control of identities. The cost is open source collaboration: developers need a separate personal account for that.

### GitHub Enterprise Cloud with data residency

With **data residency**, the enterprise lives on its own subdomain of **GHE.com** (for example `octocorp.ghe.com`) and its code and data are stored in a region you choose, such as the EU. Check the current documentation for the list of regions.

- It always uses **Enterprise Managed Users**, so everything above about managed accounts applies.
- Public repositories are not available.
- Some features differ, are unavailable or arrive later than on github.com. Check the current documentation before you commit to a feature.

### GitHub Enterprise Server

**GitHub Enterprise Server (GHES)** is a self-hosted virtual appliance. You run it in your own data centre on VMware ESXi, Microsoft Hyper-V or OpenStack KVM, or in your own cloud account on AWS, Azure or Google Cloud.

- You install it, upgrade it, back it up and scale it yourself.
- It can run with no connection to the internet.
- New features arrive when you install a newer release, not when GitHub ships them.
- Authentication options are configured on the instance, for example built-in accounts, LDAP, SAML or CAS.

## GitHub Connect

**GitHub Connect** links a GitHub Enterprise Server instance to a GitHub Enterprise Cloud enterprise. Each feature is turned on separately. The main ones:

- **License sync**, so a person who uses both Server and Cloud is counted once.
- **Dependabot**, using vulnerability data from the GitHub Advisory Database.
- **Actions from github.com** in workflows on the server.
- **Unified search**, which includes Enterprise Cloud repositories in search results on the server.
- **Unified contributions**, which show anonymized contribution counts from the server on users' Cloud profiles.

## How to decide

Ask the questions in this order:

| Question | If the answer is yes |
|---|---|
| Must the company create and control every account from its IdP? | EMU (on github.com or GHE.com) |
| Must data stay in a specific region on a GitHub-hosted service? | GHEC with data residency |
| Must it run on your own infrastructure, or without internet access? | GHES |
| None of the above, and developers work in open source? | GHEC with personal accounts |

Two more factors weigh on the choice:

- **Operations effort.** GHES needs people to patch, back up and monitor it. The Cloud options do not.
- **Feature availability.** Some features reach Cloud first, and some differ on GHE.com. Check the current documentation for the features you rely on.

There is no in-place switch between personal accounts and EMU, so the choice matters at the start.

## Worked example

A healthcare company has these requirements:

1. Every account must be created and removed by Microsoft Entra ID, its identity provider.
2. Patient-related code must be stored in the EU.
3. The company has no team to run servers.

Requirement 1 points to EMU. Requirement 2 points to data residency. Requirement 3 rules out GHES. The answer is **GitHub Enterprise Cloud with data residency**, which uses EMU on a GHE.com subdomain in the EU region. Before signing, the team checks the documentation for features that differ on GHE.com.

## Try it

1. Open the GitHub Enterprise documentation and find the page that compares the deployment options.
2. For each of the four options, write one sentence on who controls the accounts and where the data lives.
3. Find the list of features that are unavailable or different on GHE.com, and note two.
4. Nothing is created in these steps, so there is nothing to clean up.

## Exam tips

- "The identity provider must create and control every account" means EMU.
- GHEC with data residency on GHE.com always uses Enterprise Managed Users.
- "Must run on our own infrastructure" or "no internet access" means GitHub Enterprise Server.
- GitHub Connect is what gives a Server instance license sync, Dependabot data, actions from github.com and unified search.
- Personal accounts and EMU cannot be converted into each other in place.

## Key terms

- **GHEC**: GitHub Enterprise Cloud, hosted by GitHub.
- **GHES**: GitHub Enterprise Server, a self-hosted appliance.
- **Enterprise Managed Users (EMU)**: accounts created and controlled by the company's identity provider.
- **Data residency**: storing an enterprise's data in a chosen region, on a GHE.com subdomain.
- **Identity provider (IdP)**: the system that manages a company's user identities and sign-ins.
- **GitHub Connect**: the link between a Server instance and an Enterprise Cloud enterprise.
