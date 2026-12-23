# Azure landing zones: platform and application landing zones

Imagine every team that wants Azure gets a fresh subscription and does whatever it likes. One team opens databases to the internet, another builds its own VPN, a third deploys to a region the lawyers have never approved. An **Azure landing zone** is the answer: an environment prepared before workloads arrive, so every workload lands somewhere secure, connected and governed.

## What a landing zone is

A **landing zone** is a subscription, or a set of subscriptions, already configured with identity, networking, policy, security and management. Workload teams deploy into it and inherit the guardrails. The **Azure landing zone architecture** is Microsoft's reference design for this, part of the Ready methodology of the Cloud Adoption Framework.

There are two kinds:

- **Platform landing zones** run shared services that many workloads use. Typical platform subscriptions are **Identity** (for example domain controllers if needed), **Management** (Log Analytics, automation, monitoring) and **Connectivity** (the hub network, firewalls, VPN and ExpressRoute gateways, DNS).
- **Application landing zones** host workloads. Each workload, or each environment of a workload, usually gets its own subscription.

## The reference management group hierarchy

The architecture organises subscriptions under management groups so that policies and access apply at the right level:

```text
Tenant root group
└── Intermediate root (for example "Contoso")
    ├── Platform
    │   ├── Identity
    │   ├── Management
    │   └── Connectivity
    ├── Landing zones
    │   ├── Corp     (internal workloads, connected to the hub)
    │   └── Online   (internet-facing workloads)
    ├── Sandbox        (experiments, relaxed policies, no corporate connectivity)
    └── Decommissioned (subscriptions being closed)
```

Policies assigned at **Landing zones** apply to every workload; policies at **Corp** add rules for internal workloads, for example "no public IP addresses".

## The eight design areas

The architecture asks you to decide eight design areas:

1. Azure billing and Microsoft Entra tenant
2. Identity and access management
3. Resource organization (management groups, subscriptions, naming, tags)
4. Network topology and connectivity
5. Security
6. Management (monitoring, backup, patching)
7. Governance (Azure Policy, cost)
8. Platform automation and DevOps

## How to deploy it

- The **Azure landing zone accelerator** in the Azure portal deploys the reference architecture with guided choices.
- **Bicep** and **Terraform** modules deploy the same design as code, which suits teams that manage the platform through pipelines.
- Start with what you need and grow, but keep the hierarchy from the start: moving many subscriptions and policies later is harder than adding a subscription now.

## Subscription vending

**Subscription vending** is the process of creating new application landing zones on request, from a template: a new subscription placed in the right management group, with its budget, its role assignments, its network peering to the hub and its policies already in place. Teams get a ready subscription in minutes instead of filing tickets for weeks.

## Worked example

An insurer has a central IT team and twenty product teams. The central team deploys platform landing zones: a Connectivity subscription with a hub network and Azure Firewall, a Management subscription with a Log Analytics workspace, and an Identity subscription. When the claims team needs Azure, subscription vending creates `sub-claims-prod` under **Corp**, peers it to the hub, assigns the team Contributor and adds a budget. The policies at **Landing zones** and **Corp** apply automatically: allowed regions, required tags, no public IP addresses, diagnostic settings sent to the central workspace.

## Try it

1. Open the Azure landing zone documentation in the Cloud Adoption Framework on Microsoft Learn.
2. Sketch the reference management group hierarchy for an organisation you know.
3. Place three workloads in it: one internal, one internet-facing and one experiment.
4. For each, write one policy that its management group would apply.

## Exam tips

- Shared services (hub network, firewall, central logging) belong in **platform** landing zones; workloads belong in **application** landing zones.
- Internet-facing workloads go under **Online**, internal ones under **Corp**, experiments under **Sandbox**.
- "Give teams compliant subscriptions quickly" points to subscription vending.

## Key terms

- **Landing zone:** a prepared environment that workloads are deployed into.
- **Platform landing zone:** a subscription that runs shared services.
- **Application landing zone:** a subscription that hosts a workload.
- **Subscription vending:** creating landing zone subscriptions on request from a template.
