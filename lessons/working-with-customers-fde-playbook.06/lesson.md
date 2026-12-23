# From feature requests to a problem statement

"We want a chatbot for our customers." That was the first sentence Saffron Freight's support VP said to Aster AI. It sounds like a clear requirement. It is not. It is a solution someone has already picked, and it hides the problem you are actually there to solve.

## Solutions arrive first; problems hide behind them

Customers rarely arrive with a problem statement. They arrive with a solution they have seen somewhere: a chatbot, a dashboard, "an AI that reads our emails". Your job is to find the **job behind the request**: what they are trying to get done, and what is in the way.

At Saffron Freight, a fictional Indian logistics company, discovery showed that:

- about 45% of the roughly 60,000 monthly tickets are "where is my shipment?" questions;
- agents look up status in two or three systems for each one;
- the median handling time for those tickets is 9 minutes.

The job behind "a chatbot" is closer to: **reduce the time agents spend finding and explaining shipment status**. A chatbot is one possible answer. An agent-assist tool, a better integration or a proactive tracking message are others.

## Keep three things apart in your notes

Discovery notes get muddled when everything goes in one list. Separate:

| Problem | Constraints | Proposed solutions |
|---|---|---|
| Agents spend about 9 minutes per status ticket | Tracking data needs IT approval | "A chatbot for customers" |
| Status is spread across two or three systems | Security review before any vendor gets data | Agent-assist drafts |
| About 45% of 60,000 monthly tickets are status questions | Replies go out in English and Hindi | Connect tracking data to the ticket screen |

"Peak season is coming" belongs in none of these columns. It is the reason to act now, so it goes in the "why now" line of the problem statement below.

Writing a solution in the "solutions" column is fine. Writing it into the problem is the mistake.

## A problem statement template

Use six short parts. Each one should fit in one or two sentences.

```text
Who is affected:     <the people who feel the problem>
What they're doing:  <the job they are trying to get done>
What gets in the way: <the obstacle, in their words where possible>
How big it is:        <numbers: volume, time, cost, errors>
Why now:              <what makes this worth solving this quarter>
What success looks like: <the measurable change, not the solution>
```

## Worked example: Saffron Freight

The request: "We want a chatbot for our customers."

The problem statement after discovery:

> **Who**: Saffron Freight's support agents in Pune and Coimbatore, about 300 people.
> **What**: answer customers' "where is my shipment?" questions by email and web chat.
> **Obstacle**: to answer, an agent searches for the shipment in two or three systems and copies the status into a reply.
> **Size**: about 45% of roughly 60,000 tickets a month are status questions; median handling time for them is 9 minutes; CSAT is 78%.
> **Why now**: ticket volume rises in peak season, and the team cannot hire fast enough to keep response times steady.
> **Success**: agents answer status tickets faster, with the correct status every time, without lowering customer satisfaction.

Notice what is not there: no chatbot, no model, no RAG. The statement leaves the solution open, so the team can pick the best one later, when scoping.

## Check it with the customer, in writing

Send the statement to your champion with one question: **"Did we get this right?"** It is the cheapest bug fix of the whole engagement. A wrong problem statement found on day three costs an email. Found in week five, it costs the pilot.

```text
Hi Meera,
Here is the problem as we understood it from Tuesday's call (below).
Did we get this right? Please correct anything, especially the numbers.
Once it's agreed, we'll use it as the first section of the pilot scope.
```

## When the problem is not an AI problem

Sometimes discovery shows that the real fix is not AI at all: a missing integration, a broken process, or poor data quality. At Saffron, if agents only needed the tracking status shown inside the ticket screen, a plain integration might solve most of it.

Say so. Recommending the simpler fix, even when it means less work for your company, builds the kind of trust that wins the next project. You can still offer AI for the part that needs it, such as drafting clear replies in the customer's language.

## Try it

1. Think of a feature someone asked you for recently.
2. Write the six-part problem statement for it, without naming the feature.
3. Add at least two numbers. If you don't have them, write the question you would ask to get them.
4. Ask the person who requested it: "Did I get this right?"

## Common mistakes

- **No numbers**: "agents are slow" cannot be measured or improved.
- **The solution inside the problem**: "the problem is that we have no chatbot".
- **Writing it only for yourself**: if the customer has not agreed it, it is just your opinion.
- **Forcing AI onto a non-AI problem.**

## Key terms

- **Solution request**: a customer's request for a specific solution, such as a chatbot.
- **Job behind the request**: what the customer is really trying to get done.
- **Problem statement**: a short, agreed description of who has what problem, how big it is and what success looks like.
- **Constraint**: a limit the solution must respect, such as security review or language.
