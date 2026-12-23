# Passing the security review: questionnaires, diagrams and honest answers

Fatima Sheikh, Saffron Freight's information security lead, sends you a spreadsheet with a hundred and forty questions. The pilot cannot touch real data until she signs off. A security review is not an obstacle to get around: it is the customer doing their job, and a well-prepared FDE can turn it into a trust-building step.

## What a security review asks for

Enterprise customers review every new vendor and integration. Expect:

- **A security questionnaire**, often based on a standard industry template, sometimes with the customer's own questions added. Topics: data storage, encryption, access control, logging, incident response, subprocessors, testing and certifications.
- **Architecture and data-flow diagrams** showing every system and connection.
- **Independent reports**, such as a SOC 2 report or an ISO/IEC 27001 certificate. These are held by your company (here, Aster AI, which holds a SOC 2 Type II report and an ISO/IEC 27001 certificate), not by the pilot. Your security team shares them, usually under a non-disclosure agreement.
- **AI-specific questions** about models, prompts and outputs.

## The data-flow diagram reviewers want

Reviewers start with the diagram. It shows every system, and every arrow is labelled with four facts:

1. **What data** moves (for example, "raw ticket text; masked before the model sees it").
2. **How it is encrypted** in transit (TLS) and at rest.
3. **Where it is stored** when it arrives, and in which region.
4. **Who can access it** there.

For the Saffron pilot:

| From | To | Data | Encryption | Stored | Access |
|---|---|---|---|---|---|
| Agent's browser | HelpDesk Cloud | Login, ticket views | TLS; Saffron SSO | HelpDesk Cloud (Saffron's tenant) | Saffron agents |
| HelpDesk Cloud | Redaction (Aster service, in-region) | Raw ticket text; masked before the model sees it | TLS | Not stored | Aster AI service only |
| Redaction (Aster service, in-region) | Aster AI model | Masked ticket text | Stays inside the region | Not stored beyond logs | Aster AI service only |
| Aster AI service | TrackOne API | Shipment number; status returned | TLS; read-only OAuth token | Not stored | Pilot service identity |
| Aster AI service | Pilot logs | Prompts, outputs, tool calls | Encrypted at rest | Region Saffron approved, agreed retention | Named Aster AI and Saffron engineers |
| Aster AI service | HelpDesk Cloud | Draft reply | TLS | Ticket record | Agent approves before sending |

An unlabelled arrow becomes a follow-up question, and each follow-up can cost days.

## AI-specific questions

Prepare clear answers to these:

- **Does the model provider keep or train on data?** For Aster AI: customer data is not used for training, per the contract and settings; confirm with Aster's security team.
- **Where does inference run?** The cloud region where the model processes prompts. Aster AI runs inference in a region the customer chooses.
- **How are prompts and outputs logged?** What is logged, where, for how long, and who can read it.
- **How are prompt injection and harmful output handled?** For this pilot: the assistant's tools are read-only, the only write action creates a draft, and an agent approves every reply.

## Answer honestly and precisely

| Weak answer | Strong answer |
|---|---|
| "Yes, fully encrypted." | "TLS in transit; encrypted at rest in the pilot log store." |
| "We never store data." | "Prompts and outputs are logged for the agreed retention period, then deleted." |
| "Certified, of course." | "Aster AI's SOC 2 Type II report is available from our security team under NDA." |
| "Yes" (to a control not built yet) | "Planned: ready by week 2; we will confirm in writing." |

Rules of thumb:

- "We don't know yet; here is when we will" beats a wrong "yes". A false yes, found later, can end the review and the relationship.
- Mark each answer as **fact**, **plan** (with a date) or **to confirm**.
- Route contract, legal and certification questions to your company's security team. Do not improvise them.
- Keep a list of every control you promised, and check it before go-live.

## Start early

A review can take weeks, and it is often the longest item on the plan, longer than the build. Book the kick-off with the customer's security team in week one, send the draft diagram as soon as you have it, and add the review as a dependency in the scope document.

## Worked example

Question: "Is customer data used to train AI models?" A weak answer is "No." A strong answer is: "Under the Aster AI contract, customer data is not used for model training. The setting is confirmed for Saffron's workspace. Our security team will send the relevant contract clause." Status: fact, confirmed by Aster security.

## Try it

1. Draw the data-flow diagram of a system you know, with every arrow labelled with data, encryption, storage and access.
2. Write answers to three questions: training on data, where inference runs, and how prompts are logged.
3. Mark each answer as fact, plan or to confirm.

## Common mistakes

- **Diagrams with unlabelled arrows**, or missing systems such as logging and monitoring.
- **Promising controls that don't exist** to speed things up.
- **Starting the review after the build**, so the pilot waits weeks for sign-off.
- Answering certification or contract questions yourself instead of routing them.

## Key terms

- **Security questionnaire**: a list of questions a customer uses to assess a vendor's security.
- **Data-flow diagram**: a diagram of systems and the data moving between them.
- **SOC 2 report**: an independent auditor's report on a service organisation's controls.
- **ISO/IEC 27001**: an international standard for information security management systems; companies can be certified against it.
- **Inference**: running a model to produce an output from an input.
