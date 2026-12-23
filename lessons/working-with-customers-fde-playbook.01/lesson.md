# What a Forward Deployed Engineer does, and how the role differs from its neighbours

A logistics company buys an AI platform. The contract is signed, the licences are live, and three months later nobody uses it. The product works. What is missing is someone who sat with the support team, learned how tickets really flow, connected the platform to their systems and proved that agents answer faster. That person is a **Forward Deployed Engineer (FDE)**.

## The role in one sentence

An FDE is a software engineer who works directly with a customer to get the product working on that customer's real problem, data and systems, and then brings what they learned back to the product team.

Both halves matter. The first half is delivery: discovery, integration, building and measuring inside someone else's organisation. The second half is feedback: the patterns you see in the field become product features, so the next customer starts further ahead.

A useful picture: a product engineer builds the car; an FDE is the engineer who travels with it to a customer's mountain road and makes it climb.

## Where the role came from

The title grew from Palantir, which called the engineers it placed with customers "forward deployed". The idea spread to AI companies. OpenAI, Anthropic, Cohere and Scale hire for the role today, and others hire FDEs or similar customer-facing engineering roles. The reason is simple: an enterprise AI product creates value only once it is fitted to a customer's workflow. A model that can draft an answer is not the same as a support team that resolves tickets faster. Someone has to close that gap, and that work needs both engineering skill and time with the customer.

## The neighbours, and how the FDE differs

Several roles sit close to the FDE. People moving into the role often mix them up, and so do some job ads.

| Role | Main job | Writes production code? | Works with one customer? |
|---|---|---|---|
| Product software engineer | Builds features used by many customers | Yes | No |
| Solutions or sales engineer | Helps win the deal with demos and architecture | Rarely | Yes, before the sale |
| Consultant | Gives advice, paid for expertise and hours | Sometimes | Yes |
| Customer success | Manages the relationship and renewals after go-live | No | Yes, many accounts |
| **Forward Deployed Engineer** | Gets the product working for one customer and owns the outcome | **Yes** | **Yes** |

Picture two axes: "writes production code" and "works closely with one customer". The product engineer is high on code and low on customer. Customer success is the opposite. The solutions engineer and the consultant sit in between. The FDE sits alone in the top-right corner: high on both.

The last column hides the biggest difference. A consultant can hand over a recommendation and leave. An FDE is judged on whether the customer's metric moved.

## What job ads ask for

Read a few FDE job ads and the same requirements come back almost every time:

- **Direct customer work**: on calls, on site, in the customer's chat channels.
- **Strong coding**: usually Python, often TypeScript.
- **APIs and integrations** with systems the customer already runs.
- **LLM application work**: prompts, retrieval, tools, evaluations.
- **Discovery and scoping**: turning a vague request into a problem you can solve.
- **Clear communication**, including with executives.
- **Feeding lessons back** into the product.

The exact mix varies by company, so read each ad carefully. Some lean towards data engineering, others towards AI applications.

## What is different about the work

- **Ambiguous problems.** Nobody hands you a ticket with acceptance criteria. You find the problem first.
- **Systems you don't own.** You work inside the customer's network, rules and change process.
- **Travel or on-site time** at many companies, though this varies.
- **Outcome over activity.** You are judged on the customer's result, not on tickets closed.

## A worked example: Saffron Freight

Saffron Freight is a fictional Indian logistics company with about 300 support agents. Many tickets ask "where is my shipment?". You are an FDE at Aster AI, a fictional AI platform vendor. Here is how the neighbours would each touch the account:

- The **solutions engineer** gave the demo that helped win the deal.
- The **account executive** owns the price and the contract.
- **You, the FDE**, run discovery, connect the platform to the ticket and tracking systems, build the pilot and measure whether handling time drops.
- The **product engineers** at Aster AI build features that every customer uses, partly from your feedback.
- **Customer success** looks after Saffron Freight once the pilot is in production.

## Who this path suits

These topics are written for working developers and cloud or AI engineers who want to move into FDE, solutions or other customer-facing engineering roles. You do not need sales experience. You do need to enjoy messy problems and talking to the people who have them.

## Try it

1. Write one sentence that describes the FDE role in your own words.
2. Draw the two axes ("writes production code", "works with one customer") on paper and place the five roles.
3. Find one FDE job ad and underline every requirement that matches the list above.
4. Keep the sentence and the sketch. You will compare them with real ads in the job-ads lab.

## Common mistakes

- Treating the FDE as a sales role. FDEs write production code and own delivery.
- Treating it as a consulting role. Advice alone is not the deliverable; a working outcome is.
- Ignoring the feedback half of the job. Lessons that stay in your notes help nobody.
- Assuming every company defines the role the same way. Read the ad and ask.

## Key terms

- **Forward Deployed Engineer (FDE)**: a software engineer embedded with a customer to make the product work on their real problem.
- **Solutions engineer**: a technical role that supports the sale with demos and architecture.
- **Customer success**: the team that manages the relationship after go-live.
- **Outcome**: the change in the customer's business that the work is judged on.
