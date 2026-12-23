# How a system design round runs: from requirements to trade-offs

The interviewer says, "Design a URL shortener," and then goes quiet. Many candidates start drawing boxes straight away: a load balancer, some servers, a database. Ten minutes later the interviewer asks how many users there are, and the design no longer fits the answer.

A system design round is not a test of whether you know the one correct diagram. There isn't one. It tests how you think when a problem is open and the details are missing.

## What the round really tests

Interviewers usually look for four things:

- **Structured thinking.** You work in a clear order instead of jumping around.
- **Sensible choices.** Each part of your design solves a problem you have named.
- **Trade-offs.** You can say what each choice costs, and what you gave up.
- **Communication.** You explain as you go and respond to hints.

For cloud and DevOps roles, expect more weight on availability, deployment, monitoring, security and cost than on algorithms. A good answer often sounds like an engineer planning something they will have to run at 3 a.m.

## The five steps

Use the same order every time. It keeps you calm and lets the interviewer follow you.

| Step | What you do | Minutes in a 45-minute round |
|---|---|---|
| 1. Clarify requirements | Ask questions; write functional and non-functional requirements | about 7 |
| 2. Rough estimates | Requests per second and storage, stated as assumptions | about 3 |
| 3. High-level design | Boxes and arrows, end to end, for the main flows | about 12 |
| 4. Deep dive | One or two parts in detail, chosen with the interviewer | about 15 |
| 5. Trade-offs and risks | What you chose, what it costs, what could fail, what you'd do next | about 5 |

That leaves about 3 minutes for your own questions at the end. The minutes are a guide, not a rule. If the interviewer wants to spend longer on one step, follow them.

## Functional and non-functional requirements

**Functional requirements** say what the system does: "a user submits a long URL and gets a short one", "visiting the short URL redirects to the long one".

**Non-functional requirements** say how well it must do it. For cloud and DevOps roles, these are where most of the interview happens:

- **Availability**: how much downtime is acceptable.
- **Scalability**: how traffic grows, and whether it comes in spikes.
- **Latency**: how fast a response must be, and for users where.
- **Security**: who can do what, and what data is sensitive.
- **Cost**: is there a budget, and does the system need to be cheap when it's quiet.
- **Operability**: how you deploy, monitor, debug and recover it.

Good clarifying questions: How many users, and where are they? Is it read-heavy or write-heavy? What data must never be lost? Is there a budget? Write the answers in a list on the board. You'll tick them off later.

## Back-of-the-envelope estimates

Estimates tell you whether you need one server or a thousand. Keep them rough, round the numbers, and say each one is an assumption. A useful shortcut: a day has 86,400 seconds, so round it to 100,000.

Worked example for the URL shortener:

```text
Assume 10 million new short links a month.
Writes: 10,000,000 / ~2,600,000 seconds in a month  = about 4 per second
Assume 100 redirects per link.
Reads:  about 400 per second on average
Assume peak traffic is 5 times the average: about 2,000 reads per second
Storage: 500 bytes per link x 120 million links a year = about 60 GB a year
Five years: about 300 GB
```

What do the numbers tell you? Reads are about 100 times writes, so a cache will help a lot. 300 GB fits comfortably in one managed database, so you don't need sharding on day one. That is the point of estimating: the numbers drive the design.

## Draw as you talk, and check in

Draw the main flow first, from the user to the data, then add detail. Name each box and say why it's there: "A cache here, because reads are 100 times writes."

Check in at the end of each step: "Does this cover what you had in mind, or should I go deeper on the database?" The interviewer often has a part they want to explore. Asking is not weakness. It is how real design reviews work.

If you get stuck, say what you're weighing up. Silence gives the interviewer nothing to score.

## Try it

1. Pick a prompt such as "design a photo-sharing service" and set a 45-minute timer.
2. Spend about 7 minutes writing functional and non-functional requirements as if the interviewer had answered your questions.
3. Do the estimates in about 3 minutes, writing every assumption down.
4. Draw the high-level design, pick one part for a deep dive, then list three trade-offs.
5. Note where you ran over time, and practise that step again. Nothing to clean up.

## Common mistakes

- **Drawing before asking.** A design built on guessed requirements falls apart at the first question.
- **Skipping non-functional requirements.** "How available?" and "how much can it cost?" shape cloud designs more than features do.
- **Precise estimates.** Spending ten minutes on exact maths. Round, state assumptions, move on.
- **Naming products without reasons.** Each box needs a problem it solves.
- **Talking without checking in.** You may spend 15 minutes on a part the interviewer didn't care about.
- **No trade-offs at the end.** "It's perfect" sounds less senior than "here's what I'd change at ten times the traffic".

## Key terms

- **Functional requirement**: what the system does.
- **Non-functional requirement**: how well it does it, such as availability, latency or cost.
- **Back-of-the-envelope estimate**: a quick, rounded calculation of traffic and storage.
- **Deep dive**: detailed design of one part of the system.
- **Trade-off**: what a choice costs or gives up in exchange for what it gains.
