# The product feedback loop: turning field work into product

During the Saffron Freight pilot you wrote a table that maps TrackOne's status codes to the words the assistant uses in a reply. In week five, a TrackOne upgrade (change CHG-4471) changed the code format and broke it. At the next Aster AI team meeting, two other FDEs mention that they built almost the same table for two other logistics customers, by hand, and one of them broke the same way. Three engineers solved one problem three times. That is not a coincidence; it is a product feature nobody has built yet.

## You are the company's eyes on real customers

Product managers talk to customers, but you work inside their systems every day. You see which connectors are missing, where the evaluation tools fall short and which workarounds every customer needs. One good fix helps one customer. A **pattern** across engagements, fed back to the product team, helps every customer after that.

That is the product feedback loop:

1. **Customer engagement**: you build and run the pilot.
2. **Field notes**: you record workarounds, friction and surprises as they happen.
3. **Product feedback document**: you write up a pattern with evidence.
4. **Product change**: the product team builds a feature, a connector or a template.
5. **Next engagement**: it starts further ahead, and the loop goes round again.

## Write feedback with evidence

A product team gets many requests. The ones that get built are clear and backed by evidence. Use the same six headings every time:

| Heading | What to write |
|---|---|
| Problem | What goes wrong, in one or two sentences |
| Who has it | Which customers and which users |
| How often | Frequency, with the source of the number |
| Workaround | What you built or did instead, and what it costs to keep |
| Impact | What it cost the customer and your team: hours, incidents, delays |
| Suggested direction | A direction, not a full design; the product team decides |

## A worked example

> **Problem.** Every logistics customer has its own shipment status codes. The assistant needs them mapped to a small set of statuses, and today each FDE hand-builds that mapping in custom code.
>
> **Who has it.** Saffron Freight and two other logistics customers this year (three engagements, three FDEs).
>
> **How often.** Every engagement that reads shipment status. At Saffron, a format change in TrackOne made about half of Monday morning's tickets show "status unknown" until the mapping was fixed.
>
> **Workaround.** A mapping table in each customer's code, plus a custom alert on unknown values.
>
> **Impact.** About two engineering days per engagement to build and test the mapping, and one customer-visible incident.
>
> **Suggested direction.** A configurable status normalisation and mapping step in the connector (case, separators, then mapping), with an "unknown value" alert built in.

Notice what is missing: complaints, blame and adjectives. The product manager, Lena Fischer at Aster AI, can take this straight into planning.

## Patterns or one-offs

Not every request is a product feature. Separate them honestly:

- **One customer's need**: a report in their exact format, a link to their internal wiki. Solve it in the engagement, and note it in case it comes back.
- **A pattern**: the same workaround at several customers. A common rule of thumb is that three customers with the same workaround is a product feature.

When you are not sure, ask other FDEs. A short message ("has anyone else hand-built a status mapping?") often turns one data point into three.

## Turn workarounds into reusable pieces

Even before the product changes, you can stop the next FDE from starting at zero:

- **Connectors**: a tested connector for a common system instead of fresh code each time.
- **Templates**: the scope document, the readout and the handover pack you refined at this customer.
- **Evaluation sets**: a structure for golden sets in a domain, with sample cases and a rubric (never the customer's real data).
- **Playbooks**: a short guide to a type of engagement: "WISMO drafting for logistics customers: what to ask, what breaks, how long it takes".

Share them in the place your team already looks, and tell people they exist. A playbook nobody knows about helps nobody.

## Close the loop

When the product ships the change, tell the customers who asked for it, and update the playbook. Then remove your workaround at the next upgrade. A **fork** (a private copy of product code changed for one customer) that never returns to the product becomes something your company must maintain forever.

## Try it

1. Look back at a project where you built a workaround for a missing feature in a tool or library.
2. Write a feedback note with the six headings: problem, who has it, how often, workaround, impact, suggested direction.
3. Decide whether it is a one-off or a pattern, and write one sentence on why.
4. If the tool is open source, check whether an issue already exists before you file one.
5. Nothing was created outside your notes, so there is nothing to clean up.

## Common mistakes

- **Feedback as complaints.** "The connector is terrible" gives the product team nothing to act on.
- **Forks that never return.** Custom copies of product code pile up and break at each upgrade.
- **Lessons kept in private notes.** The next FDE repeats your two days of work.
- **Treating every request as a pattern.** One customer's wish is not a roadmap.

## Key terms

- **Product feedback loop**: the cycle from field work to product change and back to the next engagement.
- **Field notes**: short records of workarounds, friction and surprises written during an engagement.
- **Pattern**: the same need or workaround appearing at several customers.
- **Playbook**: a reusable guide for a type of engagement.
- **Fork**: a separate copy of code changed for one customer, outside the main product.
