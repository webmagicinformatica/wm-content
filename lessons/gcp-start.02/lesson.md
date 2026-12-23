# The resource hierarchy: organization, folders, projects, labels and tags

A company starts on Google Cloud with one project. A year later it has eighty: some for production, some for testing, some left over from experiments. Nobody is sure who can change what, which projects hold customer data, or why the monthly bill went up. The fix is not more projects. It is a clear structure above them.

This page explains the Google Cloud resource hierarchy, how policies flow down it, and how labels and tags add the information the hierarchy can't carry.

## The four levels

| Level | What it is | Typical use |
|---|---|---|
| Organization | The root node, linked to your company's Google Workspace or Cloud Identity domain | Company-wide IAM and organization policies |
| Folder | A grouping node; folders can contain folders | Environments, business units or teams |
| Project | The container for resources, APIs, quotas and billing | One application in one environment |
| Resource | A VM, bucket, Cloud Run service, dataset and so on | The things you actually run |

Every resource has one parent; projects sit in folders or directly under the organization.

## How policies inherit

Think of the hierarchy as an office building. Rules set at the front door apply on every floor, unless a floor adds stricter ones.

- **IAM allow policies** are inherited downward. A role granted on a folder applies to every project and resource inside it. The effective access on a resource is the union of its own policy and every policy above it. You can't take away an inherited grant with an allow policy lower down; you would need an **IAM deny policy** or a change at the higher level.
- **Organization policies** set constraints, such as "no external IP addresses on VMs". They are also inherited. Depending on the constraint, an administrator with the right role can set a different policy on a folder or project, either merging with the parent or replacing it.

Grant access as high as it is truly needed and no higher. A role on the organization reaches everything.

## Folder layouts

There is no single correct layout. Three common patterns:

| Layout | Top-level folders | Good when |
|---|---|---|
| Environment-centric | `prod`, `non-prod`, `shared` | Strong separation between production and the rest matters most |
| Application-centric | One folder per application or product | Teams own whole applications end to end |
| Team-centric | One folder per business unit or team | Budgets and access follow the org chart |

Many companies combine them: environments at the top, then teams or applications below.

### Worked example

A retailer runs two applications, `shop` and `payments`, with a platform team that owns networking and logging:

```text
Organization: example.com
├── prod/
│   ├── shop-prod
│   └── payments-prod
├── non-prod/
│   ├── shop-dev
│   └── payments-dev
└── shared/
    ├── network-host
    └── logging
```

An organization policy that blocks external IPs is set on `prod`, so every production project inherits it. Developers get the Editor-level roles they need on `non-prod` only. The platform team gets network administration on `shared`.

## Projects as the unit of isolation

A project is the boundary for several things at once:

- **Billing**: each project links to one billing account, and costs are reported per project.
- **Quotas**: most quotas apply per project, so a noisy test cannot use up production's quota.
- **API enablement**: APIs are turned on per project.
- **IAM and isolation**: a project is the simplest blast-radius boundary.

That is why the common guidance is **one project per application per environment**: `shop-dev` and `shop-prod`, not one `shop` project with everything mixed in.

## Labels and tags

Both are key-value pairs, but they do different jobs.

| | Labels | Tags |
|---|---|---|
| Purpose | Metadata for filtering and cost reporting | Policy: conditional IAM and organization policy |
| Defined | Directly on each resource | Centrally, as tag keys and values on the organization or a project |
| Inheritance | Not inherited | Inherited down the hierarchy |
| Who can set | Anyone who can edit the resource | Needs separate tag permissions |
| Example | `team=checkout`, `env=dev` in the billing export | `environment=production` used in an IAM Condition |

Use **labels** to answer "what does this cost and who owns it?". Use **tags** to answer "what rules apply here?", for example an IAM Condition that grants access only to resources tagged `environment=dev`.

## App Hub and application-centric views

The hierarchy groups resources by where they live. Applications often span several projects. **App Hub** lets you register an application and attach the services and workloads that make it up, even when they sit in different projects, so you can see and manage them together. It also feeds application-centric views in other tools. Setup options have changed over time, so check the current documentation for how to enable it in your organization.

## Try it

1. In the console, open the project picker and select **All** to see your organization, folders and projects. If you use a personal account without an organization, you will see only projects.
2. Open a project you own, go to **IAM & Admin > Settings** and note its ID and number.
3. Add a label to the project: **IAM & Admin > Labels**, key `env`, value `lab`. Save.
4. Sketch a folder layout for a company with three applications and two environments, and decide where an organization policy against external IPs would go.
5. Clean up: remove the `env` label from the project if you don't want it.

## Exam tips

- IAM allow policies only add access as they inherit. To block access that is granted higher up, think IAM deny policies or changing the grant at its source.
- "Separate production from everything else" usually points to an environment-centric folder layout with policies on the `prod` folder.
- Labels are for cost reporting and filtering; tags are for conditional IAM and organization policy. If the scenario says "policy", choose tags.
- One project per application per environment keeps billing, quotas and blast radius separate.

## Key terms

- **Organization node**: the root of the hierarchy, tied to your company's domain.
- **Folder**: a node that groups projects and other folders.
- **Allow policy**: the IAM policy on a resource that grants roles to principals.
- **Organization policy**: a constraint on what can be configured, inherited down the hierarchy.
- **Label**: key-value metadata on a resource, used for filtering and billing.
- **Tag**: a centrally defined key-value pair, inherited, used for conditional policy.
- **App Hub**: a service that groups resources from many projects into applications.
