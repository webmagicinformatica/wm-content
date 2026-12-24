# How each cloud organises resources: AWS accounts, Azure subscriptions and resource groups, Google Cloud projects

A company starts with one cloud account. A year later it holds the developers' experiments, the test systems and the live website, all mixed together. Nobody knows which team caused last month's bill, and a developer with access to experiments can also delete the live database. A **resource hierarchy** prevents this mess, and each cloud has its own version.

## Why a hierarchy

A hierarchy gives you places to:

- **separate** teams and environments, such as development, test and production;
- **send bills** to the right team or project;
- **apply access and rules once**, high up, so they flow down to many resources.

Without a hierarchy, every rule has to be set again on every resource, and sooner or later one is missed.

Think of a company's filing cabinets: drawers per department, folders per project, and a rule written on the drawer applies to every folder inside.

## AWS

- **AWS account**: every resource lives in an account. The account is the main boundary for billing and security; by default, nothing in one account can reach another.
- **AWS Organizations** groups many accounts under a **management account**, which handles consolidated billing.
- **Organizational units (OUs)** group accounts inside an organization, for example one OU for production accounts and one for development.
- **Service control policies (SCPs)** attached to the organization or an OU set the maximum permissions for every account below them.
- **Tags** are key-value labels on resources, such as `team=web` or `env=prod`, used for cost reports and automation.

## Microsoft Azure

- **Microsoft Entra tenant**: the identity directory for the organization, at the top.
- **Management groups**: optional groups of subscriptions, which can be nested.
- **Subscriptions**: the billing and access boundary. Costs are reported per subscription.
- **Resource groups**: lifecycle containers inside a subscription. Every resource belongs to exactly one resource group, and deleting the group deletes everything in it.
- **Resources**: the virtual machines, databases and so on.
- **Azure Policy** assignments and **role assignments** (Azure RBAC) made at any level are inherited by everything below. **Tags** label resources.

## Google Cloud

- **Organization node**: the top, tied to a Google Workspace or Cloud Identity domain.
- **Folders**: optional groups, which can be nested, for departments or environments.
- **Projects**: every resource belongs to exactly one project. A project is linked to a **billing account**, which pays for it.
- **Resources** sit inside projects.
- **IAM policies** and **organization policies** set at the organization, a folder or a project are inherited downwards. **Labels** are key-value pairs on resources.

## The same pattern three times

| Level | AWS | Microsoft Azure | Google Cloud |
|---|---|---|---|
| Top node for the company | Organization (management account) | Microsoft Entra tenant, root management group | Organization node |
| Groups for departments or environments | Organizational units | Management groups | Folders |
| Working container | AWS account | Subscription, then resource group | Project |
| Rules that flow down | Service control policies | Azure Policy, role assignments | Organization policies, IAM policies |
| Labels on resources | Tags | Tags | Labels |

A top node, groups, a working container, then resources. Once you see this pattern, the three clouds look much more alike.

## A worked example

A small company has three environments: dev, test and prod.

- **AWS**: an organization with two OUs, Non-production (holding a dev account and a test account) and Production (holding a prod account). An SCP on the Production OU blocks the use of regions the company doesn't operate in.
- **Azure**: under the tenant, a management group for the company with two child groups, Non-production and Production. Each environment gets its own subscription, and each application gets resource groups inside it. A policy on the Production management group requires a cost-centre tag.
- **Google Cloud**: under the organization node, folders called Non-production and Production. Each environment gets its own project, each linked to the company's billing account. An organization policy on the Production folder restricts where resources can be created.

In all three, developers get broad access to dev and read-only access to prod, granted once at the right level.

## Try it

1. If you have an account on any of the three clouds, open its console.
2. On AWS, find your account ID in the account menu. On Azure, open **Subscriptions** and then **Resource groups**. On Google Cloud, open the project picker at the top.
3. Note which container your practice resources live in, and where the billing link is shown.
4. Nothing was created, so there is nothing to clean up.

## Common mistakes

- Putting development and production in the same account, subscription or project.
- Granting access on individual resources instead of once at a higher level.
- Forgetting that rules set high up flow down, and being surprised when something is blocked.
- Thinking an Azure resource group is a billing boundary. The subscription is.
- Skipping tags or labels, then being unable to tell who spent what.

## Key terms

- **AWS account**: the AWS container for resources and the main billing and security boundary.
- **Organizational unit (OU)**: a group of AWS accounts in AWS Organizations.
- **Service control policy (SCP)**: a rule that limits what accounts under it can do.
- **Subscription**: the Azure billing and access boundary.
- **Resource group**: an Azure lifecycle container; deleting it deletes its contents.
- **Management group**: a group of Azure subscriptions for applying policy and access.
- **Project**: the Google Cloud container every resource belongs to, linked to a billing account.
- **Folder**: a Google Cloud grouping of projects.
- **Tag or label**: a key-value pair on a resource for cost and organisation.
