# Cloud Billing: billing accounts, linking projects and billing roles

A developer creates a project, tries to start a virtual machine and gets an error: billing is not enabled. Another team finds their project stopped working overnight because someone unlinked it from the company's billing account. Both problems come from the same place: how projects, billing accounts and billing roles fit together.

## Billing accounts pay for projects

A **Cloud Billing account** is how Google Cloud charges you. It pays for the usage of the projects linked to it.

- One billing account can pay for **many projects**.
- A project is linked to **at most one** billing account at a time.
- A project with **no billing account** can only use free services. Paid services won't start, and resources that need billing stop.

A billing account is not the same as a project or an organization. It is its own resource, with its own IAM policy. In a company it usually sits under the organization, but the link between a project and a billing account is separate from where the project sits in the folder tree.

## Kinds of billing accounts

- **Self-serve (online)** accounts are charged automatically to a card or bank account. Most individuals and smaller companies use these.
- **Invoiced (offline)** accounts receive monthly invoices and pay by bank transfer. Larger companies can apply for this.
- The **payments profile** holds the legal name, address and payment methods. It is shared with other Google services you pay for, and it is managed in the Google payments center.
- Resellers use **subaccounts** to group the usage of each customer under their own billing account.

New customers can usually start with a **Free Trial** billing account with promotional credits. When the trial ends, you upgrade to a paid account to keep using paid services. If you don't, resources stop and may be deleted after a grace period, so check the current free trial terms.

## Billing roles

Billing access is controlled with IAM roles on the billing account and on the project.

| Role | Granted on | Lets you |
|---|---|---|
| Billing Account Administrator | Billing account | Manage everything: payment methods, users, links, budgets |
| Billing Account User | Billing account | Link projects to this billing account |
| Billing Account Viewer | Billing account | See costs and transactions |
| Billing Account Costs Manager | Billing account | View costs, manage budgets and exports, without payment details |
| Project Billing Manager | Project | Link or unlink this project's billing |
| Billing Account Creator | Organization | Create new billing accounts |

To **link a project** you need two things: permission to use the billing account (Billing Account User or Administrator) and permission to change the project's billing (Project Billing Manager or Owner on the project). Splitting these lets finance teams control who may charge the account, while project owners control their own project.

## Worked example: link and check a project

```bash
# Billing accounts you can see
gcloud billing accounts list

# Link a project to a billing account (the ID looks like 0X0X0X-0X0X0X-0X0X0X)
gcloud billing projects link my-project --billing-account=0X0X0X-0X0X0X-0X0X0X

# Check the link
gcloud billing projects describe my-project
```

The `describe` output shows `billingEnabled: true` and the billing account's name. To stop a project from charging the account, run `gcloud billing projects unlink my-project`. Be careful: unlinking stops paid services in that project.

In the console, the same tasks are under **Billing > Account management** (projects linked to an account) and **Billing > My projects** (which account each project uses).

## Good practice

- Keep the number of people with Billing Account Administrator small.
- Give finance staff Billing Account Viewer or Costs Manager, not project roles.
- Give team leads Billing Account User so they can link new projects, and nothing more.
- Use separate billing accounts only when you need separate invoices or payment methods; otherwise one account with labels and reports is simpler.

## Try it

1. In the console, open **Billing > My projects** and find which billing account pays for your practice project.
2. In Cloud Shell, run `gcloud billing accounts list` and `gcloud billing projects describe PROJECT_ID`.
3. Open **Billing > Account management** for your billing account and look at the **Permissions** panel to see who holds billing roles.
4. Nothing was created, so there is nothing to clean up.

## Exam tips

- Linking a project needs Billing Account User on the billing account and Project Billing Manager (or Owner) on the project.
- A project has at most one billing account; a billing account can pay for many projects.
- Billing Account Viewer sees costs but cannot link projects or change payment methods.
- A project whose billing is disabled can't run paid resources: "resources suddenly stopped" scenarios often come from an unlinked or disabled billing account.

## Key terms

- **Cloud Billing account**: the resource that pays for linked projects.
- **Payments profile**: legal and payment details, shared across Google services.
- **Self-serve and invoiced accounts**: paid automatically or by monthly invoice.
- **Billing Account User**: the role that allows linking projects to a billing account.
- **Project Billing Manager**: the role that allows changing a project's billing link.
