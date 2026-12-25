# What SRE is: reliability as a feature, embracing risk and capping toil

Your team ships a new feature every week. Then a bad release takes the site down for an hour, and the operations team asks for a release freeze. The developers push back: the freeze will cost them a month of work. Both sides are right, and both sides are arguing about feelings. Site reliability engineering (SRE) turns that argument into a number both sides agree on.

## Where SRE came from

SRE started at Google in the early 2000s. Ben Treynor Sloss, who founded the first team, described it as what happens when you ask a software engineer to design an operations function. Instead of a team that runs servers by hand, you get engineers who treat operations as a software problem: they measure, automate and design for failure.

Google later wrote the practice down in two books that are free to read online: *Site Reliability Engineering* (2016) and *The Site Reliability Workbook* (2018). Most of what the industry calls SRE today comes from them.

## Reliability is a feature, but not at 100%

For most users, reliability is the most important feature a service has. If it doesn't work, nothing else matters. But aiming for 100% is a mistake, for two reasons:

- **Users can't tell the difference.** A user on home Wi-Fi and a mobile phone already sees far more failures from their own connection than from a service that is up 99.99% of the time.
- **Every extra nine is expensive.** Going from 99.9% to 99.99% usually means more redundancy, slower and more careful releases, and more people on call. You pay for it in speed and money.

So SRE asks a different question: how reliable does this service need to be for its users to be happy?

## Embracing risk with error budgets

The answer to that question is a **service level objective (SLO)**: a target such as "99.9% of requests succeed over 30 days". Whatever the target leaves over is the **error budget**: the amount of unreliability you are allowed.

The error budget changes the conversation between developers and operations:

| Situation | What the team does |
|---|---|
| Plenty of budget left | Ship features, run experiments, take sensible risks |
| Budget running low | Slow down risky changes and fix what is burning it |
| Budget spent | Pause feature releases and put reliability work first |

Nobody argues about whether a release is "too risky" any more. The data decides, and the rules were agreed in advance.

## Toil, and why SRE caps it

**Toil** is the kind of operational work that is manual, repetitive, automatable, tactical, has no lasting value, and grows as the service grows: twice the traffic often means twice the manual fixes. Restarting a stuck process by hand every night is toil. Designing the fix so it never gets stuck is not.

Google caps operational work, including toil and on-call, at about **50% of an SRE's time**. The other half goes to engineering work that makes the service better and reduces future toil. If toil keeps growing past the cap, that is a signal to automate, fix the service, or give the operational load back to the developers.

## What SREs actually do

The core practices are:

- **SLOs and error budgets** to agree how reliable a service must be.
- **Monitoring and alerting on symptoms** that users feel, not on every internal metric.
- **Sustainable on-call** with clear rotations and limits on how many pages one person handles.
- **Blameless postmortems** that learn from incidents without punishing people.
- **Release engineering** so changes roll out gradually and can be rolled back.
- **Capacity planning** so growth and launches don't surprise you.
- **Simplicity**, because simple systems fail less and are easier to fix.

## How SRE teams are organised

There is no single shape. Common ones are:

- **Embedded SREs** who sit inside a product team.
- **A central SRE team** that runs the most critical services.
- **A consulting model** where SREs advise many teams and build shared tools.
- **"You build it, you run it"** teams who use SRE practices themselves, often supported by a platform team.

In the Google model, SRE support is not unconditional. If a service keeps blowing its error budget or creates too much toil, the SRE team can **hand the pager back** to the developers until the service is healthier.

## SRE and DevOps

DevOps is a culture and a set of goals: break down the wall between development and operations, ship small changes often, and share responsibility for production. SRE is one concrete way to do that, with specific practices and numbers. Google's short version is "class SRE implements DevOps": DevOps is the interface, SRE is one implementation.

## Try it

1. Pick a service you use or run, such as a website or an internal tool.
2. Write one sentence that describes what its users need from it ("pages load and checkout works").
3. Guess its current reliability, then pick a target below 100% that users would accept.
4. Work out what the target allows: 99.9% over 30 days is about 43 minutes of full outage.

## Common mistakes

- Setting a 100% target, or one so high that no release is ever safe.
- Treating SRE as a new name for the operations team, with no engineering time.
- Measuring toil by feel instead of tracking it.
- Using the error budget as a punishment instead of a shared decision rule.

## Key terms

- **SRE**: site reliability engineering, an engineering approach to running production services.
- **SLO**: service level objective, a reliability target for a service.
- **Error budget**: the unreliability an SLO allows, spent on change and risk.
- **Toil**: manual, repetitive, automatable operational work that grows with the service.
