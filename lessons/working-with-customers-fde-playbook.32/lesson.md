# Getting hired as an FDE: the case interview, decomposition and your stories

The interviewer says: "A regional bank wants to use AI to speed up how it handles card-dispute emails. You have thirty minutes. Go." There is no code editor and no right answer printed anywhere. What they want to see is how you think when the problem is vague, the customer is imaginary and the clock is running. That is the heart of most Forward Deployed Engineer (FDE) interviews, and you can practise it.

## What an FDE interview loop often looks like

Interview loops differ between companies and change over time, so always read the company's own interview guide and ask your recruiter. Many FDE loops combine some of these:

| Round | What it tests |
|---|---|
| Coding | Writing working code: data handling, APIs, often in Python |
| System or integration design | Connecting a product to systems you don't own: auth, data flows, failure handling |
| Customer case | Breaking an open business problem into a plan; at some companies this is called a decomposition interview (Palantir, for example, is known for one) |
| Behavioural | Real stories about customers, conflict, incidents and learning |

This topic focuses on the customer case and your stories. The coding round is practised like any software interview.

## The case interview in six steps

Think aloud the whole time. A silent five minutes followed by a perfect answer scores worse than a visible, structured path with a correction along the way.

| Step | What you do | Example question for the bank |
|---|---|---|
| 1. Clarify | Find the goal and the users | "Who handles these emails today, and what does 'faster' mean to the bank: time to first reply or time to resolve?" |
| 2. Quantify | Ask for numbers, or state assumptions | "Roughly how many dispute emails a month, and how long does one take now?" |
| 3. Decompose | Break the work into parts | "Read the email, find the transaction, check the dispute rules, draft a reply, decide." |
| 4. First slice | Pick one small, valuable, safe part to build first | "Could we start by drafting the information request for incomplete disputes, with a human approving every reply?" |
| 5. Risks | Name what could go wrong and how you would limit it | "Card data is sensitive; who must approve data access, and what if a draft promises a refund?" |
| 6. Measure | Define success, guardrails and a stop rule | "Median handling time, draft accuracy on a golden set, no wrong commitments sent; stop if accuracy is below the bar at the midpoint." |

If the interviewer will not give numbers, make an assumption out loud ("I'll assume about 5,000 emails a month; tell me if that's far off") and carry on. A labelled assumption is better than a stalled interview.

## Choosing a first slice

The first slice is where many candidates lose the room by proposing the whole platform. A good first slice is:

- **Small**: buildable and measurable in weeks, not quarters.
- **Valuable**: it touches a large share of the volume or the most painful step.
- **Safe**: a human stays in the loop, and mistakes are caught before they reach a customer.

It is the same reasoning you used to choose agent-assist drafts over a customer-facing chatbot at Saffron Freight: higher feasibility, lower risk, and value you can measure.

## What interviewers look for

- **Structured thinking under ambiguity.** Can they follow your steps, and do you come back to the goal?
- **Customer empathy.** Do you ask about the people doing the work, not only the technology?
- **Technical depth.** When pushed ("how would you get the transaction data?"), can you talk about APIs, authentication and failure handling?
- **Honesty about trade-offs.** Do you say what your plan does not cover and what could make it fail?

When you realise an earlier idea was wrong, say so: "I said email only; if half the disputes come by phone, I'd change the first slice." That is a strength, not a weakness.

## Stories to prepare

Behavioural rounds for FDE roles often lean on customer situations. Prepare a true story for each of these, with a result you can explain:

- a difficult stakeholder you won over or worked around;
- a time you said no to a customer or a manager, and what you offered instead;
- a production incident you handled, including how you communicated;
- a time you learned a new domain fast;
- feedback you gave a product team, and what happened.

Structure each one with STAR (situation, task, action, result), keep the action as the longest part, and never invent a number.

## Your portfolio

Bring evidence, not only claims. The capstone documents (scope, data-handling note, evaluation report, readout) show how you work with customers; code you can show proves you build. Work with real users, or for a real customer with their permission, counts most, because it shows the whole loop. Remove anything confidential before you share it.

## Practise out loud

Reading about case interviews is not practice. Ask a friend to play the interviewer with one of the prompts above, set a 30-minute timer, and talk through all six steps. Record yourself if you can, then listen for long silences, missing numbers and a first slice that is too big.

## Try it

1. Take the bank prompt above and set a 30-minute timer.
2. Say your answer out loud, step by step, and write one line per step as you go.
3. Write down the three questions you would ask first and one assumption you made.
4. Draft one STAR story from the list, with the action as its longest part.
5. Nothing was created outside your notes, so there is nothing to clean up.

## Common mistakes

- **Jumping to a solution** in the first minute without clarifying the goal or the users.
- **No numbers at all**, so value and size are never discussed.
- **A first slice that is the whole system.**
- **Hiding trade-offs** to sound confident, or inventing results in a story.

## Key terms

- **Case interview**: an open business problem you solve aloud with the interviewer.
- **Decomposition interview**: a case interview focused on breaking a vague problem into parts; the name some companies use.
- **First slice**: the smallest valuable, safe piece to build first.
- **Thinking aloud**: saying your reasoning as you go, so the interviewer can follow it.
- **STAR**: situation, task, action, result, a structure for behavioural answers.
