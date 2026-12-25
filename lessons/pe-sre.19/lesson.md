# Golden paths and paved roads: opinionated defaults with an exit

A developer needs a new service. Without help, they copy an old repository, delete what they don't need, guess at the pipeline, forget the dashboard and skip the security scan because nobody told them about it. Two weeks later the service is in production, slightly different from every other service. A golden path replaces that guesswork with one well-supported way to do the job.

## What a golden path is

A **golden path** (Spotify's term) or **paved road** (Netflix's term) is a supported, opinionated and documented way to build and run one type of software. "Supported" means a platform team maintains it. "Opinionated" means it makes choices for you: one language version, one pipeline, one deployment method. "Documented" means a developer can follow it without asking anyone.

Think of a well-lit, signposted road through a park. You may still walk through the field, but you bring your own torch.

## What a golden path contains

The heart of most golden paths is a **template for a new service**. One click or one command creates everything already wired together:

| Part | Why it is there |
|---|---|
| Repository with starter code | A working "hello" service in the agreed language and framework |
| CI pipeline | Build, test, scan and publish an image from the first commit |
| Dockerfile | A small, secure base image chosen by the platform team |
| Deployment manifests | Kubernetes or serverless configuration with sensible defaults |
| SLOs, dashboards and alerts | Reliability is measured from day one |
| Runbook stub | A place to write how to operate the service |
| Catalog entry | Owner, system and links registered in the portal |

The developer's first commit already deploys to a test environment and shows up on a dashboard.

## Defaults that carry policy

A golden path is also the easiest way to enforce standards without slowing anyone down. Policy arrives as defaults:

- **Security scanning** and **image signing** run in the pipeline automatically.
- **Resource limits** are set in the manifests.
- **Ownership labels** come from the catalog entry.

So compliance is the default, not a review step at the end. Teams on the path pass most checks without thinking about them.

## Day 2 matters more than day 1

Creating a service takes minutes. Running it takes years. If the path stops at creation, templates rot: six months later, every service made from the template has a different, out-of-date pipeline. A real golden path also covers **day 2**:

- **Upgrades** of base images, language versions and frameworks.
- **Dependency updates**, often through bots that open pull requests.
- **Deprecations**, with notice and a migration guide when a part of the path changes.

Plan how changes to the path reach services that already exist, or the path becomes a one-time starter kit.

## Keep an exit

Some teams will have good reasons to leave the path: an unusual language, a special performance need, a regulated workload. Let them. But when a team steps off the path, it **owns what the path would have given it**: its own pipeline, security scanning, dashboards and upgrades.

This keeps the platform team honest. The path must **win on value**, by being faster and safer than doing it alone, not by being the only allowed option. Where risk truly demands it, such as security baselines, make that one part mandatory for everyone, on or off the path.

## Where to start

1. **Pick the most common workload.** Often a stateless HTTP service.
2. **Measure time to first production deploy** for a new service today, before you build anything.
3. **Build the path** for that one workload and test it with an early-adopter team.
4. **Measure again**, and publish the difference.
5. **Add paths** for the next most common workloads: background workers, data pipelines or AI services.

## Worked example

Today a new HTTP service takes about two weeks to reach production, mostly waiting for a pipeline, a namespace and a security review. The platform team builds a template that creates the repository, pipeline, manifests, dashboard and catalog entry, with scanning and signing built in. The next new service reaches production on its first day. That number, measured before and after, is the platform's best advertisement.

## Try it

1. Choose the type of service your organisation creates most often.
2. List every file and setting a new one needs before it can reach production.
3. Mark which items are copied by hand today.
4. Write down how long the last new service took to reach production; that is your baseline.

## Common mistakes

- Building templates that create a service but never update it.
- Making the path mandatory instead of making it better.
- Starting with a rare, complex workload instead of the most common one.
- Adding security as a review at the end instead of a default in the path.
- Not measuring time to first deploy, so nobody can see the value.

## Key terms

- **Golden path**: a supported, opinionated, documented way to build and run a type of software (Spotify's term).
- **Paved road**: Netflix's name for the same idea.
- **Template**: a starter that creates a new service with everything already wired.
- **Day 2**: everything after creation: upgrades, updates and deprecations.
- **Time to first production deploy**: how long a new service takes to reach production; a key measure of a path.
