# How to answer a technical question: think aloud, structure, be honest

An interviewer asks, "What is a load balancer?" You know the answer. But you start in the middle, mention round robin, jump to an example from college, and stop after twenty seconds, unsure whether you said enough. The knowledge was there. The shape was missing.

This page gives you a simple structure for technical answers, a way to think aloud without rambling, and an honest way to handle questions you can't fully answer.

## What interviewers score

Most technical rounds score four things, whatever the scorecard calls them:

- **Correctness:** is what you said true?
- **Depth:** do you know how it works underneath, or only its name?
- **Reasoning:** can you explain why, and choose between options?
- **Communication:** can the interviewer follow you?

A correct answer that nobody can follow scores lower than you expect. A partial answer with clear reasoning often scores better than you fear. Every company runs its rounds differently, so ask the recruiter what each round covers.

## A four-part answer shape

| Part | What you say | Length |
|---|---|---|
| Define | What it is, in one sentence | 1 sentence |
| How it works | The mechanism, in two or three steps | 2 to 4 sentences |
| Example | Where you used it, ideally in your own project | 2 to 3 sentences |
| Trade-off | A cost, a limit or an alternative | 1 to 2 sentences |

Said aloud, that takes about a minute. Then stop and let the interviewer choose where to go next.

## Worked example: "What is a load balancer?"

- **Define:** "A load balancer sits in front of a group of servers and spreads incoming requests across them, behind one address."
- **How it works:** "For each connection or request it picks a target, for example with round robin or least connections. It also runs health checks: it calls an endpoint on each target and stops sending traffic to any target that fails."
- **Example:** "My portfolio app has a `/healthz` endpoint for exactly this. I run one container today, but behind a load balancer, `/healthz` is the path the health check would call."
- **Trade-off:** "It's one more component in the path. If you run a single one yourself, it becomes a single point of failure, so you use a managed load balancer or run more than one."

Notice that the example is honest. You don't claim you ran a fleet of servers. You link the idea to something you really built, and you can defend every word in a follow-up.

## Think aloud and ask clarifying questions

Silence is hard to score. When you need a moment, say what you're weighing: "I'm deciding whether you mean a public load balancer or an internal one." The interviewer can then follow your reasoning, and can nudge you if you head the wrong way.

For a broad question, ask one or two clarifying questions before you answer:

- "Do you mean in one cloud provider, or in general?"
- "Is this for a public website or for traffic between internal services?"

Narrate your decisions, not every passing thought. Thinking aloud is a commentary on your reasoning, not a stream of words to fill the silence.

## When you don't know

You will hit a question you can't fully answer. Interviewers expect it, and many keep asking until you reach that point. Handle it in three moves:

1. **Say so plainly.** "I haven't used a service mesh in a project."
2. **Reason from what you do know.** "As I understand it, it manages traffic between services, so I'd expect features like retries and encryption between them."
3. **Say how you'd find out.** "I'd read the official documentation and try it on a small test cluster before recommending it."

Never bluff. Once an interviewer spots one confident wrong answer, they start to doubt your other answers too.

## Go one level deeper

Interviewers often keep asking "why", one layer at a time, until you reach the edge of what you know. Prepare the next layer for every topic on your resume. For the load balancer:

- **Why health checks?** So traffic doesn't go to a server that has failed.
- **What should the check call?** A cheap endpoint, such as `/healthz`, that answers only when the app can serve requests.
- **What if the check is too strict?** Healthy servers get pulled out of service, and you can cause an outage yourself.

When you prepare an answer, write down the next two follow-up questions and your answers to them.

## Short first, then offer detail

Give the one-minute version first, then offer more: "I can go into how health checks work, if that helps." This respects the interviewer's time and lets them steer. A long, unbroken answer often runs out the clock before it reaches the part they wanted.

## Try it

1. Pick one tool from your resume, such as Docker or GitHub Actions.
2. In your `career-kit` repository or a notebook, write a four-part answer to "What is it?".
3. Under it, write two "why" follow-ups and a short answer to each.
4. Set a two-minute timer and say the whole answer out loud. Cut anything that doesn't fit.
5. Optionally, practise it with a friend, or with the site's AI mock interviews if you have Premium Career.

## Common mistakes

- Starting with a long story or example before saying what the thing is.
- Reciting a definition and stopping, with no mechanism, example or trade-off.
- Bluffing instead of saying "I haven't used that, but here's how I'd reason about it."
- Going silent while thinking, so the interviewer can't follow or help.
- Claiming project experience you can't explain when the follow-up questions come.

## Key terms

- **Clarifying question:** a question you ask to narrow a broad question before answering it.
- **Trade-off:** what you give up when you choose one option, such as cost, complexity or speed.
- **Health check:** a regular request a load balancer or orchestrator sends to decide whether a target can take traffic.
- **Round robin:** sending each new request to the next target in turn.
- **Single point of failure:** one component whose failure stops the whole system.
