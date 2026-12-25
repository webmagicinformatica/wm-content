# Self-service infrastructure: Terraform modules, Crossplane compositions and platform orchestrators

A developer needs a PostgreSQL database for a new service. Today they open a ticket, wait four days, answer three questions about subnets and backups, and get a database configured slightly differently from every other one. Self-service infrastructure replaces that ticket with a request the platform fulfils in minutes, with security, backups and tags already right.

## The goal

The goal is simple to state: a developer asks for **"a PostgreSQL database for my service"** and gets a compliant one in minutes, without a ticket. Think of ordering from a menu instead of entering the kitchen: the chef decides how to cook it safely, and you choose the dish and a few options.

There are three common ways to build that menu.

## Option 1: infrastructure as code modules

A **module** is a reusable, versioned piece of Terraform or OpenTofu code with safe defaults built in: encryption on, backups on, private networking, standard tags. Developers don't write the database code; they call the module with a few inputs.

```hcl
module "orders_db" {
  source  = "app.terraform.io/my-org/postgres/aws"
  version = "~> 2.0"

  name   = "orders-db"
  size   = "small"
  team   = "team-orders"
}
```

A portal template or a pull request adds this block, and a pipeline or a service such as HCP Terraform or Spacelift runs the plan and apply. Modules are familiar to most infrastructure engineers and work for almost any cloud resource. The limits: they run outside the cluster, only when a pipeline runs, so drift between runs is not corrected automatically.

## Option 2: Crossplane compositions

**Crossplane** is a CNCF graduated project that turns Kubernetes into a **control plane for cloud resources**. It has three main pieces:

- **Providers** talk to cloud APIs and manage individual resources, such as a database instance, a subnet group or a firewall rule.
- A **CompositeResourceDefinition (XRD)** defines your own simple API, for example a `PostgreSQLInstance` with just `size`, `region` and `backups`.
- A **Composition** implements that API by creating all the real resources behind it, today usually as a pipeline of composition functions.

A developer then asks for a database with a short YAML object:

```yaml
apiVersion: platform.example.com/v1alpha1
kind: PostgreSQLInstance
metadata:
  name: orders-db
  namespace: team-orders
spec:
  size: small
  region: eu-west
  backups: true
```

Crossplane **continuously reconciles** it, like GitOps: if someone changes the database by hand, Crossplane puts it back. Because it is a Kubernetes object, the same RBAC, policy tools and GitOps sync that manage applications also manage infrastructure.

## Option 3: platform orchestrators and workload specs

A **platform orchestrator** works one level higher. Instead of asking for a database directly, the developer describes what the workload needs, often in a **Score** file:

```yaml
apiVersion: score.dev/v1b1
metadata:
  name: orders
containers:
  main:
    image: registry.example.com/orders:1.0.0
resources:
  db:
    type: postgres
```

The orchestrator reads it and produces the right infrastructure and configuration **for each environment**: perhaps a small shared database in development and a dedicated, replicated one in production. Tools in this space include Humanitec, Kratix and kro (Kube Resource Orchestrator).

## Comparing the three

| | IaC modules | Crossplane | Orchestrator |
|---|---|---|---|
| Developer writes | Module call | A claim of your API | A workload spec |
| Runs | In a pipeline | In a cluster, continuously | Per deployment and environment |
| Strength | Familiar, broad | Reconciled, Kubernetes-native | Environment-aware |
| Watch out for | Drift between runs | Learning curve, cluster to run | Another layer to own |

Many platforms combine them, for example Crossplane or an orchestrator calling existing modules.

## The abstraction trade-off

Every option hides details. Decide carefully what to hide and what to expose:

- **Hide** what developers don't need: subnets, parameter groups, encryption keys.
- **Expose** what they must control: size, region, backup retention, maybe a high-availability switch.
- **Version the API** like any other API. Adding a field is safe; removing or renaming one needs a new version and a migration path.

## Where it plugs in

Self-service usually starts in one of three places: a **portal template**, a **Git pull request**, or a **GitOps sync** of a claim or spec. Before anything is created, run **policy checks** (allowed regions, sizes, tags) and show a **cost estimate**, so the developer sees the impact in the request itself.

## Try it

1. List the five infrastructure requests your teams ticket most often.
2. For the most common one, write down the three to five options a developer really needs to choose.
3. Sketch the request as a module call, a Crossplane claim and a Score resource.
4. Pick the form that fits the tools your organisation already runs.

## Common mistakes

- Exposing every cloud option, which recreates the cloud console.
- Hiding options teams genuinely need, which sends them back to tickets.
- Changing the API without versioning it.
- Creating resources with no policy check, cost estimate or owner tag.

## Key terms

- **Module**: a reusable, versioned piece of Terraform or OpenTofu code.
- **Crossplane provider**: a component that manages one cloud's resources through its API.
- **XRD**: a CompositeResourceDefinition, which defines a custom infrastructure API.
- **Composition**: the implementation that turns a request into real resources.
- **Platform orchestrator**: a tool that turns workload specs into per-environment infrastructure and configuration.
