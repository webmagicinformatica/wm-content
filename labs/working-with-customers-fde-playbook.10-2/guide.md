# Lab: Practise a case interview and build your story bank

**Goal:** answer a 30-minute customer case out loud using clarify, quantify, decompose, first slice, risks and measure; compare your answer with a model answer; write five STAR stories for the themes FDE interviews often cover; and link your capstone from your portfolio README.

**Where and cost:** your private `fde-playbook` folder of Markdown documents on your computer (or a private GitHub repository), plus your phone's voice recorder if you have one. About 30 minutes for the case and notes; the story bank may take longer if you want to polish it. Nothing to pay.

**Before you start:** continue in your `fde-playbook` folder; the `10-capstone/` folder from the capstone lab should be finished. The insurer in the case prompt is fictional. If a friend can play the interviewer, give them the prompt and the "Interviewer's facts" below, and ask them not to show you the model answer.

## The case prompt

> "Kaveri Health Insurance, a mid-size insurer, wants to use AI to speed up claims intake. You have 30 minutes. How would you approach it?"

**Interviewer's facts** (give them only when asked; if you practise alone, read them only when you reach the quantify step):

- Intake means: a claim arrives (email with attachments or the partner portal), is registered, checked for completeness, and routed to an assessor.
- About 40,000 claims a month; about 60% arrive by email with PDFs or photos, the rest through the portal as structured forms.
- An intake clerk takes a median of 12 minutes per emailed claim and 4 minutes per portal claim. There are about 70 intake clerks.
- About a quarter of emailed claims are incomplete on arrival, and chasing the missing documents is what delays customers most.
- Claims data includes health information; the insurer's compliance team must approve any new processing.
- The insurer already uses a document storage system with an API, and its claims system has a REST API for registering claims.

## Step 1: Answer the case out loud (30 minutes)

1. Set a 30-minute timer and start recording on your phone if you can.
2. Say each step's name before you begin it, so the listener can follow: clarify, quantify, decompose, first slice, risks, measure.
3. Ask at least three questions before you propose anything. If nobody can answer, state an assumption out loud and carry on.
4. Leave the last five minutes for risks and measurement. Stop when the timer ends, even if you are not finished.

## Step 2: Write your case notes

1. Create `10-case-notes.md` with the heading `# Case practice: claims intake at an insurer`.
2. Add these sections and fill them from memory and the recording:

```markdown
## My structure (one line per step)
## Questions I asked, and the answers or assumptions
## How I decomposed the problem
## My first slice, and why
## Risks I named
## How I would measure it (metrics, guardrails, stop rule)
## Comparison with the model answer
## Two improvements for next time
```

3. Listen to your recording once. Note any silence longer than about ten seconds and any place you jumped ahead.
4. Read the model answer at the end of this guide, fill in the comparison and write two specific improvements ("Ask for the split between email and portal before decomposing", not "be more structured").

## Step 3: Write your story bank

1. Create `10-story-bank.md` with the heading `# Story bank`.
2. For each prompt below, write one true story from work, an internship, a college project or a personal project, using this template:

```markdown
## <Theme>: <short title>
- Situation (1 to 2 sentences):
- Task (1 sentence):
- Action (most of the answer, in "I" statements):
- Result (what changed, with a number you can explain if you have one):
- What I learned:
- Likely follow-up questions:
```

3. The five prompts:
   1. **Difficult stakeholder.** "Tell me about a time you worked with someone who disagreed with your approach or resisted a change."
   2. **Saying no.** "Tell me about a time you said no to a request from a customer, user or manager. What did you offer instead?"
   3. **Production incident.** "Describe an incident or outage you handled. How did you find the cause, and how did you keep people informed?"
   4. **Learning a domain fast.** "Tell me about a time you had to learn a new business area or technology quickly to deliver something."
   5. **Feedback to a product team.** "Tell me about a time you turned a recurring problem into feedback or a change for a product, tool or process."
4. If a story has no number, describe the result honestly in words. Never invent a figure.
5. Read two stories aloud with a two-minute timer and cut the situation until the action is the longest part.

## Step 4: Update your portfolio README

1. Open (or create) `README.md` at the top of your `fde-playbook` folder or repository.
2. Add `## Capstone: Lotus Care Clinics (fictional case)` with one sentence on the problem and links to the readout, the scope and the evaluation report in `10-capstone/`.
3. Add `## Selected documents` with your three best Saffron Freight documents (for example the scope, the integration design and the business case), each with a one-line description of what it shows.
4. Add one line at the top: "All companies, people and data in these documents are fictional."

## Check your work

- [ ] `10-case-notes.md` shows all six steps, the questions you asked, your first slice and how you would measure it.
- [ ] The notes include a comparison with the model answer and two specific improvements.
- [ ] `10-story-bank.md` has five STAR stories, one per theme, each with a result that says what changed.
- [ ] No story contains a number you could not explain if asked.
- [ ] The portfolio README links the capstone and your best documents with one-line descriptions.

## Clean up

Nothing to clean up. Delete the recording from your phone if you do not want to keep it, and keep everything else for your portfolio and interview preparation.

## Model answer (key parts)

**Clarify (about 4 minutes).** "When you say faster intake, do you mean the time until a claim is registered, or the time until an assessor can start? Who does the work today, and where do claims come from? Is the goal cost, customer experience or both?" Answer: time until an assessor can start, mostly to improve the customer experience; intake clerks do the work; email and portal.

**Quantify (about 4 minutes).** 40,000 claims a month; 60% by email = 24,000 emailed claims at a median of 12 minutes; 16,000 portal claims at 4 minutes. Emailed claims take 24,000 x 12 = 288,000 minutes (4,800 hours) a month, against 16,000 x 4 = 64,000 minutes (about 1,067 hours) for portal claims. About a quarter of emailed claims, roughly 6,000 a month, are incomplete. So emailed claims, and incomplete ones in particular, are where the time and the customer pain sit.

**Decompose (about 5 minutes).** Receive the email; classify it (new claim, follow-up, other); extract fields from the form and attachments; match the policy; check completeness against the claim type's checklist; request missing documents from the customer; register the claim; route it to an assessor.

**First slice (about 5 minutes).** "For emailed claims only, the assistant extracts the key fields, checks completeness against the checklist, and drafts the request for missing documents. A clerk reviews and sends every draft and registers the claim." Why: it targets the largest time block and the main cause of delay, keeps a person in the loop, uses systems with APIs, and can be measured in weeks. Not first: automatic registration, assessment, or customer-facing chat.

**Risks (about 5 minutes).** Health data: minimum fields, processing region, no training on the data, compliance approval before real data. Wrong extraction: fields shown next to the source text for the clerk to confirm. A draft that promises coverage: drafts may only request documents, never comment on the claim's outcome. Poor photos and handwriting: send to "needs human review". Prompt injection through attachments: the assistant has no tool to register or send anything on its own.

**Measure (about 4 minutes).** Baseline from the claims system timestamps. Metrics: median intake time for emailed claims (for example from 12 to 8 minutes; agree the target with the insurer), time from arrival to complete claim, completeness-check accuracy of at least 90% on a golden set built from the insurer's own past claims, clerk acceptance of drafts. Guardrails: no coverage statements, no claim registered with wrong policy details, customer complaints not above baseline. Stop rule: accuracy under an agreed bar at the midpoint means stop or change approach.

**What lifts this answer.** Thinking aloud with a step name at each stage; one labelled assumption when a number was missing; choosing email over portal because the numbers point there; naming a trade-off ("this slice does nothing for portal claims; that's deliberate for the first six weeks").

**Strong story results look like this.** "The weekly status report I set up was still used by the team when I left, and the customer stopped asking for ad hoc updates." "Rejections for that insurer fell from about twenty a week to two or three after we added the referral check, measured from the billing system." Each says what changed and how you know.
