# Lab: Turn a discovery call transcript into a problem statement and stakeholder map

**Goal.** Read a real-sounding discovery call, separate facts from opinions and solutions, write a problem statement with numbers and no solution in it, and map the people with an action for each.

**Where and cost.** Your private `fde-playbook` folder. About 30 minutes. Free.

**Before you start.** Continue in the `fde-playbook` folder from the previous lab and keep `02-discovery-plan.md` open: you will check your hypotheses against the call. Saffron Freight, Aster AI and everyone in the transcript are **fictional**; all numbers are invented for practice.

## 1. Read the transcript

Tuesday, 11:00, video call, 45 minutes. Present: **Meera** Iyer (VP Customer Support, Saffron Freight), **Priya** Menon (team lead, Pune), **Sneha** (support agent, Pune), **Anil** Desai (IT platform manager), **Vikram** Rao (account executive, Aster AI) and **You** (FDE, Aster AI).

> **You:** Thanks for making time. Our goal today is to understand how status questions are handled now and what a good result would look like. I'll take notes; Vikram will pick up anything commercial.
> **Meera:** Happy to. I'll be direct: we want a chatbot for our customers. Every competitor has one.
> **You:** That's useful to know. Before we talk about any solution, could we walk through what happens today when a status question arrives?
> **Meera:** Of course. Priya, Sneha, you live this every day.
> **Priya:** Most of them come by email, some by web chat. A customer writes, "Where is my parcel? It was due Friday."
> **You:** Sneha, could you tell me about the last one you handled yesterday?
> **Sneha:** Yesterday afternoon, an online seller in Nagpur. I opened the ticket in HelpDesk Cloud, copied the consignment number, and searched in TrackOne.
> **You:** TrackOne is the tracking system?
> **Anil:** Yes, our internal tracking system. It has a REST API, but only IT systems use it today.
> **Sneha:** TrackOne said "in transit", but the last scan was three days old. So I opened the hub portal to see if the shipment was stuck at the Nagpur hub.
> **You:** So that was two systems after the ticket itself. Is that typical?
> **Sneha:** Two or three, yes. Sometimes I also check the delay notices in the shared drive.
> **You:** What happened next?
> **Sneha:** I wrote the reply. The seller wrote in Hindi, so I replied in Hindi. That one took me maybe twelve minutes.
> **Priya:** That's on the long side. Our median for status tickets is about 9 minutes.
> **You:** Where does that 9 minutes come from?
> **Priya:** HelpDesk Cloud. It records when the ticket opens and when the agent sends the reply. I pull the report every month.
> **You:** How many tickets do you get in a month, across both centres?
> **Meera:** About 60,000 in total, email and chat together.
> **You:** And how many of those are status questions?
> **Priya:** About 45%. It's the biggest category by far.
> **You:** Let me check I've got this right. About 45% of 60,000 tickets are status questions, and each takes a median of 9 minutes, mostly spent finding the status across two or three systems. Is that fair?
> **Meera:** Yes. And it gets worse in peak season. During the festive weeks volume jumps and we can't hire and train agents fast enough.
> **You:** How do you measure customer satisfaction today?
> **Priya:** A survey after each ticket is closed. CSAT is 78% at the moment. The comments mostly say "slow reply".
> **You:** Why do you think replies are slow?
> **Sneha:** Honestly, the searching. Writing the reply is quick once I know the status.
> **You:** And why do you need to search in more than one place?
> **Anil:** Because TrackOne was never connected to HelpDesk Cloud. It was planned a few years ago but never funded.
> **You:** Thank you, that's very helpful. Meera, you mentioned a chatbot. What would a good result look like for you, say six months from now?
> **Meera:** Customers get answers faster, and my agents stop drowning. And I need something to show Rajesh, our COO. He signs off on anything new.
> **You:** What does Rajesh care about most?
> **Meera:** Cost per ticket, and whether we survive the next peak without hiring another hundred people.
> **Vikram:** For the commercial side, I'll set up time with Rajesh separately.
> **You:** Anil, what would it take for a vendor to read ticket and tracking data?
> **Anil:** HelpDesk Cloud has an API and webhooks, so that's possible with an access request. For TrackOne we have a read replica in PostgreSQL, but any vendor access needs a review by Fatima Sheikh, our information security lead.
> **You:** How long does that review usually take?
> **Anil:** It depends. Weeks, not days. Fatima will want a data-flow diagram and a questionnaire filled in.
> **You:** Then I'd like to meet Fatima early. Could you introduce us?
> **Anil:** Yes, I'll copy you on an email today.
> **Priya:** One more thing. If anything writes to customers directly, I'm worried. A wrong status in a reply causes a complaint and sometimes a lost seller.
> **Sneha:** And about a third of my replies are in Hindi. Some customers mix Hindi and English in one email.
> **You:** That's important, thank you. Are there times when changes to your systems are frozen?
> **Anil:** Yes. No changes during the festive peak. Our change board meets every Thursday the rest of the year.
> **You:** Could you share some sample tickets so we can study real cases?
> **Priya:** I can export twenty with names and phone numbers removed, if Fatima approves the channel.
> **You:** Perfect. Meera, who else should we keep informed?
> **Meera:** Kunal Shah, my other team lead in Pune. He's sceptical about AI; he thinks it will create more work for agents.
> **You:** I'd value his view. Could he join the next session?
> **Meera:** I'll ask him.
> **You:** To close: I'll send a summary today, including a short problem statement for you to check. Anil will introduce me to Fatima, Priya will look into the sample export, and Vikram will contact Rajesh. Did I miss anything?
> **Meera:** No, that's everything. Thank you.

## 2. Write the discovery notes

1. Create `02-discovery-notes.md` in your folder.
2. Use these headings and fill each one from the transcript:

```markdown
# Discovery notes: Saffron Freight, <date>

## Facts with numbers
- ...
## Quotes worth keeping
- "..." (name)
## Constraints
- ...
## Proposed solutions heard (not the problem)
- ...
## Open questions
- ...
## Hypotheses from the discovery plan
| # | Hypothesis | Confirmed, refuted or unclear | Evidence |
```

Only write facts that someone said. Put opinions in quotes with a name. Put "chatbot" under proposed solutions, not under facts.

## 3. Write the problem statement

Create `02-problem-statement.md` with the six-part template:

```markdown
# Problem statement: Saffron Freight

**Who is affected:** ...
**What they are trying to do:** ...
**What gets in the way:** ...
**How big it is:** ... (at least two numbers)
**Why now:** ...
**What success looks like:** ... (a measurable change, not a solution)

Status: draft, to be checked with Meera Iyer.
```

Then search the text for the words "chatbot", "AI", "model", "assistant" and "integration". If any appear, rewrite the sentence so the solution stays open.

## 4. Map the stakeholders

Add a **Stakeholders** section at the end of `02-discovery-notes.md`:

```markdown
| Person | Role (champion, buyer, user, IT, security, blocker) | Influence / interest | What they care about | My next action and date |
|---|---|---|---|---|
```

Include everyone named on the call, including people who were mentioned but not present. Give each person one concrete next action.

## Check your work

- [ ] `02-discovery-notes.md` has facts with numbers, quotes, constraints, proposed solutions, open questions and a hypothesis check.
- [ ] `02-problem-statement.md` has all six parts and at least two numbers.
- [ ] The problem statement contains no solution (no chatbot, AI, model or assistant).
- [ ] The stakeholder table covers Meera, Rajesh, Priya, Kunal, Sneha (front-line agents), Anil and Fatima, each with a role and a dated action.

## Clean up

None. Keep both documents: the pilot scope lab builds on them.

## Model answer (key parts)

**Facts with numbers:** about 300 agents in Pune and Coimbatore; about 60,000 tickets a month by email and web chat; about 45% are status (WISMO) questions; median handling time for status tickets is 9 minutes, measured in HelpDesk Cloud; agents check two or three systems (TrackOne, hub portal, delay notices); CSAT 78% from post-ticket surveys; about a third of Sneha's replies are in Hindi.

**Constraints:** TrackOne vendor access needs Fatima's security review (weeks, needs a data-flow diagram and questionnaire); no changes during the festive peak; change board on Thursdays; sample tickets only with personal data removed and an approved channel; replies in Hindi, English and mixed; Priya's concern about anything writing to customers directly.

**Hypotheses:** H1 (status is the largest type) confirmed: 45%. H2 (more than one system) confirmed: two or three, because the systems were never connected. H3 (cost is time, not errors) mostly confirmed: writing is quick, searching is slow; errors matter as a risk (complaints, lost sellers).

**Problem statement**

> **Who:** Saffron Freight's support agents in Pune and Coimbatore, about 300 people.
> **What:** answer customers' "where is my shipment?" questions by email and web chat, in English and Hindi.
> **Obstacle:** to find the current status, an agent searches two or three systems that are not connected to the ticket system.
> **Size:** about 45% of roughly 60,000 tickets a month; median handling time 9 minutes; CSAT 78%, with "slow reply" the most common comment.
> **Why now:** volume rises sharply in the festive peak, and the team cannot hire and train fast enough.
> **Success:** agents answer status tickets in less time with the correct status every time, and customer satisfaction does not fall.

**Stakeholders**

| Person | Role | Influence / interest | Cares about | Next action |
|---|---|---|---|---|
| Meera Iyer, VP Customer Support | Champion | High / high | Faster answers, agent workload, results to show the COO | Send the summary and problem statement today; ask "did we get this right?" |
| Rajesh Nair, COO | Economic buyer | High / medium | Cost per ticket, peak capacity without hiring | Vikram to book a call this week; prepare a two-minute summary for him |
| Priya Menon, team lead | User's manager | Medium / high | Accuracy, no wrong status to customers | Confirm the sample-ticket export by Friday |
| Kunal Shah, team lead | Possible blocker | Medium / medium | Agent workload; sceptical of AI | Invite to the next session; ask what would make it useful for his team |
| Sneha and front-line agents | End users | Low / high | Less searching, Hindi replies | Ask to shadow three agents next week |
| Anil Desai, IT platform manager | IT | High / medium | System stability, change board | Send access requests for HelpDesk Cloud API and the TrackOne replica by Thursday |
| Fatima Sheikh, information security lead | Security | High / low for now | Where data goes, vendor risk | Meet her this week after Anil's introduction; start the data-flow diagram |

Note the trap: Meera asked for a chatbot, but the call shows the time goes on searching for status, and Priya fears anything that writes to customers directly. A strong answer keeps "chatbot" in the proposed-solutions list and leaves the problem statement open.
