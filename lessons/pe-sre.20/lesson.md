# Platform teams and Team Topologies: the thinnest viable platform and interaction modes

A product team wants to ship a small feature. Before it can, the developers must learn Kubernetes networking, write Terraform for a new queue, set up dashboards and pass a security review. The feature takes an afternoon; everything around it takes a month. The team is not slow; it is overloaded. Team Topologies, a model by Matthew Skelton and Manuel Pais, gives you a way to shape teams so that this load goes down.

## Four team types

Team Topologies describes four fundamental types of team:

| Team type | Purpose |
|---|---|
| **Stream-aligned** | Delivers value to users along one stream of work, such as a product or a customer journey. Most teams should be this type. |
| **Platform** | Provides internal services that stream-aligned teams use to deliver on their own. |
| **Enabling** | Coaches other teams and spreads skills, such as testing or observability, then moves on. |
| **Complicated-subsystem** | Owns a part that needs deep specialist knowledge, such as a video codec or a pricing engine. |

The other three types exist to help stream-aligned teams deliver faster and more safely.

## The platform team's purpose

The platform team's job is to **reduce the cognitive load** of stream-aligned teams. Cognitive load is the amount of mental effort a team must spend to do its work. A team that must also be experts in clusters, networking, pipelines and security has little attention left for its users.

A good platform takes that load away. A helpful picture is a city's water utility: you don't phone them to fill a glass, you turn the tap.

## Three interaction modes

Team Topologies also describes how teams work together:

- **Collaboration**: two teams work closely for a limited time to discover something new, such as how a new kind of service should be deployed. High bandwidth, but expensive, so keep it short.
- **X-as-a-Service**: one team consumes what another provides with little interaction, through a clear interface such as a self-service portal or an API.
- **Facilitating**: one team helps another learn, which is the usual mode for enabling teams.

Platform capabilities usually start in collaboration with an early-adopter team, then **move toward X-as-a-Service** once the interface is stable. If a capability still needs a meeting every time someone uses it, it is not finished.

## The thinnest viable platform

The **thinnest viable platform** is the smallest platform that actually reduces load. For a small company, that might be:

1. A wiki page of conventions: how to name things, which base image to use, how to deploy.
2. A few templates for the most common service.
3. A shared pipeline.

That may be enough. Add components, such as a portal or an orchestrator, **only when they remove real toil** that many teams feel. A platform grows from a wiki page into a portal step by step, guided by demand, not by a list of tools to install.

## Staffing a platform team

A platform team needs a mix of skills:

- **Product thinking**: discovery, roadmap and adoption.
- **Software engineering**: the platform is software and needs tests, reviews and releases.
- **Infrastructure and SRE**: clusters, networking, reliability and on-call.
- **Developer experience**: documentation, onboarding and clear interfaces.

Its size should grow with the **number of teams it serves**, not with the number of tools it runs.

## Anti-patterns

Watch for these common failures:

- **Built in isolation**: a year of building with no users, then a launch nobody wants.
- **A ticket queue**: the platform team does tasks by hand on request, so it becomes the bottleneck it was meant to remove.
- **Mandated adoption without value**: teams forced onto a platform that slows them down will find workarounds.
- **Recreating the cloud console**: wrapping every cloud option in a portal adds a layer without removing any load.

## Worked example

A company has eight stream-aligned teams, each running its own pipelines and clusters. The platform team starts with a conventions page and one service template, built in collaboration with two teams. After a few months the template and pipeline are stable, so the team publishes them as self-service, X-as-a-Service, and stops attending each new service's setup meeting. An enabling team spends a few weeks with each product team to teach observability, then moves on. Only when several teams ask for a catalog of services does the platform add a portal.

## Try it

1. List the teams in your organisation and label each with one of the four types.
2. For each pair of teams that work together, write the interaction mode they use today.
3. Mark any platform capability that still needs a ticket or a meeting to use.
4. Pick one and describe what it would take to make it X-as-a-Service.

## Common mistakes

- Treating the platform team as the operations team under a new name.
- Staying in collaboration mode forever instead of moving to X-as-a-Service.
- Building a large platform before a thin one has proved its value.
- Growing the team with the number of tools instead of the number of teams served.

## Key terms

- **Team Topologies**: a model of team types and interaction modes by Matthew Skelton and Manuel Pais.
- **Stream-aligned team**: a team that delivers value to users along one stream of work.
- **Cognitive load**: the mental effort a team must spend to do its work.
- **X-as-a-Service**: an interaction mode where one team consumes another's capability with little interaction.
- **Thinnest viable platform**: the smallest platform that reduces load for the teams that use it.
