# Tags: organising Azure resources for cost, ownership and governance

A finance manager asks: "How much did the marketing website cost last month?" The website's resources sit in three resource groups, next to resources for two other projects. Without a way to label them, the answer takes a day of digging. With **tags**, it takes a few clicks.

## What a tag is

A **tag** is a **name-value pair** you attach to an Azure **resource**, **resource group** or **subscription**. For example:

| Name | Value |
|---|---|
| environment | production |
| costcenter | 1234 |
| owner | team-web |
| project | marketing-site |

Tags are **metadata**: they don't change how the resource works. They help you **find, organise and report on** resources.

## What tags are used for

- **Cost reporting**: group or filter **cost analysis** by a tag, such as costcenter or project, to see what each department or project spends.
- **Operations**: know which team **owns** a resource and who to call when it breaks.
- **Security and compliance**: mark data classification, such as confidential or public.
- **Automation**: scripts can act on tags, for example **shutting down** every VM tagged environment=dev at night.
- **Workload organisation**: find every resource that belongs to one application, across resource groups.

## Tags aren't inherited by default

A resource **doesn't automatically get its resource group's or subscription's tags**. If you tag a resource group costcenter=1234, the VMs inside it don't carry that tag. To spread tags, use **Azure Policy**: built-in policies such as **"Inherit a tag from the resource group if missing"** copy the tag onto resources.

## Enforcing tags with Azure Policy

Azure Policy can make tagging consistent:

- **Require a tag**: deny creation of resources that don't have an owner tag.
- **Add a tag** automatically with a default value.
- **Inherit a tag** from the resource group or subscription.

## Applying tags

You can add tags in the **Azure portal** (the Tags pane on any resource), with **Azure CLI** or **Azure PowerShell**, or in **ARM** and **Bicep** templates, so every deployment is tagged from the start. You need write access to the resource (for example the Contributor role) or the **Tag Contributor** role.

## Limits

- Up to **50 tag name-value pairs** per resource, resource group or subscription.
- Not every resource type supports tags.
- Tag names and values are visible to anyone who can read the resource, so **don't put secrets** in tags.

## Designing a tagging strategy

Tags only help if everyone uses the **same names and values**. A team that writes Environment=Prod and another that writes env=production create two reports instead of one. Agree a short list before you start:

- **Keep it small**: four to six required tags cover most needs.
- **Fix the spelling and case** of names and allowed values, and write them down.
- **Choose tags for questions you'll really ask**: who owns it, who pays, which app, which environment.
- **Enforce** the list with Azure Policy, rather than relying on people to remember.
- **Review** tags regularly, and fix resources that drifted.

## A worked example

1. The company agrees on four tags: environment, costcenter, owner and project.
2. An **Azure Policy** assignment requires the owner tag and inherits costcenter from the resource group.
3. Bicep templates add project=marketing-site to every resource they deploy.
4. In **cost analysis**, finance groups by the **project** tag and answers the question in seconds.

## Try it

1. In the Azure portal, open a resource group and select **Tags**.
2. Add **environment** with the value **practice**, and save.
3. Open a resource inside the group and notice it doesn't have the tag: tags aren't inherited by default.

## Exam tips

- A tag is a **name-value pair** on resources, resource groups and subscriptions.
- Tags are **not inherited** by default; use **Azure Policy** to inherit or require them.
- Tags let **cost analysis** group spending by department or project.

## Key terms

- **Tag**: a name-value label on an Azure resource.
- **Metadata**: data that describes other data.
