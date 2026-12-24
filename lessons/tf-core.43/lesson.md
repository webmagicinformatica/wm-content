# HCP Terraform collaboration and governance: teams, variable sets, registry and policy

Once several teams share Terraform, the hard questions are about people, not syntax. Who can apply to production? Which modules are approved? How do you stop a public storage bucket from ever being created, and prove later who changed what? HCP Terraform answers these with a set of **collaboration and governance** features. Some are on every plan, some only on paid plans, so check the current pricing page for the ones you need.

Governance is the building's front desk: badges for who can enter which floor, and a guard who checks every delivery against the rules.

## Teams and permissions

People belong to **teams**, and teams get access at three levels:

- **organization**: settings such as managing policies, VCS connections or all projects;
- **project**: access to every workspace in the project, including ones created later;
- **workspace**: access to one workspace.

Workspace and project access uses roles: **read** (see runs and state metadata), **plan** (start plans, but not apply), **write** (apply), **admin** (change settings and access), and **custom** combinations. A common pattern gives developers plan on production and write on development, and gives a small platform team admin.

## Variable sets

**Variable sets** define variables once and apply them to many workspaces, or to whole projects or the organization. They are the natural home for shared settings, such as a region, and for credentials that many workspaces use. Mark credentials sensitive, so they are write-only in the interface, or better, replace them with dynamic provider credentials.

## Private registry

The **private registry** shares **approved modules and providers** inside the organization. Teams find modules with documentation, versions, inputs and outputs, just like the public registry, but only your organization sees them. **No-code provisioning** goes a step further: people who don't write Terraform can deploy an approved module by filling in its inputs in the interface, and HCP Terraform creates the workspace for them.

## Policy as code

Policies are rules checked against every run's plan, between plan and apply:

- **Sentinel**, HashiCorp's policy language;
- **OPA**, the Open Policy Agent, with policies in Rego;
- **Terraform Policy**, HashiCorp's newer policy framework, which reached general availability with Terraform 1.17. Check the documentation for where and how it runs before relying on it.

Policies are grouped into **policy sets** applied to workspaces or projects. Each policy has an **enforcement level**: some only **warn**, others **block** the run until it is fixed or, where allowed, overridden by someone with permission. Typical rules: no public storage, required tags, allowed instance sizes, approved module sources. Policy sets are **not** available on the Free plan.

## Run tasks and health

**Run tasks** call external tools during a run, for example a security scanner or a cost tool, and can pass or fail the run based on the answer. A task can be attached before the plan, after the plan, before the apply or after the apply.

**Health assessments** run on a schedule in the background:

- **drift detection** runs refresh-only plans and reports when real infrastructure no longer matches state;
- **continuous validation** re-evaluates `check` blocks and conditions, so a certificate about to expire or a service that stops answering shows up without a code change.

Check your plan for availability.

## Audit and compliance

Every run keeps its plan, apply log, author and approvals in the **run history**. Organizations can use **single sign-on** and **audit trails** that record who did what across the organization. Together they answer the compliance question "who changed production, when, and who approved it".

Explorer views give an overview across all workspaces, such as versions in use or failing checks, and change requests let a platform team ask workspace owners for changes such as an upgrade.

## Worked example

A company gives each product team write access to its own project and plan access to production workspaces. A variable set holds the shared region. The platform team publishes a reviewed web module in the private registry and a policy set that blocks public storage and warns on missing tags. A security scanner runs as a run task, and drift detection reports manual changes every day.

## Try it

You need a free HCP Terraform account; some features need a paid plan or trial.

1. Create two teams, `developers` and `platform`, if your plan allows teams.
2. Give `developers` plan access to a project and `platform` admin access.
3. Create a project-scoped variable set with one Terraform variable and one sensitive environment variable.
4. Open the registry section and see what publishing a module from a repository requires.
5. Clean up: delete the variable set and test teams.

## Common mistakes

- Giving everyone write access to every workspace.
- Copying credentials into each workspace instead of a variable set or dynamic credentials.
- Assuming policy sets are available on the Free plan.
- Writing every policy as blocking on day one, so teams learn to override them.
- Publishing modules to the private registry without versions or documentation.

## Key terms

- **Team**: a group of users that receives permissions.
- **Workspace and project roles**: read, plan, write, admin and custom permissions.
- **Private registry**: approved modules and providers for one organization.
- **Policy set**: a group of policies applied to workspaces, with warn or block enforcement.
- **Run task**: an external check called during a run.
