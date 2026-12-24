# Identity and access on three clouds: AWS IAM, Microsoft Entra ID with Azure RBAC, and Google Cloud IAM

A new developer joins a team and needs to deploy to the test environment. A quick fix is to give her administrator access to everything. It works, until someone's laptop is stolen or a script runs in the wrong place. Every cloud gives you a better way, and they all answer the same question.

## The same question everywhere

Every access decision answers: **who** can do **what** on **which resource**?

- **Who**: a **principal**, such as a person, a group or a piece of software.
- **What**: **actions** (such as "start a virtual machine") or **roles** that bundle many actions.
- **Which resource**: one resource, or a **scope** that contains many, such as a project or a subscription.

Think of a hotel key card: it opens only the doors you were given, and it stops working when you check out.

## AWS

- **AWS IAM** (Identity and Access Management) has **users**, **groups**, **roles** and **policies**.
- **Policies** are JSON documents that allow or deny actions on resources. You attach them to users, groups or roles.
- A **role** is an identity with permissions but no permanent password or keys; people and services **assume** it and get temporary credentials.
- **AWS IAM Identity Center** is the recommended way for people to sign in, with single sign-on across many AWS accounts.
- In practice, people sign in through Identity Center and software uses roles, so few permanent IAM users are needed.
- The **root user** is created with the account and can do everything. Protect it with MFA, and don't use it for daily work.

A small example policy that allows reading objects from one bucket:

```json
{
  "Version": "2012-10-17",
  "Statement": [{
    "Effect": "Allow",
    "Action": "s3:GetObject",
    "Resource": "arn:aws:s3:::example-reports/*"
  }]
}
```

## Microsoft Azure

- **Microsoft Entra ID** (formerly Azure Active Directory) holds users, groups and applications for the organization.
- **Azure role-based access control (Azure RBAC)** grants access by assigning a **role** to a principal at a **scope**.
- Common built-in roles: **Reader** (view only), **Contributor** (create and manage resources, but not grant access) and **Owner** (everything, including granting access).
- Scopes: **management group**, **subscription**, **resource group** or a single **resource**. An assignment at a higher scope is inherited below it.

## Google Cloud

- **Principals** include Google accounts, Google groups, **service accounts** and **federated identities** from another identity provider.
- You grant **roles** in **IAM policies** on the organization, a folder, a project or a single resource; policies are inherited downwards.
- **Basic roles** (Owner, Editor, Viewer) are very broad. Prefer **predefined roles** for a specific service, such as a role that can only view storage objects.

| | AWS | Microsoft Azure | Google Cloud |
|---|---|---|---|
| Who | IAM users, groups, roles; Identity Center users | Entra ID users, groups, applications | Google accounts, groups, service accounts |
| What | Policies with actions | Roles such as Reader, Contributor, Owner | Predefined roles (avoid basic roles) |
| Where | Resources in an account | Management group, subscription, resource group, resource | Organization, folder, project, resource |

## Identities for software

Applications need access too, such as a web app that reads from storage. The old habit was to create a **long-lived access key** and paste it into a configuration file. Keys like that leak in code, logs and backups. Instead, attach an identity to the workload:

- **IAM roles** for AWS services, such as a role attached to an EC2 instance or a Lambda function.
- **Managed identities** on Azure.
- **Service accounts** attached to resources on Google Cloud.

The platform hands the workload short-lived credentials automatically, and there is no secret for you to store.

## Safe habits on every cloud

- **MFA for everyone**, especially administrators.
- **Grant to groups, not individuals**, so joining and leaving a team is one change.
- **Least privilege**: the smallest role at the smallest scope that does the job.
- **Separate admin accounts** from daily accounts.
- **Review and remove** unused access regularly.

## A worked example

The new developer, done properly:

- **AWS**: she signs in through IAM Identity Center and gets a permission set allowing deployments in the test account only.
- **Azure**: her group gets the Contributor role on the test resource group, and Reader on production.
- **Google Cloud**: her group gets a predefined deployment role on the test project, and a viewer role on production.

Her application runs with a role, managed identity or service account, with no keys in its code. If her laptop is stolen, the damage is limited to what her group can do in test.

## Try it

1. Open the IAM or access control page of a cloud console where you have a practice account.
2. Find who has access, and at which level or scope.
3. Look for anyone with an owner or administrator role who doesn't need it.
4. Nothing was changed, so there is nothing to clean up.

## Common mistakes

- Using the AWS root user, or any owner account, for daily work.
- Giving broad roles such as Owner or Editor "to save time".
- Storing access keys in code or configuration files.
- Granting access to individuals and forgetting to remove it when they leave.

## Key terms

- **Principal**: a user, group or piece of software that can be granted access.
- **Role**: a named set of permissions.
- **Policy**: a document that grants permissions.
- **Scope**: the level where access is granted and inherited.
- **Managed identity or service account**: an identity for software with no stored secret.
- **Least privilege**: only the access needed, nothing more.
