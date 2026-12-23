# Handling customer data: classification, minimisation and residency

Saffron Freight sends you a sample export for the pilot. It holds ticket text, customer names, phone numbers, delivery addresses and shipment numbers. Before you open it, ask: what is this data, and what am I allowed to do with it? Three habits answer that question: classify the data, take the minimum, and keep it where it must stay. Then get the approvals in writing.

## Classify first

Most companies sort data into a few levels, and each level has rules for who may see it, where it may be stored and how it is shared. A common set:

| Level | Meaning | Saffron Freight example |
|---|---|---|
| Public | Published anyway | List of service cities |
| Internal | For staff only | A team's shift rota |
| Confidential | Would harm the business if leaked | Contract rates, ticket volumes |
| Personal data | Identifies a person, directly or indirectly | Name, phone number, address, a shipment number linked to a person |
| Sensitive personal data | Needs extra care (definitions vary by law and policy) | Health or financial details, if they appear in a ticket |

Do not invent your own scheme. Ask the customer for their data classification policy and use their names for the levels. Fatima Sheikh, Saffron's information security lead, is the person to ask.

## Minimise

Take only what the pilot needs:

- **List the fields the use case needs.** To draft a "where is my shipment?" reply, the assistant needs the ticket text, the shipment number and the status from TrackOne. It does not need the customer's home address or payment details.
- **Mask or remove personal details** where you can. Names and phone numbers inside free text can be replaced with placeholders (`[NAME]`, `[PHONE]`) before the text reaches the model.
- **Prefer synthetic or redacted samples for development.** Real data waits until the approved pilot environment exists.

Minimisation also makes the security review shorter: fewer fields means fewer questions.

## Where data may go

Three things decide where data may travel and be stored:

1. **Residency rules**: requirements that data stays in a country or region. They can come from law, from regulators or from the customer's own policy.
2. **The customer's contracts**: Saffron's contracts with its own business clients may limit where their data goes.
3. **Laws**: in India, the Digital Personal Data Protection Act 2023 (DPDP Act); the DPDP Rules were notified in November 2025 and are being phased in over about 18 months. For people in the European Union, the GDPR applies. These laws are detailed and still being applied in practice, so you do not interpret them yourself: check with the customer's legal and security teams.

One question always comes up with AI: **will the AI provider store prompts and outputs, or train on them?** The answer depends on the contract and on the product's settings. For Aster AI, customer data is not used for model training under the contract; confirm the exact terms with Aster's security team, and write the answer in the data-handling note.

## The pilot's data path

```
HelpDesk Cloud --raw ticket text--> Redaction step --masked text--> Aster AI model
       ^                          (Aster service)                        |
       +------------------ draft reply for the agent to review ----------+
        (redaction and model both inside the cloud region Saffron approved)
```

The redaction step is part of Aster AI's service and runs in the approved region, so the raw text never leaves that boundary and the model only ever sees the masked version.

The boundary around all three steps is the residency boundary. If any step would cross it (a logging tool in another region, for example), that is a question for the security review.

## Retention and deletion

Agree, in writing:

- **How long** pilot data is kept (for example, until the readout plus an agreed number of days).
- **How it is deleted**: which stores, who deletes, and how deletion is confirmed.
- **What happens to logs** of prompts and outputs, which are easy to forget.

## Who signs

A **data processing agreement (DPA)** and the customer's formal approvals are signed by legal teams, not by the FDE. Your job is to give them accurate facts: which fields, where they flow, where they are stored, for how long, and who can see them. A short data-handling note does this well:

```
Data-handling note: Saffron Freight WISMO pilot
Fields used: ticket text (masked), shipment number, TrackOne status
Fields excluded: customer address, phone, email, payment details
Classification: personal data (Saffron policy level: Confidential)
Masking: names and phone numbers replaced by the redaction step before the model sees the text
Storage: Aster AI service in the region Saffron approved
Retention: until readout + agreed days; prompt logs the same
Deletion: Aster AI deletes; Saffron IT confirms in writing
AI training: not used for training, per contract and settings (confirm with Aster security)
```

## Try it

1. Take any dataset you work with and write its fields in a list.
2. Classify each field with a level from the table above.
3. Mark the fields a single, specific use case truly needs; strike out the rest.
4. Write a five-line data-handling note: fields, masking, storage, retention, deletion.
5. If you copied any real data to do this, delete the copy.

## Common mistakes

- **Pasting customer data into a personal AI tool** to test a prompt. Use only the service the customer approved.
- **Test files in email**: they end up in inboxes and backups you cannot delete.
- **"Temporary" copies that live forever**: keep a list of every copy and delete each one at the end.
- Taking every field "in case it helps", and assuming the AI provider's defaults without reading the contract.

## Key terms

- **Data classification**: sorting data into levels with handling rules.
- **Minimisation**: collecting and using only the data a purpose needs.
- **Data residency**: where data is stored and processed, often limited to a country or region.
- **DPA (data processing agreement)**: the contract that sets how a vendor processes a customer's personal data.
- **Retention**: how long data is kept before it is deleted.
