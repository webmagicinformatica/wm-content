# Separation of duties and a secure resource hierarchy

An engineer writes a change to a production firewall rule, approves it herself, deploys it, and then deletes the log entry that recorded it. Nothing stopped her, because one account held every permission. Maybe she meant well. An auditor will still fail the control, and an attacker who steals that one account gets everything. **Separation of duties** means no single person or team can both make and approve a risky change, or both use and manage the protection around it.

## Why it matters

Separation of duties limits the damage of one mistake, one bad actor or one stolen credential. It is also a requirement in most compliance frameworks: auditors expect the person who deploys code to be different from the person who approves it, and both to be different from the people who manage encryption keys and audit logs. On Google Cloud you build it with two tools: the **resource hierarchy** (where things live) and **IAM** (who can do what there).

## A hierarchy designed for security

IAM policies are inherited down the tree: organization, folders, projects, resources. So the shape of the tree decides how easily you can grant the right access and nothing more.

- **Folders per environment** (production, non-production) or per business unit. Production access can then be granted, denied or restricted in one place.
- **Separate projects for shared services**: a central **logging** project that receives exported audit logs, a **security** project for security tooling, and a **keys** project that holds Cloud KMS key rings.
- **Workload projects** for each application and environment, so a mistake in one does not reach another.

You don't need to invent this from scratch. Google's **enterprise foundations blueprint** (formerly the security foundations blueprint) and the **landing zone** guidance describe a tested hierarchy, networking, logging and IAM layout, with Terraform you can adapt.

## Granting access the right way

| Practice | Why |
|---|---|
| Grant roles to **groups**, not individuals | Joiners and leavers are handled in the group; policies stay readable |
| Prefer **predefined roles** | Google maintains them as services change |
| Use **custom roles** only when no predefined role fits | You must maintain them yourself |
| Avoid basic roles (Owner, Editor) in production | They are far too broad |

## Keys separated from data

Keep encryption keys in their own project, managed by a different team from the one that owns the data. Cloud KMS roles make the split clear:

- **Cloud KMS Admin** (`roles/cloudkms.admin`) can create, rotate, disable and destroy keys, but **cannot** use them to encrypt or decrypt.
- **Cloud KMS CryptoKey Encrypter/Decrypter** (`roles/cloudkms.cryptoKeyEncrypterDecrypter`) can use a key, but cannot manage it. You grant it to the service agent of the service that stores the data, such as Cloud Storage or BigQuery.

The data team cannot destroy a key, and the key team cannot read the data.

## Emergency and temporary access

Sometimes someone really does need more power. Two patterns handle it:

- **Break-glass accounts**: a small number of highly privileged accounts kept for emergencies, with strong authentication, stored credentials and an alert every time they are used.
- **Privileged Access Manager (PAM)**: just-in-time elevation. An administrator defines an entitlement (which roles, for how long, who may request, who must approve). An engineer requests it with a reason, an approver grants it, and the access expires automatically. Every step is logged.

## Checking that the separation holds

Permissions drift over time. Two tools help you check:

- **Policy Analyzer** (part of Cloud Asset Inventory) answers "who can do what on which resource", including access inherited from folders and groups.
- The **IAM recommender** compares granted roles with permissions actually used and suggests smaller roles or removal.

## Worked example: three teams, three duties

A company sets up an organization with folders for **production**, **non-production** and **common**. The common folder holds a logging project and a keys project.

- The **application team** deploys to production projects through a pipeline. It has no role in the keys or logging projects.
- The **security team** holds Cloud KMS Admin on the keys project. It manages keys but cannot read application data.
- The **audit team** holds read-only roles on the logging project. It can read every audit log but cannot change workloads or delete logs.

Each team holds a different "key" to the system, and none can complete a risky action alone.

```bash
# The keys project lives in the common folder
gcloud projects create example-kms-prod --folder=FOLDER_ID

# The security group manages keys there
gcloud projects add-iam-policy-binding example-kms-prod \
  --member=group:kms-admins@example.com --role=roles/cloudkms.admin
```

## Try it

1. In a project you own, open **IAM & Admin > IAM** and note which principals hold Owner or Editor.
2. Open **Policy Analyzer** (under IAM & Admin or Asset Inventory) and run a query for one principal to see what it can access.
3. List role recommendations: `gcloud recommender recommendations list --recommender=google.iam.policy.Recommender --project=PROJECT_ID --location=global`. New projects may have none yet.
4. Optional, if you have an organization: sketch your folder tree and mark where logging and keys projects would go.
5. Nothing to clean up: you only read settings.

## Exam tips

- "Prevent one person from managing keys and using them" points to separate projects and the split between Cloud KMS Admin and CryptoKey Encrypter/Decrypter.
- Grant roles to groups and use predefined roles; custom roles only when no predefined role fits.
- "Temporary, approved, audited elevation" is Privileged Access Manager, not a permanent role grant.
- Policy Analyzer answers "who has access"; the IAM recommender removes unused permissions.

## Key terms

- **Separation of duties:** splitting risky tasks so no single person can complete them alone.
- **Resource hierarchy:** organization, folders, projects and resources, with inherited IAM policies.
- **Break-glass account:** an emergency account with high privileges, closely monitored.
- **Entitlement:** in PAM, a definition of temporary access that people can request.
