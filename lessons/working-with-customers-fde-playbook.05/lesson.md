# Asking good discovery questions: open questions, numbers and the five whys

Ten minutes into a discovery call, the VP says: "Our agents are just slow. We want a chatbot so customers stop writing in." You could nod and start talking about chatbots. Or you could ask a question that shows where the time really goes. The questions you ask in the next half hour decide whether you build the right thing.

## Start wide, then narrow: the question funnel

Good discovery moves like a funnel.

1. **Open questions** get the story. They start with "walk me through", "tell me about", "how", "what happens when".
2. **Number questions** turn the story into something measurable.
3. **Narrow questions** confirm details and test your hypotheses.
4. **Constraint questions** find what could stop a pilot.

| Level | Example question for a support team |
|---|---|
| Open | "Walk me through what happens when a customer emails about a late shipment." |
| Numbers | "How many of those tickets arrive in a month? How long does one take?" |
| Narrow | "Which screens does the agent open to find the status?" |
| Constraints | "Who would need to approve access to the tracking data?" |

## Get numbers, and find out who measures them

A problem without a number cannot become a success metric. In discovery, try to learn:

- **Volume**: how many cases per day, week or month.
- **Time per case**: how long one takes, from opening to sending.
- **Error rate**: how often the answer is wrong or needs rework.
- **Cost**: what an hour of the team's time costs, or what an error costs.
- **Backlog**: how many cases wait, and for how long.

Also ask **who measures this today and where**. A number someone guessed in a meeting is a starting point. A number from their ticket system is a baseline you can use later. If nobody measures it, note that: measuring it becomes an early task.

## Ask about the last time, not "usually"

"What usually happens?" invites the process as it should be. "Tell me about the last time this happened" invites a real story, with the messy parts left in.

- Weak: "How do agents usually find shipment status?"
- Better: "Think of the last status ticket you handled yesterday. What did you do first?"

Concrete stories are more honest than generalisations, and they often contain the number you need ("I had three tabs open and it took me about ten minutes").

## The five whys, used gently

The **five whys** is a simple technique: ask "why" repeatedly to move from a symptom to a cause. Five is a guide, not a rule. Use it as curiosity, not as an interrogation. Vary the wording: "What causes that?", "What happens before that?", "Why is that step needed?"

A worked chain from a logistics support team:

```text
Symptom: status tickets take about 9 minutes each.
Why?  Agents search for the shipment in two or three systems.
Why?  The ticket system doesn't show tracking data.
Why?  The tracking system was never connected to the ticket system.
Why?  The integration was planned two years ago but never funded.
Root: agents lack one view of shipment status inside their ticket.
```

The request was a chatbot. The root cause is a missing view of data. Those lead to very different pilots.

## Listen more than you talk

- **Summarise back** what you heard: "So the time goes mostly on finding the status, not writing the reply. Is that right?" Let them correct you.
- **Silence is fine.** After a question, wait. People often add the most useful detail after a pause.
- **Take quotes** word for word. They help you later in the problem statement and the readout.

## Ask about constraints

Before the call ends, cover what could block a pilot:

- **Data access**: who owns the data, and what approvals are needed?
- **Security review**: how long does a new vendor review take?
- **Systems of record**: which system holds the truth for each piece of data?
- **Change windows**: when can systems change, and when are they frozen, for example in peak season?
- **Budget timing and who decides**: who signs, and when?

## Worked example: rewriting leading questions

| Leading question | Open rewrite |
|---|---|
| "Wouldn't it be great if AI answered these tickets?" | "What would a good week look like for your team?" |
| "Agents spend too long on status lookups, right?" | "Where does an agent's time go on a status ticket?" |
| "You'd want this live before Diwali, wouldn't you?" | "Are there periods when changes are hard for you?" |

A leading question tells the customer what you want to hear. They will often agree, and you will learn nothing.

## Try it

1. Choose a process you know well, at work or at home.
2. Write one open question, two number questions and one constraint question about it.
3. Ask someone the open question, then run a gentle five-whys chain.
4. Write the root cause in one sentence and compare it with the first answer you got.

## Common mistakes

- **Leading questions** that suggest the answer.
- **Pitching mid-call**: the moment you describe your product, they stop describing their problem.
- **Accepting a solution request as the problem**: "a chatbot" is a request, not a problem.
- **Leaving without numbers**, so there is no baseline to improve on.

## Key terms

- **Open question**: a question that cannot be answered with yes or no.
- **Leading question**: a question that suggests the answer you want.
- **Five whys**: asking why repeatedly to move from a symptom to a root cause.
- **Baseline**: the measured starting value of a metric.
