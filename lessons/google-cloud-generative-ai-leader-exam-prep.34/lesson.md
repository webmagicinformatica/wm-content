# Privacy in practice: anonymisation, pseudonymisation and data governance

A telecom company wants to use a year of customer support chats to ground an assistant and find the most common complaints. The chats contain names, phone numbers, addresses and, sometimes, payment details customers typed in. The data team asks: can we use this at all, and if so, in what form? The answer depends on understanding the privacy risks and two techniques that are easy to confuse: anonymisation and pseudonymisation.

## Privacy risks in gen AI

- **Personal data in prompts**: staff paste customer details into a chat tool.
- **Personal data in training or grounding data**: documents and transcripts full of names and numbers are used to tune or ground a model.
- **Outputs that reveal personal data**: a model repeats a customer's details to someone else, or combines facts to reveal who a person is.
- **Data kept longer than needed**: prompts, logs and copies of data sets stay around long after their purpose has ended.

**Personal data** is any information about an identifiable person: a name, a phone number, an identity number, and also combinations, such as a date of birth plus a postcode.

## Anonymisation

**Anonymisation** removes or changes data so that a person **can no longer be identified**, by anyone, by any reasonable means. It **cannot be reversed**.

- Remove direct identifiers: names, phone numbers, account numbers.
- Generalise details: an exact birth date becomes an age band; a street address becomes a city.

Truly anonymised data is generally no longer personal data. But anonymisation is harder than it looks: rare combinations of details can still point to one person. Check the result, not only the method.

## Pseudonymisation

**Pseudonymisation** replaces identifiers with **tokens or codes**, such as "Customer 4821" instead of a name. A **separate key** links the codes back to the real people. The key is kept locked away, with tight access.

- Useful when you need to link records over time, or reverse the process later, for example to contact a customer about a fault.
- **Still personal data in law**: under laws such as the EU's GDPR, pseudonymised data is personal data, because someone with the key can re-identify people. All the usual protections still apply.

| | Anonymised | Pseudonymised |
|---|---|---|
| Can a person be identified? | No | Yes, with the separate key |
| Reversible? | No | Yes |
| Still personal data? | Generally no | Yes |
| Good for | Statistics, sharing, analysis | Linking records, follow-up |

## Tools: Sensitive Data Protection

**Sensitive Data Protection** (formerly Cloud DLP) on Google Cloud helps with both:

- **Find** sensitive data, such as names, phone numbers, card numbers and identity numbers, in text, files and tables.
- **De-identify** it:
  - **Masking**: hide some or all characters, such as showing only the last four digits of a card.
  - **Tokenisation**: replace a value with a token; some methods let an authorised holder of the key reverse it, which is pseudonymisation.
  - **Generalisation**: replace an exact value with a range or category, such as an age band.

## Governance

- **Data minimisation**: collect and use only the data the task needs.
- **Access controls**: limit who can see raw data and who can hold the key.
- **Retention limits**: delete data, prompts and logs when their purpose ends.
- **Consent and purpose**: use data only for purposes people were told about, or that the law allows.
- **Follow local law**: data protection laws differ by country, for example India's Digital Personal Data Protection Act or the EU's GDPR. Ask your privacy or legal team what applies.

## A worked example

The telecom company decides:

1. **Minimise**: only chats from the last year, and only the text of the conversation.
2. **Find and de-identify** with Sensitive Data Protection: card numbers are masked; names and phone numbers are replaced with tokens.
3. **Anonymised set** for the complaint analysis: tokens removed, details generalised to region and age band; it cannot be traced back.
4. **Pseudonymised set** for follow-up: the key sits with a small privacy team, and the data is still treated as personal data.
5. **Retention**: the raw chats are deleted after processing, following the company's policy.

## Try it

1. Write a made-up customer record: name, phone, date of birth, city, complaint.
2. Make an anonymised version: remove identifiers, generalise the rest.
3. Make a pseudonymised version: replace the name with a code, and note where the key would be kept.
4. Ask: could anyone still identify this person? Nothing to clean up.

## Exam tips

- **Anonymised**: can't identify the person, can't be reversed.
- **Pseudonymised**: tokens plus a separate key, reversible, **still personal data**.
- **Sensitive Data Protection** finds and de-identifies data: masking, tokenisation, generalisation.
- Governance: **minimise**, control access, limit retention, respect consent and local law.

## Key terms

- **Personal data**: information about an identifiable person.
- **Anonymisation**: irreversibly removing the link to a person.
- **Pseudonymisation**: replacing identifiers with codes that a separate key can link back.
- **Data minimisation**: using only the data a task needs.
