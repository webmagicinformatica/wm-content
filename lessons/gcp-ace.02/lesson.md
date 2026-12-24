# Cloud Identity administration: users, groups, directory sync and standalone organizations

A company of 300 people wants to start using Google Cloud. Its staff already sign in to Microsoft Entra ID every morning, and the cloud team wants every engineer to get the right access on day one, and lose it on the day they leave. Before anyone can be granted an IAM role, Google Cloud needs to know who these people are. That is the job of Cloud Identity, or of a standalone organization when a company has no directory set up yet.

## Cloud Identity in one picture

**Cloud Identity** is Google's identity service: user accounts, groups, sign-in policies and device management, without Gmail, Docs or the other Google Workspace apps. It comes as Cloud Identity Free and Cloud Identity Premium (extra security and device features). A Google Workspace subscription includes the same identity features, so a company that already uses Workspace already has them.

You sign up with a domain you own, for example `example.com`, and prove you own it by adding a TXT record to its DNS. The first user becomes the **super administrator** of the account.

## How the organization appears

The **organization resource** is the root of the Google Cloud resource hierarchy. For a Cloud Identity or Workspace account it is created automatically, the first time someone from the verified domain uses Google Cloud, for example by creating a project. The super administrator can then grant the **Organization Administrator** role (`roles/resourcemanager.organizationAdmin`), ideally to a group such as `gcp-organization-admins@example.com`.

The console's **Google Cloud setup** checklist walks through the rest in order: identities and admin groups, the resource hierarchy, billing, networking, centralised logging and security settings.

## Users and groups: by hand and automatically

In the **Admin console** (admin.google.com) you can add users one by one or upload a CSV file, create groups, and add members. Grant IAM roles to **groups**, not to individuals: when someone joins or leaves a team, you change the group, and their cloud access follows.

For a company that already has a directory, manual work doesn't scale. The automated options are:

| Option | Source | How it works |
|---|---|---|
| **Google Cloud Directory Sync (GCDS)** | Active Directory or another LDAP server | A free tool that runs on a server in your network and does a one-way sync of users and groups into Cloud Identity |
| **Automatic provisioning (SCIM)** | An identity provider such as Microsoft Entra ID or Okta | The identity provider creates, updates and suspends users in Cloud Identity, usually alongside SAML single sign-on |
| **APIs** | Your own scripts | The Admin SDK Directory API and the Cloud Identity Groups API manage users, groups and memberships in code |

With single sign-on, users still sign in with their company password at the identity provider; Cloud Identity holds a matching account so IAM has someone to grant roles to.

## Standalone organizations

Not every new customer has Cloud Identity or a domain. A **standalone organization** is an organization resource that needs neither. Google Cloud creates it automatically for new free-trial customers when they first accept the terms, and makes that user its **Organization Owner** and **Organization Administrator**.

- Organization Owners are managed on the **Organization details** page, outside IAM. Owners can invite other owners by email, and the invitee has 30 days to accept.
- With Workforce Identity Federation set up, you can invite federated users by their `principal://` identifier (this also needs Essential Contacts set up).
- At least one owner must always be an active Google Account, and service accounts can't be owners.
- Later, a Cloud Identity super administrator with a verified domain can find and **claim** standalone organizations created by users of that domain. Claiming is permanent.

## Worked example: a 300-person company

1. Sign up for Cloud Identity Free with `example.com` and verify the domain with a TXT record.
2. Create two super administrators, both with strong 2-Step Verification, and use them only for identity administration.
3. Connect Microsoft Entra ID with SAML single sign-on and automatic provisioning, so staff accounts are created and suspended automatically.
4. Create groups such as `gcp-organization-admins`, `gcp-billing-admins` and `gcp-developers`.
5. Run Google Cloud setup, grant Organization Administrator to the admin group, and grant project roles to the developer group.

## Try it

1. Open **IAM & Admin > Settings** (or **Manage resources**) and check whether your account has an organization above your project.
2. If it does, open the organization's **IAM** page and note who holds Organization Administrator.
3. Open **Google Cloud setup** from the console menu and read the checklist steps without changing anything.
4. Nothing to clean up: these steps only read settings.

## Exam tips

- Need staff identities for Google Cloud without the Workspace apps: Cloud Identity Free.
- Keep users and groups in sync with Active Directory: Google Cloud Directory Sync (one-way, from your directory to Google).
- Grant IAM roles to groups; manage membership in the directory.
- The organization resource is created automatically; you don't create it with `gcloud`.
- Standalone organizations need no Cloud Identity; their owners are managed outside IAM.

## Key terms

- **Cloud Identity**: Google's identity service for users, groups and sign-in, without the Workspace apps.
- **Super administrator**: the most powerful Cloud Identity or Workspace admin; use sparingly.
- **Google Cloud Directory Sync (GCDS)**: a tool that syncs users and groups from Active Directory or LDAP.
- **Standalone organization**: an organization resource with no Cloud Identity or domain, owned by Organization Owners.
- **Organization Administrator**: the IAM role that manages IAM policies on the organization.
