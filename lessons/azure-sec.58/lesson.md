# Microsoft Security Copilot: workspaces, capacity, roles and permissions

Your organization has just received **Microsoft Security Copilot**. Within a day, a help desk technician asks it about a Sentinel incident, a contractor uploads a spreadsheet of user names, and the monthly capacity is half gone. Before anyone uses it widely, you need to decide **who** can use it, **what** it can see, **where** its data is kept and **how much** capacity it can consume.

## What Security Copilot is

**Microsoft Security Copilot** is a generative AI assistant for security and IT teams. It works in two ways:

- **Standalone**: the Security Copilot portal, with sessions, prompts, promptbooks and agents.
- **Embedded**: inside Microsoft Defender, Microsoft Entra, Microsoft Intune, Microsoft Purview and Azure, in the context of the page you're working on.

It grounds answers in your data through **plugins** (Defender XDR, Sentinel, Entra, Intune, Purview and others) and in threat intelligence.

## Capacity: Security Compute Units

Usage is measured in **Security Compute Units (SCUs)**.

- **Provisioned SCUs**: capacity you buy in Azure, billed **per hour**, that you can change as needed. Creating it needs **Owner or Contributor** on the Azure subscription or resource group and **Security Administrator** or higher in the tenant.
- **Overage SCUs**: optional extra units used only when provisioned capacity runs out, billed per SCU used, up to a limit you set. Without overage, requests stop when capacity is exhausted.
- **Microsoft 365 E5 and E7 inclusion**: eligible tenants get a monthly SCU allowance that scales with licence count, provisioned automatically as a default capacity. Allocations reset monthly and don't roll over. Check the current allowance and terms in the documentation.
- The **usage monitoring dashboard** shows SCU consumption by user, plugin, session and agent.

## Workspaces

A **workspace** is a separate Security Copilot environment, for example per team or per region. Each workspace has its own:

- **Capacity** (a capacity can be used by only one workspace at a time).
- **Data storage location** for prompts, responses and configuration (for example EU or US). It **can't be changed** after creation; to move, create a new workspace.
- **Role assignments** and **owner settings**.

Users who belong to several workspaces **switch** between them in the portal. Use separate workspaces when teams need separate budgets, separate data residency or separate settings.

## Roles

Security Copilot has its own two roles. They are **not** Microsoft Entra roles and give **no access to security data** by themselves.

| Capability | Copilot owner | Copilot contributor |
|---|---|---|
| Create sessions, run promptbooks | Yes | Yes |
| Upload files | Yes | Yes by default (owner can turn off) |
| Add personal custom plugins | Yes | No by default (owner can allow) |
| Publish custom plugins for the tenant, change preinstalled plugin availability | Yes | No |
| Data sharing settings, capacity management, usage dashboard | Yes | No |

- Entra roles such as **Global Administrator**, **Security Administrator**, **Billing Administrator**, **Compliance Administrator** and **Intune Administrator** inherit **Copilot owner** automatically, so there are always owners.
- Contributor access defaults to the **Recommended Microsoft Security roles** group: users who already hold security roles. Older tenants may still have **Everyone**; replace it.
- Assign roles to **role-assignable security groups**, not individuals, and don't hand out Security Administrator just to give Copilot access.

### On-behalf-of access

Security Copilot uses **on-behalf-of authentication**: a plugin reaches data with the **user's own permissions**. A contributor without **Microsoft Sentinel Reader** gets nothing from the Sentinel plugin; a contributor without an Intune role sees no Intune devices. Copilot never goes beyond the access the user already has. Conditional Access can protect access to the Security Copilot app itself.

## Owner settings

- **Data sharing**: whether Microsoft may use data to validate the product or improve models.
- **Plugin settings**: whether contributors may add or publish custom plugins.
- **File uploads**: allow or block uploads, and manage file usage.
- **Usage monitoring** and capacity settings, including overage.

## Auditing

Security Copilot activity is recorded in **Microsoft Purview Audit**, so you can search who prompted what and when, alongside other Microsoft 365 audit records.

## Worked example

Contoso has SOC teams in Europe and the US.

1. They create workspace **SOC-EU** with data storage in the **EU** and workspace **SOC-US** in the **US**, each with its own provisioned capacity and a modest overage limit.
2. Contributor access goes to two role-assignable groups, `sg-copilot-soc-eu` and `sg-copilot-soc-us`; the **Everyone** group is removed.
3. Owners block contributors from publishing tenant-wide custom plugins and turn off file uploads in SOC-US, where policy forbids uploading HR data.
4. A new analyst in SOC-EU asks about a Sentinel incident and gets nothing, because she has no Sentinel role. She is given **Microsoft Sentinel Responder**, and the plugin starts returning data.
5. Each month an owner reviews the usage dashboard and Purview audit records.

## Try it

1. If your tenant has Security Copilot, open **Role assignment** and see who holds owner and contributor.
2. Open **Owner settings** and review data sharing, plugin and file upload options.
3. Open the usage dashboard and note which plugins use the most SCUs.
4. Clean up: revert any setting you changed for the test. Never provision capacity just to explore; it is billed per hour.

## Exam tips

- Capacity is in **SCUs**: provisioned (hourly) plus optional **overage**; Microsoft 365 E5 includes an allowance.
- Each **workspace** has its own capacity, **data storage location** (fixed at creation) and settings.
- **Copilot owner** and **Copilot contributor** are Security Copilot roles, not Entra roles; Security Administrator and Global Administrator inherit owner.
- Data access is **on behalf of the user**: plugins need the user's own roles, such as Microsoft Sentinel Reader.

## Key terms

- **SCU**: Security Compute Unit, the unit of Security Copilot capacity.
- **Workspace**: an isolated Security Copilot environment with its own capacity and data location.
- **On-behalf-of**: Copilot acts with the signed-in user's permissions.
