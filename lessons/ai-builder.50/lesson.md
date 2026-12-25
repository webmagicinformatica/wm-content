# Rules you must know: India's DPDP Act, EU AI Act basics and company AI policies

Your support assistant is ready to launch for customers in India, and a partner in Europe wants it too. Before launch, someone asks: "Which rules apply to this, and what do we have to do?" You don't need to be a lawyer to answer the first part well, but you do need to know the main laws, their dates and what they mean for an AI app.

**This is general information, not legal advice.** Laws and dates change; always check the current official texts and ask your legal team before you rely on any of it.

## India: the DPDP Act and Rules

The **Digital Personal Data Protection Act, 2023** (DPDP Act) governs digital personal data in India. The **DPDP Rules, 2025** were notified on **13 November 2025**, and the law is being phased in:

| When | What applies |
|---|---|
| 13 November 2025 | Provisions setting up the **Data Protection Board** |
| November 2026 (after 12 months) | Provisions on **consent managers** (registered platforms that help people give and withdraw consent) |
| 13 May 2027 (after 18 months, as notified) | Most duties of organisations: notice, consent, security safeguards, breach reporting and the rights of data principals |

In early 2026 MeitY consulted on shortening some of these windows, for example for Significant Data Fiduciaries. Check the current Rules for any change before you plan around these dates.

Under the Act, the organisation that decides why and how data is processed is the **data fiduciary**, and the person the data is about is the **data principal**.

### What that means for an AI app

- **Notice and purpose**: tell people, in clear language, what personal data you collect, why, and how they can exercise their rights. If chats are stored or used to improve the service, say so.
- **Consent or another lawful basis**: process personal data for the stated purpose with valid consent, or under one of the legitimate uses the Act allows.
- **Reasonable security safeguards**: access control, encryption, masking in logs, and limits on who can read transcripts.
- **Breach reporting**: if personal data is breached, inform the Board and the affected people as the Rules require.
- **Rights requests**: handle requests to access, correct and erase data, which in an AI app includes logs, traces, vector indexes and evaluation sets.

## The EU AI Act

The **EU AI Act** regulates AI systems by **risk level**. It applies to AI systems placed on the EU market or used in the EU, wherever the provider is based.

| Risk level | Examples | What applies | From |
|---|---|---|---|
| Unacceptable (banned) | Social scoring, manipulative techniques that cause harm, some biometric uses | Prohibited | 2 February 2025 |
| General-purpose AI models | Large models offered to many users | Duties for model **providers**: documentation, copyright policy, training data summary | 2 August 2025 |
| High-risk | AI used in hiring, credit scoring, education, essential services, or as safety parts of products | Risk management, data governance, human oversight, logging, registration | Moved by the 2026 **Digital Omnibus** to **2 December 2027** (stand-alone systems) and **2 August 2028** (systems embedded in regulated products) |
| Limited risk (transparency, Article 50) | Chatbots, AI-generated content | Tell people they are interacting with an AI; mark synthetic content | **2 August 2026** (the Omnibus gave generative systems already on the market until 2 December 2026 for marking) |
| Minimal risk | Spam filters, most internal tools | No specific duties | — |

### Where a business chatbot sits

Most customer support assistants and internal copilots are **not high-risk**. They still need **transparency** (a clear "you're chatting with an AI assistant" label), they must not be used for banned purposes, and the GDPR still applies to any personal data they process. The picture changes if the same model is used to screen job applicants or decide on credit: that use can be high-risk.

## Company AI policies

Laws set the floor. Most companies add an **AI policy** that turns them into daily rules. A useful one-page policy covers:

- **Approved tools** and accounts (for example, only company accounts with business data terms).
- **Data classes**: which data may go into which tools (public, internal, confidential, personal, never).
- **Human review**: which outputs must be checked by a person before use or before reaching a customer.
- **A register of AI systems**: what each system does, its data, its model and provider, its risk level and its owner.
- **Sign-off**: who approves a new AI feature (product, security, legal, data protection), and how incidents are reported.

## Worked example: a launch checklist

For the support assistant:

1. Notice updated to mention the AI assistant, chat storage and retention.
2. "AI assistant" label on the chat window and on answers.
3. PII masked in logs; transcripts expire on schedule.
4. Deletion procedure covers database, index, logs and evaluation sets.
5. Breach response plan names who informs whom.
6. Entry in the AI system register, with risk level "limited", and sign-off recorded.

## Try it

1. Write the one-page AI policy for a small team using the headings above.
2. Add your own assistant to a simple AI register table.
3. Find the official DPDP Rules and the EU AI Act text, and note the dates as they stand today.
4. Nothing to clean up.

## Common mistakes

- Assuming a chatbot is high-risk (or that no rules apply because it isn't).
- Forgetting that logs and vector indexes are in scope for erasure requests.
- No AI label on answers.
- Relying on a summary like this one instead of the current official text.

## Key terms

- **Data fiduciary / data principal**: the organisation that decides on processing, and the person the data is about.
- **Consent manager**: a registered platform that helps people manage consent under the DPDP framework.
- **General-purpose AI model**: a model that can serve many tasks, with duties for its provider under the EU AI Act.
- **AI register**: a company's list of its AI systems, owners and risk levels.
