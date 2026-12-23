# Lab: Plan a discovery call for Saffron Freight

**Goal.** Prepare a 45-minute discovery call: research notes, three testable hypotheses, an agenda you could email in advance, the artefacts you will ask for, and twelve discovery questions in a funnel with no leading questions.

**Where and cost.** Your private `fde-playbook` folder (Markdown on your computer or a private GitHub repository). About 25 minutes. Free.

**Before you start.** Continue in the `fde-playbook` folder from the job-ads lab. Saffron Freight, Aster AI and every person below are **fictional**, and all details are invented for practice.

## 1. Read the briefing

**Your role.** You are a Forward Deployed Engineer at Aster AI, a fictional AI platform vendor. Aster's product is an assistant platform that can retrieve from documents, call tools and draft replies for a person to approve.

**Company facts (from Saffron's website and press coverage)**

- Saffron Freight: a parcel and freight logistics company in India. Head office in Pune; support centres in Pune and Coimbatore.
- Business customers (online sellers, manufacturers) and their end customers contact support by **email and web chat**.
- About **300 support agents** across the two centres.
- The company announced new delivery routes last year and is growing in smaller cities.
- Careers page: support job ads mention "HelpDesk Cloud" (a ticket system) and "English and Hindi written communication".

**Deal notes from Vikram Rao, Aster AI account executive**

> Met Meera Iyer (VP Customer Support) at a logistics conference. Her words: "We want a chatbot for our customers. My team is drowning in where-is-my-shipment questions." No numbers given. I said Aster can draft replies and connect to their systems, and that our FDE would run discovery first. Pricing not discussed beyond "a paid pilot is possible". Meera mentioned their festive peak season and that "IT is very careful about who touches the tracking data". Next step: discovery call next Tuesday, 45 minutes.

**People you will meet on Tuesday**

| Name | Role |
|---|---|
| Meera Iyer | VP Customer Support; asked for the call |
| Priya Menon | Team lead, Pune support centre |
| Anil Desai | IT platform manager |

Vikram will join from Aster and will answer any pricing or contract question.

## 2. Write the research notes and hypotheses

1. In your `fde-playbook` folder, create `02-discovery-plan.md`.
2. Add a **Research notes** section: five to eight bullets on the business, the people, the systems you know of, what Vikram has already said, and what you still don't know.
3. Add a **Hypotheses** section with three hypotheses. Each one must be something the call could prove wrong. Use this template:

```markdown
## Hypotheses
| # | Hypothesis | How the call tests it | What would refute it |
|---|---|---|---|
| H1 | ... | ... | ... |
| H2 | ... | ... | ... |
| H3 | ... | ... | ... |
```

## 3. Write the agenda and the artefact request

1. Add an **Agenda** section written as the email you would send Meera on Friday. Include: the goals of the call, five timed items that add up to 45 minutes, a request to bring someone who handles these tickets every day, and who will take notes on your side.
2. Add an **Artefacts to request** section: what you will ask for before or after the call (for example sample tickets with personal data removed, screenshots, process documents). Say how each should be shared safely; never ask for raw customer data by email.
3. Add a line on **roles**: who leads, who takes notes, who answers pricing questions.

## 4. Write twelve questions in a funnel

Add a **Questions** section with three groups of four. Mark each question with the hypothesis it tests (H1, H2, H3, or "none" if it is purely exploratory).

```markdown
## Questions
### Open (the story)
1. ...  (tests H2)
### Numbers
5. ...  (tests H1)
### Constraints and decision-making
9. ...  (tests none)
```

- **Open**: start with "walk me through", "tell me about", "how", "what happens when".
- **Numbers**: volume, time per ticket, backlog, satisfaction, and who measures each today.
- **Constraints and decisions**: data access, security review, systems of record, change windows and peak season, budget timing and who decides.

## 5. Check for leading questions

Compare every question with these patterns. If a question matches one, rewrite it as an open question.

| Leading pattern | Example to avoid |
|---|---|
| "Wouldn't it be great if...?" | "Wouldn't it be great if AI answered these?" |
| A statement plus "right?" | "Agents spend too long on lookups, right?" |
| Naming your solution | "How would a chatbot help your agents?" |
| A yes/no question that suggests the answer | "Is the tracking system hard to use?" |
| Two questions in one, where the second part suggests an answer or a judgement | "How long do tickets take, and is that too slow?" |
| Assuming a problem they haven't stated | "How much does the backlog frustrate customers?" |

A neutral follow-up in the same question is fine: "How long does a status ticket take, and where is that measured?" asks for two facts and suggests neither answer.

Write the original and the rewrite for at least two questions under a **Rewrites** heading, so you can see the change.

## Check your work

- [ ] `02-discovery-plan.md` has research notes, including what Vikram already said.
- [ ] Three hypotheses, each with a test and a result that would refute it.
- [ ] A 45-minute agenda written as an email, with timed items and a request for someone who does the work.
- [ ] An artefact list with a safe way to share each item.
- [ ] Twelve questions: four open, four numbers, four constraints and decisions; each tagged with a hypothesis.
- [ ] No question matches a leading pattern; at least two rewrites are shown.

## Clean up

None. Keep `02-discovery-plan.md`: the next lab compares it with what the call actually revealed.

## Model answer (key parts)

**Hypotheses**

| # | Hypothesis | How the call tests it | What would refute it |
|---|---|---|---|
| H1 | Status ("where is my shipment?") tickets are the largest single ticket type | Ask for ticket counts by category from HelpDesk Cloud | Status tickets are a small share, under about 15% |
| H2 | Agents look up status in more than one system for each ticket | Ask Priya to walk through yesterday's last status ticket | One screen shows everything the agent needs |
| H3 | The cost is mainly agent time, not wrong answers | Ask how long a status ticket takes and how often replies are corrected | Handling is quick but errors and complaints are frequent |

**Agenda email (summary)**

> Subject: Discovery call, Tuesday, 45 minutes
> Goals: understand how status questions are handled today, where time goes, and what a good result would look like.
> 1. Introductions and goals (5 min) 2. Walk-through of a recent status ticket, ideally by a team lead or agent (15 min) 3. Volumes, handling time and backlog (10 min) 4. Systems, data access, security review and timing (10 min) 5. Next steps and owners (5 min).
> Could Priya or an agent who handles these tickets join? If your policy allows, please share 10 to 20 sample tickets with names, phone numbers and addresses removed, through a channel your IT team approves. I'll take notes; Vikram will cover any commercial questions.

**Twelve questions (examples)**

Open: (1) Walk me through the last status ticket you handled yesterday (H2). (2) What happens when a customer emails about a late shipment? (H2) (3) How do agents decide what to write in the reply? (H3) (4) What would a good week look like for your team? (none)

Numbers: (5) How many tickets a month arrive, and what share are status questions? (H1) (6) How long does a status ticket take, and where is that measured? (H3) (7) How big is the backlog on a busy day? (H1) (8) How is customer satisfaction measured, and what is it today? (H3)

Constraints and decisions: (9) Which system is the source of truth for shipment status, and who owns it? (H2) (10) What approvals are needed before a vendor can read ticket or tracking data? (none) (11) When are system changes frozen, for example around peak season? (none) (12) Who would decide whether a pilot goes ahead, and when is budget planned? (none)

**Rewrite example**

- Before: "Agents spend too long on status lookups, right?"
- After: "Where does an agent's time go on a status ticket?"
