# Stakeholders, change management and team readiness

A design can be technically right and still fail. The finance director was never convinced, the operations team learned about the new platform a week before go-live, and nobody knew who could approve a change to the network. Most cloud programmes that stall do so for people reasons, not technical ones. An architect leads the people side too: who must agree, how decisions are made, how the team gets ready, and how the change is made to stick.

## Stakeholder management

Start with a **stakeholder map**. List everyone affected, then place each person or group on two axes: **influence** (how much they can shape the outcome) and **interest** (how much they care).

| | Low interest | High interest |
|---|---|---|
| **High influence** | Keep satisfied: short, outcome-focused updates | Manage closely: involve in key decisions |
| **Low influence** | Monitor: general updates | Keep informed: regular, detailed updates |

- **Tailor the message.** A finance lead wants cost and risk; an operations lead wants on-call load and tooling; developers want speed and fewer tickets.
- **Influence through data.** Bring numbers people trust: current costs, incident history, lead times, a pilot's results. Data turns opinions into a shared view.
- **Facilitate, don't dictate.** Run workshops where people state their concerns and help shape options. People support what they helped build.

## Decision-making that sticks

Unclear decision rights cause slow, repeated arguments. Make them explicit:

- **RACI**: for each decision or task, who is **Responsible** (does the work), **Accountable** (owns the outcome; one person), **Consulted** (gives input before) and **Informed** (told after).
- **Architecture review board**: a small group that reviews significant designs against agreed standards, so important choices get a consistent check.
- **Architecture decision records (ADRs)**: a short document per decision with the context, the options, the choice and its consequences. Records stop old debates from restarting and help new team members understand why things are the way they are.

## Change management

A move to the cloud changes jobs, tools and habits. Teams typically pass through a **change curve**: early uncertainty, a dip in confidence and productivity, then recovery and better results. Good change management makes the dip shorter and shallower.

1. **Communicate why**: the business reason, what changes for each group and what does not.
2. **Train**: before people need the skills, not after.
3. **Pilot**: start with a willing team and a workload that is useful but low risk.
4. **Celebrate early wins**: share the pilot's results widely; they are the best argument.
5. **Handle resistance**: listen to it. Resistance often points to a real gap, such as missing training or an unclear role.

## Team assessment and skills readiness

- **Skills gap analysis**: list the skills the target design needs (networking, security, infrastructure as code, Kubernetes, data), rate the team against them and see where the gaps are.
- **Training paths**: role-based learning, hands-on labs and Google Cloud certifications give people a structured route.
- **Cloud centre of excellence (CCoE)**: a small cross-functional team that sets standards, builds shared foundations and templates, and coaches other teams. It should enable teams, not become a new bottleneck.

## Customer success management

Success means people use the solution and it delivers what was promised. Agree **success criteria** at the start (for example, adoption by named teams, lead time, cost per transaction), track **adoption**, and hold **regular reviews** with stakeholders to compare results with the criteria and agree next steps.

## Business continuity as a business process

Disaster recovery is technology; **business continuity** is the process around it. Define **roles** (who declares an incident, who decides on failover, who speaks to customers), prepare **communications** (templates, channels, contact lists) and run **exercises**, from tabletop walkthroughs to real failover tests, so people know their part before a real event.

## Worked example: a vehicle manufacturer

A vehicle manufacturer wants its engineers to work with cloud data platforms, and business and technical teams to communicate better.

- The stakeholder map puts the operations director and the chief financial officer in "manage closely".
- A skills gap analysis shows strong on-premises skills but little cloud networking and data engineering.
- A small CCoE builds the landing zone and runs role-based training paths toward certifications.
- A pilot with one data team produces a visible early win, which is presented to both business and technical leaders in their own terms.
- RACI and decision records make clear who approves designs, and quarterly reviews check adoption against the success criteria.

## Try it

You can see who really holds decision power in a project today, which is a useful input to a RACI.

1. In Cloud Shell, list who holds the Owner role on a test project:
   `gcloud projects get-iam-policy PROJECT_ID --flatten="bindings[].members" --filter="bindings.role=roles/owner" --format="value(bindings.members)"`
2. Repeat with `roles/editor`.
3. Compare the list with who *should* be accountable. Note any gaps in a short decision record.
4. Nothing was created, so there is nothing to clean up.

## Exam tips

- Questions on adoption problems usually want a people answer: training, a pilot, communication or a CCoE, not a new product.
- "Accountable" in RACI is one person; several can be Responsible.
- Influence high-influence, low-interest stakeholders with short, outcome-focused updates backed by data.
- Business continuity includes roles, communications and exercises, not only replicated infrastructure.

## Key terms

- **Stakeholder map:** a grid of people by influence and interest.
- **RACI:** Responsible, Accountable, Consulted, Informed.
- **Architecture decision record:** a short record of one decision and why it was made.
- **Change curve:** the dip and recovery people go through during a change.
- **Cloud centre of excellence:** a team that sets standards and enables others.
