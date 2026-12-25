# What platform engineering is: internal developer platforms, cognitive load and self-service

A developer joins your company on Monday. To ship a small change to production, they need a repository, a CI pipeline, a container image, Kubernetes manifests, secrets, a database, dashboards, alerts and a security scan. Each one has its own tool, its own documentation and its own ticket queue. Two weeks later, they deploy their first line of code. Platform engineering exists to make that two days, or two hours.

## The problem: too much for every team to carry

"You build it, you run it" was a good idea. Teams that own their services in production fix them faster and design them better. But cloud native tooling grew fast. Today a team that owns a service may be expected to understand Kubernetes, CI/CD, infrastructure as code, secrets management, observability, policy and supply-chain security, on top of the product itself.

The extra mental effort this takes is called **cognitive load**. When it is too high, teams slow down, copy configuration they don't understand, and make mistakes that cause incidents. Every team also solves the same problems separately, so the organisation pays for the same work many times.

## What platform engineering is

**Platform engineering** is the practice of building and running an **internal developer platform (IDP)** as a product for the organisation's own developers. A dedicated platform team bundles the common capabilities into self-service products that other teams consume.

The CNCF platforms white paper describes a platform as an integrated collection of capabilities, documented and presented for consumption by its users. Those users are developers, and they reach the platform through interfaces such as:

- a **portal** (for example Backstage) where they find services, docs and templates;
- a **CLI** or an **API** they can script;
- **templates** that create a new service with everything wired in;
- **Git**, where a pull request is the way to ask for a change.

## What a platform is not

| It is | It isn't |
|---|---|
| Self-service capabilities that remove waiting | A ticket queue with a new name |
| A product with users, docs and a roadmap | A portal with nothing behind it |
| Optional, winning teams on value | A mandate everyone is forced onto |
| Shared defaults for security and compliance | A gate that reviews every change by hand |

A portal alone is not a platform. If clicking "new database" only opens a ticket, nothing has changed.

## What it is meant to improve

Platform teams aim at outcomes that developers and the business both feel:

- **Faster onboarding** and a shorter **time to first deployment**.
- **Security and compliance by default**: scanning, signing, resource limits and ownership come with the template.
- **Fewer incidents from misconfiguration**, because the paved way is already tested.
- **Less duplicated work**: one good pipeline instead of forty slightly different ones.

## Why it matters now

Platforms are now common. The 2025 DORA report, *State of AI-assisted Software Development*, found that about nine in ten organisations use at least one internal platform. It also found that the quality of that platform strongly shapes how much value teams get from AI coding tools. AI helps developers write code faster, and a good platform is what lets that code reach production safely.

## How it relates to DevOps and SRE

- **DevOps** is the culture and the goal: shared ownership, small changes, fast feedback.
- **SRE** brings reliability practices: SLOs, error budgets, incident response.
- **Platform engineering** builds the paved road that makes both easier for every team.

The platform team uses DevOps practices to build the platform and SRE practices to run it reliably. Its customers are the developers.

## Try it

1. Pick a team you know and list every tool a developer touches between "idea" and "running in production".
2. Mark each step as self-service, a ticket, or "ask someone".
3. Circle the slowest step. That is a good first candidate for a platform capability.

## Common mistakes

- Building a portal first, with no self-service capabilities behind it.
- Making the platform mandatory before it is better than what teams do today.
- Measuring success by the number of tools offered instead of developer outcomes.
- Hiding everything: developers still need control over the things they own.

## Key terms

- **Internal developer platform (IDP)**: the self-service capabilities and interfaces a platform team offers developers.
- **Platform engineering**: building and running an IDP as a product.
- **Cognitive load**: the mental effort a team spends on things other than its own product.
- **Self-service**: getting what you need without waiting for another team.
