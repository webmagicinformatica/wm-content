# Anatomy of an internal developer platform: the planes and the tools in each

Ask five engineers what an internal developer platform (IDP) is and you may get five answers: "it's our portal", "it's Kubernetes", "it's the pipeline". Each answer names one part. An IDP is the whole set of capabilities that lets a developer go from code to a running, observed and secure service without opening a ticket. A reference model helps you see all the parts at once.

## The five planes

A widely used reference model splits an IDP into five **planes**, each a group of related capabilities:

| Plane | What it does | Tools you often see |
|---|---|---|
| Developer control plane | The interfaces developers touch | Backstage, a CLI, Git, Score |
| Integration and delivery plane | Build, store and deliver changes | GitHub Actions, registries, a platform orchestrator, Argo CD, Flux |
| Resource plane | The infrastructure workloads run on | Kubernetes, serverless, databases, queues; Terraform, OpenTofu, Crossplane, Pulumi |
| Monitoring and logging plane | Metrics, logs and traces | OpenTelemetry, Prometheus, Grafana |
| Security plane | Secrets, policy, identity, supply chain | HashiCorp Vault, External Secrets Operator, Kyverno, OPA |

A helpful picture: an IDP is like a car. The driver uses a wheel and pedals (the portal and the CLI), while the engine, brakes and wiring underneath are separate parts built by specialists.

## Developer control plane

This is everything a developer touches directly:

- **A portal** such as Backstage, where they find services, owners and docs, and start new services from templates.
- **A CLI** for people who prefer the terminal.
- **Version control** holding both application code and infrastructure code, so every change is reviewed and recorded.
- **Workload specifications** such as **Score**, a short file that describes what a workload needs (a container, a port, a database) without tying it to one runtime. The platform turns that description into real configuration.

## Integration and delivery plane

This plane turns a commit into a running release:

- **CI pipelines** (for example GitHub Actions) build, test and scan the code.
- **Artifact and image registries** store the built images and packages.
- **A platform orchestrator** reads the workload specification and generates the right configuration for each environment.
- **Continuous delivery with GitOps** tools such as Argo CD or Flux applies the desired state from Git to the clusters and keeps them in sync.

## Resource plane

The resource plane is where workloads actually run and keep their data: compute such as Kubernetes or serverless functions, databases, queues, networks and storage. You create it with **infrastructure as code** (IaC): Terraform, OpenTofu, Crossplane or Pulumi. The platform's job is to offer these as safe, pre-approved building blocks, such as "a PostgreSQL database for a test environment", instead of raw cloud access.

## Monitoring and logging plane

Every service needs metrics, logs and traces. A common open stack uses **OpenTelemetry** to collect signals, **Prometheus** to store metrics and **Grafana** to show dashboards. A good platform goes further and gives each new service a dashboard and SLOs out of the box, so teams start with reliability measured rather than adding it after the first outage.

## Security plane

The security plane keeps the rest safe by default:

- **Secrets**: HashiCorp Vault or the External Secrets Operator, so no password lives in a repository.
- **Policy**: Kyverno or OPA check that workloads meet rules, such as "no containers run as root".
- **Identity**: single sign-on and short-lived credentials for people and pipelines.
- **Supply chain**: signing images and producing software bills of materials (SBOMs) so you know what you ship.

## The platform is the glue

Look at the table again: nearly every box can be filled with an open-source project or a bought product. That is the point. Your platform is **not the tools**; it is the integration between them and the defaults they come with. Buy or adopt the blocks, and spend your own engineering on:

- the wiring between planes (a template that creates a repository, a pipeline, a deployment and a dashboard together);
- the **paths** developers follow;
- sensible defaults for security, observability and cost.

## Worked example

A developer wants a new payments API. In the portal, they pick the "HTTP service" template. It creates a Git repository with a Score file, and a GitHub Actions pipeline that builds and signs an image. Argo CD deploys it to Kubernetes, Crossplane creates a PostgreSQL database, Vault supplies the password, Kyverno checks the manifest, and Grafana shows a ready-made dashboard. The developer touched one plane; the other four did their work underneath.

## Try it

1. Draw five boxes, one per plane.
2. Write the tools your organisation uses today in each box.
3. Circle any box that is empty or that needs a ticket to use.
4. Pick the circled box that slows the most teams; that is a good first platform investment.

## Common mistakes

- Equating the platform with one tool, such as the portal or the cluster.
- Building your own version of a block that a mature open-source project already provides.
- Leaving the security and monitoring planes until after launch.
- Exposing raw cloud consoles instead of safe building blocks.

## Key terms

- **Internal developer platform (IDP)**: the integrated set of capabilities developers use to build and run software.
- **Plane**: a group of related platform capabilities in the reference model.
- **Score**: an open workload specification that describes what a workload needs.
- **Platform orchestrator**: a tool that turns workload specifications into environment-specific configuration.
- **GitOps**: delivering changes by keeping the desired state in Git and syncing it to the runtime.
