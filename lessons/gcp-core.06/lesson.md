# Identities in Google Cloud: Google accounts, Cloud Identity, groups, service accounts and Workforce Identity Federation

A company of 200 people starts using Google Cloud. Someone grants roles to each engineer's personal Gmail address, one by one. Six months later nobody knows who has access, leavers still do, and the auditors are asking questions. The fix starts before any role is granted: deciding which kinds of identity to use.

## Principals: who can get access

In IAM, the "who" is a **principal**. Google Cloud knows these kinds:

| Principal | Example | Use it for |
|---|---|---|
| Google account | `priya@example.com` | One person |
| Google group | `cloud-admins@example.com` | A team of people |
| Service account | `app@my-project.iam.gserviceaccount.com` | A workload, such as an app or a VM |
| Google Workspace or Cloud Identity domain | `example.com` | Everyone in a company domain |
| Federated identities | a user or group from an external identity provider | People or workloads that sign in elsewhere |
| `allAuthenticatedUsers`, `allUsers` | any signed-in Google account; anyone at all | Public data only, with great care |

## Cloud Identity and Google Workspace

A company's user accounts and groups are managed in **Cloud Identity** or **Google Workspace**. Cloud Identity is the identity part on its own, in a Free and a Premium edition; Google Workspace adds Gmail, Docs and the other apps. When a company verifies its domain in either of them, Google Cloud creates the **organization** resource for that domain, the top of the resource hierarchy.

You don't need Google Workspace to have an organization: Cloud Identity on its own gives you a **standalone organization** with managed accounts.

Most companies already keep users in another directory, such as Active Directory or Microsoft Entra ID. You don't retype them:

- **Google Cloud Directory Sync (GCDS)** copies users and groups from Active Directory or another LDAP directory into Cloud Identity on a schedule.
- **Automatic user provisioning** from Microsoft Entra ID or another identity provider creates and updates users and groups for you.
- **Single sign-on (SSO)** lets Cloud Identity trust the company's identity provider through SAML or OIDC, so people sign in with their company password and multi-factor authentication. Google never sees the password.

## Groups first

The single most useful habit: **grant roles to groups, not to individual users.** You grant a role once to `network-admins@example.com`; joining and leaving the team becomes a group membership change in the directory, which HR processes already handle. Access reviews look at a handful of groups instead of hundreds of users.

## Workforce Identity Federation

Some companies don't want to create Google accounts for their staff at all. **Workforce Identity Federation** lets people from an external identity provider (for example Microsoft Entra ID or Okta) use the Google Cloud console and the `gcloud` CLI directly. You create a **workforce identity pool** at the organization level, connect it to the provider with OIDC or SAML, and then grant roles to principal identifiers such as:

```text
principalSet://iam.googleapis.com/locations/global/workforcePools/corp-pool/group/cloud-admins
```

Nothing is synced; the provider stays the source of truth, and its groups are used directly. Some products don't support federated users yet, so check the documentation's list.

## Identities for workloads

Code doesn't sign in like a person. Workloads use:

- **Service accounts** for code running on Google Cloud, attached to a VM, Cloud Run service or GKE workload;
- **Workload Identity Federation** for code running outside Google Cloud, such as a CI pipeline or another cloud, which exchanges its own token for short-lived Google credentials;
- **Agent Identity** for AI agents, a newer principal type for agents running on Google Cloud.

Note the similar names: *Workforce* Identity Federation is for people; *Workload* Identity Federation is for code.

## Worked example: a small company's setup

Asha's shop, with domain `example.com`, sets up:

1. Cloud Identity Free, verifying `example.com`. The organization `example.com` appears in Google Cloud.
2. Groups: `gcp-org-admins@`, `gcp-billing-admins@`, `gcp-developers@`, `gcp-viewers@`.
3. Single sign-on with the company's existing identity provider, with multi-factor authentication.
4. IAM roles granted only to those groups; one service account per application.

## Try it

1. In the console, open **IAM & Admin > IAM** for your project and look at the **Principals** column: which principal kinds do you see?
2. Find the service accounts listed there; some are Google-managed service agents.
3. If you have a Google Workspace or Cloud Identity admin account, open the Admin console and look at **Directory > Groups**.
4. Nothing was created, so there is nothing to clean up.

## Exam tips

- "Manage access for a team" means grant roles to a Google group, not to each user.
- Syncing users from Active Directory points to Google Cloud Directory Sync; signing in with company credentials points to SSO with SAML or OIDC.
- People from an external identity provider without Google accounts: Workforce Identity Federation. Code outside Google Cloud: Workload Identity Federation.
- An organization is created by Cloud Identity or Google Workspace for a verified domain; Cloud Identity alone gives a standalone organization.

## Key terms

- **Principal**: an identity that can be granted access.
- **Google group**: a collection of accounts that receives roles as one principal.
- **Cloud Identity**: Google's identity service for managing users and groups.
- **Google Cloud Directory Sync**: a tool that copies users and groups from an LDAP directory.
- **Single sign-on**: signing in through the company's identity provider.
- **Workforce Identity Federation**: lets people from an external identity provider use Google Cloud without Google accounts.
