# Capstone brief: a full engagement from brief to readout

A new email arrives from your account executive: "Lotus Care Clinics want to talk about AI for their billing team. Discovery call on Thursday. Can you lead it?" This time there is no step-by-step lab for each stage. You take one engagement from the first brief to the executive readout on your own, and the result becomes the strongest piece in your portfolio.

## The capstone customer

**Lotus Care Clinics** is a fictional chain of 40 outpatient clinics in South India. Before a claim goes to an insurer, a billing team of 25 people checks it: are the documents attached, do the diagnosis and procedure codes match the bills, does the policy cover the treatment? They handle about 9,000 claims a month, and about 12% are still rejected by insurers on the first submission, mostly for missing documents or code mismatches. Every rejection means rework, delayed payment and sometimes an unhappy patient.

The first request will sound familiar: "Can AI check our claims?" Your job, as at Saffron Freight, is to find the real problem behind the request and prove a small, safe solution.

## What is different from Saffron Freight

| | Saffron Freight | Lotus Care Clinics |
|---|---|---|
| Users | Support agents answering customers | Billing staff checking claims before submission |
| Data | Ticket text and shipment status | Patient names, diagnoses, treatments, policy numbers |
| Cost of a mistake | A wrong status in a reply, caught by an agent | A rejected or wrongly paid claim: money, delay and trust |
| Sensitivity | Personal data in tickets | Health data, which is sensitive personal data |

Three differences shape the whole engagement:

- **Health data is sensitive personal data.** Data minimisation, masking, where data is processed and who can see it come first, not last. Expect a privacy or compliance officer in discovery, and expect the security review to take longer. Check obligations with the customer's legal and compliance teams; you do not interpret the law yourself.
- **Mistakes cost money and trust.** An assistant that flags a claim wrongly wastes a billing executive's time; one that misses a problem lets a rejection through. Your metrics and guardrails need both directions.
- **The users are billing staff.** They know insurance codes and insurer rules far better than you do. Their examples, not yours, make the golden set.

## The deliverables

Each deliverable maps to a stage of the lifecycle you have practised:

| Stage | Deliverable |
|---|---|
| Discovery | Discovery plan and notes; problem statement |
| Scope | Pilot scope with baseline, metrics, guardrails and kill criteria |
| Data and security | Data-flow diagram, data-handling note, answers to six security questions |
| Build and prove | Golden set of 15 cases with a rubric; evaluation report |
| Communicate | Demo run-of-show |
| Readout and handover | Executive readout with a recommendation; one-page handover outline |

The lab guide gives you the brief, a discovery call transcript, a description of the sample data, the security questions, the example claims and sample assistant outputs. Everything in it is fictional and synthetic.

## How it is judged

The lab guide ends with a scoring checklist, the same kind of list a hiring manager uses when reading a candidate's work: is the problem stated in the customer's terms, is there a measured baseline, are the kill criteria specific, does the data-handling note minimise health data, does the evaluation report say what failed, does the recommendation follow from the evidence? Aim for at least 80%, and fix the gaps before you call it finished.

## Make it a portfolio piece

The capstone is meant to be shown. Keep it shareable:

- Use only the fictional names and synthetic data from the guide; say at the top that the case is fictional.
- Never paste real patient data, real claim documents or anything from an employer or client.
- Put the documents in one folder with a short README: the problem, what you produced, and what you would do next.

A hiring manager can read your scope document and readout in ten minutes and see how you think. That is more convincing than a list of tools.

## Try it

1. Read the Lotus Care Clinics figures above and write the problem as you understand it today in two sentences.
2. List five questions you would ask in the discovery call, at least one each for billing staff, IT and the privacy officer.
3. Create an empty `10-capstone/` folder with one file per deliverable, ready for the lab.
4. Nothing else was created, so there is nothing to clean up.

## Common mistakes

- **Copying the Saffron documents and changing the names.** The data, users and risks are different; the scope must be too.
- **Leaving privacy to the end.** With health data, the data-handling note shapes the design from the first day.
- **A golden set of easy cases.** Include the missing documents and code mismatches that actually cause rejections.
- **Publishing anything confidential.** Only the guide's fictional material belongs in your portfolio.

## Key terms

- **Capstone**: a final project that brings every stage of the engagement together.
- **Claim rejection**: an insurer refusing a claim, often for missing documents or mismatched codes.
- **Sensitive personal data**: personal data that needs extra protection, such as health information.
- **Data minimisation**: using only the data the task needs.
- **Portfolio piece**: work you can show an employer, with nothing confidential in it.
