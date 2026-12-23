# Prototype to pilot: thin slices and the walking skeleton

It is the start of week 2 of the Saffron Freight pilot. Access to HelpDesk Cloud and TrackOne has arrived, and there are 400 policy and FAQ documents in the shared drive. The tempting plan is to spend three weeks building a perfect retrieval layer over those documents, then a prompt, then a user interface. The better plan is to get one real ticket through the whole system this week, however rough it looks, and grow from there.

## The walking skeleton

A **walking skeleton** is the thinnest version of the system that runs end to end, in the customer's own environment, before any part of it is polished. For the Saffron Freight assistant that means:

1. A WISMO ("where is my shipment?") ticket arrives in HelpDesk Cloud and a webhook reaches your service.
2. Your code calls `get_ticket`, then `get_shipment_status` on TrackOne.
3. The model writes a short draft from the status.
4. `draft_reply` puts the draft into HelpDesk Cloud, where an agent can see it and approve or edit it.

The first version might handle only shipments that are in transit, use a three-line prompt and no retrieval at all. That is fine. What matters is that every connection is real: the webhook, the OAuth token for TrackOne, the draft in the agent's screen. Most surprises in an engagement live in those connections (a proxy, a permission, a field that is sometimes empty), and the skeleton finds them in week 2 instead of week 5. It is also the "one ticket end to end" milestone in the scope.

## Slice by user value, not by layer

There are two ways to plan the build.

| By layer | By user value |
|---|---|
| Week 1-3: retrieval over all 400 documents | Slice 1: in-transit tickets, end to end |
| Week 4: prompts | Slice 2: every WISMO status, with policy snippets |
| Week 5: integration and UI | Slice 3: hard cases and escalation |
| Users see something in week 5 | Users see something in week 2 |

Slicing by layer feels thorough, but nothing is usable until the last layer lands, and by then there is no time left to learn from users. Slicing by value means each slice goes through every layer (ticket, retrieval, draft, agent review) for a small set of cases. One ticket type working end to end beats a perfect retrieval layer with no screen.

A three-slice plan for Saffron Freight:

| Slice | Weeks | Scope | Who sees it |
|---|---|---|---|
| 1. Skeleton | 1-2 | In-transit WISMO tickets, status only, in the test environment | Priya Menon and Kunal Shah |
| 2. All WISMO | 3 | Every status (delivered, delayed, out for delivery, attempted), delay notices and policy snippets from the shared drive | The 40 pilot agents in Pune |
| 3. Hard cases | 4-5 | Split shipments, Hinglish and mixed Hindi-English replies, "should escalate" routing, feedback buttons (Hindi-first queues in Devanagari script wait for their own golden-set check) | The 40 pilot agents |

## Show work in progress every week

Hold a short session every week with the team leads and a few agents such as Sneha, and show the real thing, not slides. Their reactions are data: write them down like any other finding. "Agents skip drafts that don't give the promised delivery date" or "Sneha rewrites every English draft into Hindi" changes what the next slice should do. Waiting for a polished version means hearing these things after the time to act has passed.

## Prototype code is not pilot code

A prototype answers "can this work?". A pilot runs with real users on real tickets. Before the first real agent sees a draft, add:

- **Logging**: a correlation id per ticket, every tool call with inputs and outputs, the draft, and the time taken; no more personal data than you need.
- **Error handling**: if TrackOne times out, show no draft rather than a guess.
- **Access control**: only pilot agents see drafts; service credentials with the narrowest scope, such as `shipments.read`.
- **An off switch**: a feature flag that hides drafts in seconds, so agents fall back to their normal process.
- **An evaluation run** on the golden set before each change goes out.

## Keep customer-specific code thin

Aster AI's product already does retrieval, tool calling and drafts for approval. Saffron's layer should be configuration and small pieces on top: the TrackOne connector, the status mapping, the prompts and the policy documents. If the product is missing something, write it up as product feedback instead of copying the product and changing it. A one-off fork has to be maintained by someone for years, misses every product fix, and breaks on upgrades; that cost lands on both companies.

## Try it

1. Pick a workflow you know (for example, answering one type of email at work).
2. Write the walking skeleton for it as four or five steps from input to a person seeing the output.
3. Split the full idea into three slices, each going through every step for a small set of cases.
4. For slice 2, list what must exist before real users touch it: logging, error handling, access control and an off switch.

## Common mistakes

- Polishing one layer in private for weeks while nobody can use anything.
- Demo-only code that runs on your laptop but can't run in the customer's environment.
- Letting real users near a prototype with no logs and no off switch.
- Forking the product for one customer instead of configuring it and sending feedback.

## Key terms

- **Walking skeleton**: the thinnest end-to-end version of a system, running in the real environment.
- **Vertical slice**: a feature delivered through every layer for a small set of cases.
- **Feature flag**: a setting that turns a feature on or off without a deployment.
- **Fork**: a copy of a product's code changed for one customer, which then drifts from the product.
