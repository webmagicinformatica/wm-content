# Measuring a platform: adoption, satisfaction, developer experience and the SPACE framework

At budget time, the head of engineering asks the platform team a simple question: "Is the platform working?" The team lists what it built: forty templates, a portal, three new pipelines. The answer doesn't land, because nobody asked how much was built. They asked whether developers are better off. To answer that, you need to measure the right things.

## Outcomes, not output

**Output** is what the platform team produces: templates, plugins, features. **Outcomes** are what changes for developers and the business: services shipped faster, fewer failures, less waiting. Forty templates mean little if nobody uses them. Time to first deploy and the number of teams onboarded mean a lot.

Judge a new road by how many people choose it and how quickly they get home, not by how many kilometres of asphalt were laid.

## Three groups of measures

A useful platform scorecard has three groups of tiles.

### Adoption

Adoption shows whether developers choose the platform:

- **Share of services on golden paths**, for example created from a template and deployed through the standard pipeline.
- **Active users of the portal**, weekly or monthly.
- **Self-service requests versus tickets**: the share of infrastructure requests fulfilled without a human.

### Speed and quality outcomes

Outcomes show whether the platform makes delivery better:

- **Onboarding time**: how long a new developer takes to ship their first change.
- **Time to first production deploy** for a new service.
- **Lead time and change fail rate for platform users versus others**: if services on the golden path deliver faster and fail less, that is strong evidence of value. Compare groups carefully, because teams that adopt early may already be stronger.

### Developer experience

Numbers from systems miss how work feels. Add **short, regular surveys**, for example every quarter, with a few questions:

- **Satisfaction** with the platform.
- **Ease**: how easy it is to do common tasks.
- **Perceived productivity**: does the platform help you get work done?
- A **net promoter style** question: how likely are you to recommend the platform to a colleague?

Developer experience research describes **three dimensions** worth asking about:

| Dimension | Question it asks | Example measure |
|---|---|---|
| **Feedback loops** | How fast do I learn whether my change works? | CI time, time to a review |
| **Cognitive load** | How much must I know to get work done? | Survey: "I understand how to deploy my service" |
| **Flow state** | Can I focus without interruption? | Survey: hours of focus time per week |

## The SPACE framework

The **SPACE framework**, by Nicole Forsgren and colleagues, reminds you that productivity has several dimensions:

| Letter | Dimension | Example platform measure |
|---|---|---|
| **S** | Satisfaction and well-being | Platform satisfaction score |
| **P** | Performance | Change fail rate of services on the golden path |
| **A** | Activity | Deployments per week through the platform |
| **C** | Communication and collaboration | Time from a support question to an answer |
| **E** | Efficiency and flow | Time a change waits between steps |

The key rule: **use several dimensions together, never one number**. Activity alone rewards busy work; satisfaction alone can hide slow delivery. A mix of at least three dimensions, from both systems and surveys, gives a balanced picture.

## Close the loop

Measurement only builds trust if people see it change something:

1. **Publish the results**, good and bad, to the developers who gave them.
2. **Show what you changed** because of them: "You told us CI was slow; we added caching and cut the median build time."
3. **Retire features nobody uses.** Low adoption is also a signal: remove what doesn't earn its upkeep.

## Worked example

A platform team builds a scorecard with six tiles: golden path share, portal weekly users, self-service share, time to first deploy, lead time for platform users versus others, and quarterly satisfaction. The survey shows low satisfaction with the docs and slow CI. The team fixes CI caching first, publishes the before-and-after build times, and the next survey's satisfaction score rises. Meanwhile one rarely used plugin is removed, saving maintenance time.

## Try it

1. Write down three outcomes your platform is supposed to improve.
2. For each, choose one measure from systems and one survey question.
3. Map your six measures to SPACE letters; add one if a key dimension is missing.
4. Decide where you will publish the results and how often.

## Common mistakes

- Reporting output (templates, features) instead of outcomes.
- Relying on a single number, such as portal visits.
- Surveying developers and never sharing what changed.
- Comparing platform users with others without allowing for differences between teams.
- Keeping features nobody uses because they were expensive to build.

## Key terms

- **Outcome**: a change in results for users, such as faster delivery.
- **Adoption**: the extent to which teams choose to use the platform.
- **Developer experience (DevEx)**: how developers feel about and perceive their work, shaped by feedback loops, cognitive load and flow state.
- **SPACE framework**: five dimensions of developer productivity: satisfaction and well-being, performance, activity, communication and collaboration, efficiency and flow.
- **Scorecard**: a small set of measures reviewed together.
