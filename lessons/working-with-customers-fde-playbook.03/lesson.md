# The FDE mindset: owning outcomes on someone else's turf

On a Thursday afternoon, a team lead at your customer asks: "Can the assistant also check refund status? It should only take you a day." You could say yes and look helpful. You could also build it quietly as a special version just for them. Both choices feel kind in the moment, and both can damage the engagement later. How you answer says more about you as an FDE than any line of code.

Four habits separate FDEs that customers trust from those they merely tolerate.

## Habit 1: own the outcome, not the output

**Output** is what you produce: a retrieval pipeline, a prompt, an integration. **Outcome** is what changes for the customer: tickets resolved faster, fewer errors, happier agents.

The customer does not care that you shipped a RAG pipeline. They care whether their agents answer "where is my shipment?" faster. So:

- Start each week by asking which metric moved, not which tasks closed.
- Build what moves the metric, even when something else is more interesting.
- When the outcome is at risk, say so early, even if your output is on time.

| Output (activity) | Outcome (result) |
|---|---|
| "We connected the tracking API." | "Agents no longer open a second system for status." |
| "We generated 4,000 drafts." | "Median handling time fell for status tickets." |
| "We tuned the prompt." | "Draft accuracy on the customer's own cases went up." |

## Habit 2: serve two parties well

You work for two parties at once. The **customer**: your job is to make them successful. Your **own company**: you protect the product, the relationship and the margin.

Most of the time these point the same way. Sometimes they don't. A customer may want a one-off feature that would mean a private copy of the product, called a fork, that your company must maintain forever. When that happens:

- Say it openly, to both sides. Don't quietly build the fork.
- Explain the cost: a fork drifts from the product and stops getting improvements.
- Offer options: a configuration, a thin extension on top of the product, or a request to your product team.

Being open about the conflict is not disloyal to either side. Hiding it is.

## Habit 3: write everything down

Memory is not a contract. Write down:

- **Decisions**: what was decided, by whom, and why.
- **Assumptions**: what you are relying on ("read access to the ticket system by day 5").
- **Agreements**: who agreed to what, and when.
- **Learnings**: what surprised you and what you would do differently.

A short email after a meeting, "Here is what we agreed; please correct me if I got anything wrong", prevents most later arguments. It also makes handover possible.

## Habit 4: be honest about limits

Optimism feels supportive, but it fails at the worst moment. Saying "not yet" or "not with this approach" early, with a reason and an alternative, builds more trust than a confident yes that turns into a late no.

A good shape for an honest answer:

1. What you can do.
2. What you can't, and why.
3. What you suggest instead.

## Be a good guest

You work in the customer's environment, not yours. That means:

- Follow their **change process**, even when it is slow.
- Follow their **security rules**: approved tools only, no customer data on personal devices or in personal AI tools.
- Respect their **working hours** and their people's time.
- **Leave things cleaner** than you found them: remove test accounts, delete temporary files, document what you changed.

A shortcut that breaks something in production costs far more trust than it saves in time.

## Worked example: the refund request

Back to Thursday. You are an FDE at Aster AI, working with Saffron Freight, a fictional Indian logistics company. Kunal Shah, a team lead, asks for refund-status checks. Here is a reply that uses all four habits:

```text
Thanks, Kunal. Refund status is a real pain point, so I've added it to our
request log.

It isn't in the current pilot scope, which covers shipment-status tickets only.
Adding it would need access to the billing system and a new security review,
so it would likely push the week-6 readout.

Options:
1. Keep it for phase two, after the readout.
2. Swap it in for something already planned (Meera would need to agree).
3. I raise it with Aster's product team, since other customers have asked too.

I'll bring this to Monday's check-in with Meera so we decide together.
```

It is honest about the cost, written down, focused on the agreed outcome, and it doesn't build a one-off fork.

## Try it

1. Write down three things you shipped recently.
2. For each, write the outcome it changed, if any.
3. Rewrite one "yes, I'll do it" reply from your own work using the three-part honest answer above.

## Common mistakes

- **Saying yes to every request.** It feels helpful and destroys the timeline.
- **Going quiet when something breaks.** Silence makes the customer imagine the worst.
- **Building what is technically interesting** instead of what moves the metric.
- **Quiet forks** of the product for one customer.

## Key terms

- **Outcome**: the change in the customer's business the work is judged on.
- **Output**: the things you build or produce.
- **Fork**: a separate copy of the product changed for one customer.
- **Change process**: the customer's rules for how and when systems may be changed.
