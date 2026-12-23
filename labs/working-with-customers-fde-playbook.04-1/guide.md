# Lab: Draw the pilot's data flow and answer a security questionnaire

**Goal:** prepare the four documents Saffron Freight's security lead needs before the pilot can touch real data: a week-one plan, a labelled data-flow diagram, honest answers to a twelve-question security questionnaire, and a data-handling note.

**Where and cost:** your private `fde-playbook` folder of Markdown documents (or a private GitHub repository). About 35 minutes. Nothing to install and nothing to pay. If you want to preview the diagram, any Markdown editor with Mermaid support works (GitHub renders Mermaid in Markdown files), or use any drawing tool and export an image.

**Before you start:** have your `03-pilot-scope.md` from the scoping lab open; you will reuse its milestones and assumptions.

Saffron Freight, Aster AI, HelpDesk Cloud, TrackOne and every person below are fictional. All data is synthetic.

## The case material

**The pilot (from your scope document).** Aster AI's assistant drafts replies to "where is my shipment?" (WISMO) tickets. Agents approve or edit every draft before it is sent. 40 agents in Pune, 6 weeks. Internal facing only: no customer talks to the assistant.

**Systems.**

| System | What it is | How the pilot reaches it |
|---|---|---|
| HelpDesk Cloud | Saffron's SaaS ticket system (email and web chat) | Webhooks for new tickets; REST API to read a ticket and create a draft |
| TrackOne | Saffron's internal shipment tracking system | REST API, OAuth 2.0 client credentials; read only |
| Aster AI service | The assistant platform; inference runs in a cloud region the customer chooses | Saffron chooses the region during setup |
| Pilot logs | Aster AI's log store for prompts, outputs and tool calls | Same region as the service |
| Saffron SSO | Saffron's single sign-on for staff | Agents and named engineers sign in through it |

**Fields the pilot could use** (from the ticket export): ticket id, created time, channel, category, ticket text, customer name, customer phone, customer email, delivery address, shipment number, language. From TrackOne: shipment status, last scan location, promised date.

**People at Saffron Freight.** Meera Iyer, VP Customer Support (champion). Anil Desai, IT platform manager (systems and access). Fatima Sheikh, information security lead (owns the review). Priya Menon and Kunal Shah, team leads.

**At Aster AI.** Vikram Rao, account executive (contract). The Aster AI security team answers certification and contract questions. Aster AI holds a SOC 2 Type II report and an ISO/IEC 27001 certificate. Under the contract, customer data is not used for model training; the setting must be confirmed per workspace.

**Fatima's email.** "Before any real ticket goes to your service, I need a data-flow diagram with every flow labelled, answers to the twelve questions below, and a data-handling note. Please mark which answers are facts and which are plans."

## Step 1: Write the week-one plan

1. In your `fde-playbook` folder, create `04-week-one.md`.
2. Add a heading `## Access requests` and a table with the columns **What**, **Owner at customer**, **Due**, **Status**.
3. Add at least six rows: SSO accounts, VPN (or confirmation none is needed), HelpDesk Cloud sandbox with API access, TrackOne read-only API client for the test environment, a redacted ticket export, and the security review kick-off.
4. Add `## Environments` with three bullets: where you build (sandbox), what data you use (redacted copy), and the system of record for shipment status (TrackOne).
5. Add `## Working agreements` with five bullets: channels, meeting cadence, change windows, who approves deployments, on-call. Give each an owner and a date by which it is agreed.

## Step 2: Draw the data-flow diagram

1. Create `04-data-flow.md` with a heading `# Saffron Freight pilot: data flow`.
2. Draw every system from the table above, plus the redaction step: part of the Aster AI service, in Saffron's region, which masks names and phone numbers in the ticket text before the model sees it. Use Mermaid, or draw it in any tool and save it as `04-data-flow.png` in the same folder.
3. Label **every** arrow with four things: the data that moves, encryption in transit, where it is stored, and who can access it.
4. Draw a box or a note for the residency boundary: the cloud region Saffron chooses.

A starting point you can paste and complete:

```mermaid
flowchart LR
  A[Agent browser] -->|"login via Saffron SSO; TLS"| H[HelpDesk Cloud]
  H -->|"new-ticket webhook: raw ticket text, masked before the model sees it; TLS; signed"| X["Redaction (Aster service, in-region)"]
  X -->|"???"| S[Aster AI service]
  S -->|"???"| T[TrackOne API]
  S -->|"???"| L[(Pilot logs)]
  S -->|"???"| H
```

Expected result: a diagram in which no arrow says only "data" or has no label.

## Step 3: Answer the security questionnaire

Create `04-security-answers.md`. Copy the twelve questions, answer each in two or three sentences, and end each answer with a mark: **[Fact]**, **[Plan: date]** or **[To confirm with Aster AI security]**.

1. **Data storage location.** Where is Saffron data stored and processed?
2. **Encryption in transit and at rest.** How is data protected on the network and in storage?
3. **Model training.** Is Saffron data used to train or improve AI models?
4. **Retention and deletion.** How long is pilot data kept, and how is it deleted?
5. **Access control and SSO.** Who can access the pilot and its data, and how do they sign in?
6. **Logging of prompts and outputs.** What is logged, where, for how long, and who can read it?
7. **Subprocessors.** Which third parties process Saffron data?
8. **Incident notification.** How and when will Saffron be told about a security incident?
9. **Prompt injection.** How does the design limit harm from instructions hidden in tickets?
10. **Penetration testing.** Is the service penetration tested, and can Saffron see a summary?
11. **Certifications.** Which security certifications or reports does Aster AI hold?
12. **Data residency.** Can all processing stay in a region Saffron chooses?

Rules: never write "yes" to a control that does not exist yet; route certification, subprocessor and contract questions to Aster AI's security team; do not quote legal deadlines.

## Step 4: Write the data-handling note

1. Create `04-data-handling.md`.
2. Add a table with the columns **Field**, **Classification**, **Used?**, **Masking**. Fill one row per field in the case material. Use Saffron's classification levels if you know them; otherwise use public, internal, confidential, personal and mark them "to confirm with Fatima".
3. Below the table, write five lines: where data is stored, how long, how it is deleted, who confirms deletion, and what the AI provider may do with prompts.
4. Add one line: "Formal approvals (DPA, legal sign-off) are handled by Saffron's and Aster AI's legal teams."

## Check your work

- `04-week-one.md` has at least six access requests, each with an owner at Saffron and a due date, plus environments and five working agreements.
- Your data-flow diagram shows HelpDesk Cloud, the redaction step, the Aster AI service, TrackOne, the pilot logs and SSO, and every arrow states data, encryption, storage and access.
- `04-security-answers.md` has twelve answers, each marked fact, plan or to confirm, with no "yes" to a control that does not exist.
- `04-data-handling.md` classifies every field, excludes the ones the pilot does not need, and states storage, retention and deletion.
- Compare with the model answer below and fix any gap.

## Clean up

Nothing to clean up. Keep all four documents: the integration lab in the next section builds on the data-flow diagram.

## Model answer (key parts)

**Week one (extract).**

| What | Owner at customer | Due |
|---|---|---|
| SSO accounts for FDE and one Aster AI engineer | Anil Desai | Day 1 |
| HelpDesk Cloud sandbox with API access | Anil Desai | Day 2 |
| Security review kick-off | Fatima Sheikh | Day 3 |
| TrackOne read-only client, test environment | Anil Desai | Day 4 |
| Redacted export of 200 WISMO tickets | Meera Iyer | Day 4 |
| Two agents for early feedback | Priya Menon, Kunal Shah | Day 5 |

The due dates are targets. The scope document's assumption stays the outer limit: HelpDesk Cloud and TrackOne read access by day 5.

**Data-flow diagram.**

```mermaid
flowchart LR
  subgraph R["Cloud region chosen by Saffron"]
    X["Redaction (Aster service, in-region)"]
    S[Aster AI service]
    L[(Pilot logs)]
  end
  A[Agent browser] -->|"login via Saffron SSO; TLS; agents only"| H[HelpDesk Cloud]
  H -->|"webhook: raw ticket text + shipment no., masked before the model sees it; TLS; HMAC-signed; not stored"| X
  X -->|"masked ticket text + shipment no.; in-region; not stored beyond logs; Aster service only"| S
  S -->|"shipment no. in, status out; TLS; OAuth token, shipments.read; not stored"| T[TrackOne API]
  S -->|"prompts, outputs, tool calls; encrypted at rest; agreed retention; named engineers"| L
  S -->|"draft reply; TLS; saved in ticket; agent approves before sending"| H
```

**Questionnaire (extract).**

- *Q3 Model training:* "Under the Aster AI contract, customer data is not used to train models. We will confirm the workspace setting for Saffron in writing." [To confirm with Aster AI security]
- *Q4 Retention:* "Pilot data and logs are kept until the readout plus an agreed number of days, then deleted by Aster AI; Saffron IT receives written confirmation. The exact period is agreed by week 2." [Plan: week 2]
- *Q9 Prompt injection:* "The assistant's tools are read-only except one that creates a draft. It cannot send, refund or change records; an agent reviews every draft and sends it from HelpDesk Cloud. Ticket text is treated as untrusted input." [Fact for the design; Plan: tested in week 3]
- *Q11 Certifications:* "Aster AI holds a SOC 2 Type II report and an ISO/IEC 27001 certificate. Our security team will share the report under NDA." [To confirm with Aster AI security]
- *Q12 Residency:* "Inference and logs run in the cloud region Saffron selects. HelpDesk Cloud's own hosting is covered by Saffron's existing contract with that vendor." [Fact for Aster AI; to confirm for subprocessors]

**Data handling (extract).**

| Field | Classification | Used? | Masking |
|---|---|---|---|
| Ticket text | Personal (may contain names, phones) | Yes | Names and phone numbers masked by the redaction step (Aster service, in-region) before the model sees it |
| Shipment number | Personal (linkable to a person) | Yes | None (needed for lookup) |
| TrackOne status, last scan, promised date | Internal | Yes | None |
| Customer name, phone, email, address | Personal | No | Not sent |
| Language, channel, category | Internal | Yes | None |
