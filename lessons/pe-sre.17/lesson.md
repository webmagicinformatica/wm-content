# Platform as a product: users, discovery, roadmap and the platform product manager

A platform team spends a year building a shiny internal portal. On launch day, almost nobody uses it. The developers already have scripts that work, and the new portal asks them to learn a different way of doing the same thing. The team built what it thought developers needed, not what they actually needed. Running a platform as a product is how you avoid that outcome.

## Developers are customers who can choose

Your users are the developers in your own company, and they have options. If the platform is harder than doing the job themselves, they will go around it: a copied pipeline, a hand-made cluster, a cloud account created on a credit card. So adoption is the real test of a platform, not the number of features it has.

A useful way to picture it: a platform team is a small software company whose customers sit in the same building and can still choose a competitor.

## Discovery: find the real problems

Before you build anything, learn how work actually flows today.

- **Interview developers** from several teams. Ask what slowed them down last week, not what tools they want.
- **Shadow a new hire's first deployment.** Watch every step from laptop to production and note where they get stuck.
- **Map the developer journey** from idea to production: create a service, get an environment, build, test, deploy, observe.
- **Count waits and handoffs.** Mark each step where someone waits for a ticket, an approval or another team. Those waiting steps are usually where the biggest wins hide.

A journey map with the waiting steps marked in red is often the most persuasive document a platform team ever produces.

## The platform product manager

Someone has to own the "what" and the "why". The platform product manager:

- owns the **problem list**: the pains found in discovery, ranked by how many teams they hurt and how much;
- owns the **roadmap**: which problems get solved, in what order;
- owns **adoption**: whether teams use what was built, and why not if they don't;
- **says no** to one-off requests that serve a single team and don't help many.

In a small organisation this may be a part-time role for a senior engineer. What matters is that somebody does it on purpose.

## Start small, with the biggest shared pain

Pick the pain that hurts the most teams. It is often one of these:

| Common pain | A thin first slice |
|---|---|
| Waiting for environments | A self-service way to get a standard test environment |
| Slow or risky deployment | One shared pipeline for the most common type of service |
| Slow onboarding | A starter template and a single "getting started" page |

Ship a **thin slice** to two or three **early-adopter teams**, learn from them, and iterate. A roadmap of three small slices that each solve a real problem beats one large release a year away.

## Treat it like a product

A product is more than code. Give the platform what any good product has:

- **Documentation** that answers the common questions without a meeting.
- **Onboarding** for new teams, ideally self-service.
- **Release notes** so users know what changed.
- **Support channels** with a clear way to ask for help and report problems.
- **Deprecation policies** that give teams notice and a migration path before something is removed.
- **An SLO for the platform itself**: if the deployment pipeline is down, every team is blocked, so measure and protect it like any other critical service.

## Optional by default

Make the platform optional by default and let it win on value. Make it mandatory only where risk demands it, for example security baselines and compliance requirements. A platform that people must use but don't want to use quickly gathers workarounds.

## Where you are: the CNCF maturity model

The CNCF Platform Engineering Maturity Model describes four levels (provisional, operational, scalable and optimizing) across five aspects:

- **Investment**: how people and money are allocated to the platform.
- **Adoption**: how and why teams come to use it.
- **Interfaces**: how users interact with it, from tickets to self-service.
- **Operations**: how the platform is run and supported over time.
- **Measurement**: how you collect feedback and prove value.

Use it to choose your next step in each aspect, not as a score to report upward. Most organisations sit at different levels in different aspects.

## Try it

1. Pick one common task in your organisation, such as shipping a new service to production.
2. List every step, who does it, and how long each one waits.
3. Mark the waiting steps and handoffs in red.
4. Choose the single red step that affects the most teams and write a one-sentence thin slice that would remove it.

## Common mistakes

- Building for a year before any team uses the platform.
- Asking developers which tools they want instead of what slows them down.
- Accepting every one-off request until the roadmap disappears.
- Mandating adoption instead of earning it.
- Running the platform without documentation, support or an SLO of its own.

## Key terms

- **Platform as a product**: running an internal platform with users, discovery, a roadmap and measured adoption.
- **Developer journey map**: the steps from idea to production, with waits and handoffs marked.
- **Platform product manager**: the person who owns the problem list, roadmap and adoption.
- **Thin slice**: the smallest useful piece of a capability, shipped to real users early.
- **CNCF Platform Engineering Maturity Model**: a model of four levels across five aspects of platform engineering.
