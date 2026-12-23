# Lab: Write the demo run-of-show for the pilot review

**Goal:** plan the week-4 pilot review for Saffron Freight's leadership as a run-of-show: a goal, an audience map, a minute-by-minute plan with three real tickets, a limits moment, a backup plan and a clear ask, plus prepared answers to three hard questions.

**Where and cost:** your private `fde-playbook` folder of Markdown documents (or a private GitHub repository). About 30 minutes. Nothing to install and nothing to pay.

**Before you start:** continue in your `fde-playbook` folder; keep `06-eval-report.md` open. Saffron Freight, Aster AI, HelpDesk Cloud, TrackOne and every person here are fictional, and all tickets and numbers are synthetic.

## The setting

Thursday of pilot week 4, 15:00 to 15:30, in the meeting room at Saffron's Pune head office, with a video link. You have the HelpDesk Cloud pilot view on a laptop connected to the room screen.

### Who is coming

| Person | Role | What they care about | What they have said |
|---|---|---|---|
| Rajesh Nair | COO, economic buyer | Cost per ticket, risk to Saffron's reputation, whether to scale to 300 agents | "I don't want a chatbot telling customers nonsense." |
| Meera Iyer | VP Customer Support, champion | Handling time, CSAT, her agents' workload | Wants a decision on the week-6 readout date |
| Priya Menon | Team lead | Drafts her agents can trust; fewer lookups in two or three systems | Positive; her agent Sneha uses drafts for Hindi replies |
| Kunal Shah | Team lead, sceptical | Agents being blamed for mistakes; jobs | "My agents are asking if this replaces them." |

### Results so far (from the golden set and the pilot)

| Metric | Baseline | Week 4 | Target (week 6) |
|---|---|---|---|
| Median WISMO handling time, pilot agents | 9.0 min | 7.1 min | 6 min |
| Draft accuracy, 150-ticket golden set (version B with the status fix) | n/a | 88% (86% at the week-3 kill check) | 90% (kill: under 80% at week 3) |
| Drafts accepted with no or light edits | n/a | 58% | 60% |
| CSAT (guardrail) | 78% | 78% | not below 78% |
| Wrong status sent to a customer (guardrail) | n/a | 0 (1 caught by an agent: a split shipment where the draft gave only the first box's status; fixed in week 4) | 0 |

### Tickets the team leads approved for the demo (redacted)

- **HD-205102**, common: "Where is my parcel SF10031420?" TrackOne `IN_TRANSIT`, Nagpur hub, due Friday. Draft appears in about 10 seconds; agent approves without edits.
- **HD-205177**, hard: "Only one of my two boxes came, and the site says delayed." Package 1 delivered; package 2 `DELAYED`, heavy rain in the Chennai region, revised date Tuesday. Draft explains both boxes and the revised date.
- **HD-205230**, Hinglish: "Mera parcel abhi tak nahi aaya, kab tak aayega?" TrackOne `OUT_FOR_DELIVERY` today. Draft replies in Hinglish; this is the kind of ticket Sneha handles.
- **HD-205301**, should escalate: "Nothing has moved for ten days." TrackOne last scan 10 days ago at the Indore hub. The assistant does not give a date; the draft says the case has been passed to the investigations team and flags the ticket for a person.

### The hard questions you expect

1. **Jobs** (Kunal): "My agents are asking if this replaces them. What do I tell them?"
2. **Wrong answers** (Rajesh): "What happens when it tells a customer the wrong thing?"
3. **Cost** (Rajesh): "What will this cost for all 300 agents, and is it worth it?"

Facts for your answers: in the pilot, nothing is sent without an agent's approval; every draft and tool call is logged; drafts with an unknown status are hidden; the golden set is re-run before every change. Pricing and contract terms are owned by Vikram Rao, Aster AI's account executive, not by you. The business case will be presented at the week-6 readout, using Saffron's loaded cost of ₹450 per agent hour.

## Step 1: Goal, audience and ask

1. Create `08-demo-run-of-show.md` with the heading `# Saffron Freight pilot review: run-of-show (week 4)`.
2. Write the goal in one sentence: what should the room believe or decide at the end?
3. Copy the audience table and add a column **What they must see**.
4. Write the ask first, before the plan: the decision or next step, the owner and the date.

## Step 2: The minute-by-minute plan

1. Add a table with columns **Minutes**, **What**, **Who speaks**, **Ticket or slide**. Fit it into 30 minutes, with at least 6 minutes for questions.
2. Open with the problem and the metric in Saffron's words, not the architecture.
3. Plan three moments with the three tickets above, and decide who presents each. Give at least one moment to a team lead.
4. Plan the limits moment with HD-205301, and write the two sentences you will say about what the assistant still gets wrong and what you are doing about it.
5. End with the ask on screen.

## Step 3: The backup plan

1. Write what you will freeze and when (version, tickets, data).
2. List the backups: recording, screenshots, and who has them.
3. Write what you will do if HelpDesk Cloud or the network fails mid-demo.

## Step 4: Answer the three hard questions

In a section `## Hard questions`, write your answer to each using listen, acknowledge, ask, answer:

1. The acknowledgement (one sentence in your own words).
2. The question you will ask to find the real worry.
3. The answer, with evidence from the results table, and what you will not promise.

## Check your work

Compare your run-of-show with this checklist:

- [ ] A one-sentence goal and an ask with a decision, an owner and a date.
- [ ] A timed plan that fits 30 minutes, opens with the problem and the metric, and leaves time for questions.
- [ ] Three moments, each with a named real ticket, and at least one presented by Saffron's own team lead.
- [ ] A limits moment with what the assistant still gets wrong.
- [ ] A backup plan: frozen version, recording and screenshots, and what to do if the system fails.
- [ ] Answers to the three hard questions that follow listen, acknowledge, ask, answer, use numbers from the results, and promise no prices or roadmap dates.

## Clean up

Nothing to clean up. Keep the run-of-show: the executive readout lab reuses its story and the hard-question answers.

## Model answer

**Goal:** Rajesh and Meera leave confident that the pilot is on track and safe, and they confirm the week-6 readout and the inputs it needs.

**Ask (on the last slide):** "Rajesh, please confirm the go, extend or stop readout for Thursday of week 6, and name a finance contact who can check the business-case inputs, including the ₹450 loaded hourly cost, by Friday of week 5. Meera owns the follow-up email today."

| Minutes | What | Who speaks | Ticket or slide |
|---|---|---|---|
| 0-3 | The problem in Saffron's words: 9 minutes per WISMO ticket, two or three systems per lookup; the goal; today's ask | Meera opens, FDE continues | One slide |
| 3-7 | Results against baseline and target; guardrails held; one wrong status caught and fixed | FDE | Results table |
| 7-11 | Moment 1: a common ticket drafted in seconds and approved | Priya, live | HD-205102 |
| 11-15 | Moment 2: a split shipment with a weather delay, explained correctly | FDE, live | HD-205177 |
| 15-18 | Moment 3: a Hinglish reply, the kind Sneha handles every day | Priya | HD-205230 |
| 18-21 | Limits moment: no scan for ten days, so the assistant escalates instead of guessing; what it still gets wrong (acceptance at 58%, below target; agents edit delay wording most) and the fix in progress | FDE | HD-205301 |
| 21-28 | Questions | All | Hard-question notes |
| 28-30 | The ask, owner and date | FDE, Meera confirms | Ask slide |

**Backup:** version frozen on Tuesday after a full golden-set run; rehearsal on Wednesday at 16:00 in the same room; recording of all four tickets from the rehearsal and screenshots on the laptop and with Meera; if the system fails, switch to the recording without debugging live, and offer a live session for the team leads the next day.

**Hard question 1: jobs (Kunal).**
*Acknowledge:* "Your agents are worried this is the first step to replacing them."
*Ask:* "What have they heard, and from whom?"
*Answer:* "In this pilot every draft is written for an agent to check, edit and send; nothing goes out without them. Handling time fell from 9.0 to 7.1 minutes, and the time saved goes to the tickets that need a person, like the escalation we just saw. Decisions about staffing are Saffron's, not something the pilot decides, so I'd suggest Meera speaks to the agents directly. I'd also like your agents' help to make the drafts better: their edits are our best data."

**Hard question 2: wrong answers (Rajesh).**
*Acknowledge:* "A wrong answer to a customer is the biggest risk for Saffron's reputation."
*Ask:* "Is your concern customers being misled, or agents trusting the drafts too much?"
*Answer:* "Both are covered. Nothing is sent without an agent; when the status is unclear, the assistant says so and passes it on, as you saw. In four weeks no wrong status has been sent; agents caught one draft that gave only the first box of a split shipment, and we fixed and tested that case. Before every change we re-run 150 real tickets your team leads approved, and every draft is logged so any mistake can be traced."

**Hard question 3: cost (Rajesh).**
*Acknowledge:* "Before scaling, you need to know the cost and whether it pays back."
*Ask:* "Which matters more for your decision: the monthly cost, or the payback compared with agent time?"
*Answer:* "I won't guess a price today; Vikram Rao, our account executive, owns pricing and will bring it to the readout. What I can show is the method: minutes saved per WISMO ticket, times monthly WISMO volume, times your ₹450 loaded hourly cost, minus the full cost, including team leads' quality reviews, in a conservative and an expected column. That's why we'd like a finance contact to check the inputs before week 6."
