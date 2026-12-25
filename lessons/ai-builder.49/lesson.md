# Protecting data in AI apps: PII redaction, data residency and logs that don't leak

A customer writes: "My number is 98765 43210, my email is asha@example.com, and order TM-48213 arrived broken." That one message can end up in the model provider's systems, your application log, your trace store, your evaluation set and a backup. Each copy is personal data you are responsible for.

## Send less: data minimisation

The safest personal data is data you never send. **Data minimisation** means giving the model only what the task needs.

- Don't paste whole customer records into the prompt. Let the model call a tool such as `get_order(order_id)` that returns only the fields needed: status, items, delivery date.
- Drop fields the answer doesn't use (date of birth, full address, payment details).
- Use ids and placeholders where the model doesn't need the real value.

## Redact what you can: PII redaction

**PII** (personally identifiable information) is data that identifies a person: names, phone numbers, emails, addresses, card numbers and national ID numbers such as Aadhaar or PAN in India.

**Redaction** detects these and replaces them with placeholders before the text goes further:

```text
Before: My number is 98765 43210, my email is asha@example.com
After:  My number is <PHONE>, my email is <EMAIL>
```

Tools:

- **Microsoft Presidio**, an open-source library that combines patterns, checksums and language models to detect many entity types, and anonymises them;
- **cloud PII services**, such as the PII detection in Amazon Comprehend, Azure AI Language and Google Cloud Sensitive Data Protection;
- **regular expressions** for well-structured values (emails, phone numbers, card numbers), as a fast first layer.

Apply redaction **before the prompt** (where the task allows), **before logging**, and **before adding examples to evaluation sets**. Names are the hardest to detect reliably, so test your redactor on your own data and measure what it misses.

## Provider terms

Before sending personal data to a model provider, read its data terms and check:

- whether **inputs and outputs are used for training** (business APIs commonly say no by default, but confirm it);
- how long inputs are **retained**, for example for abuse monitoring, and whether **zero data retention** is available for your account;
- whether **regional processing** is offered, and which subprocessors are involved.

Record what you found and when, because terms change.

## Data residency

Some laws, contracts and customers require data to stay in a country or region. Cloud AI platforms offer **regional endpoints** and deployments, so you can choose, for example, an India or EU region for both the model and your storage. Check that the model you want is available in that region, and that logs, traces and backups stay there too.

## Logs and traces are copies

Every log line, trace attribute and analytics event holding a prompt is another copy of personal data. Treat them that way:

- **mask** personal data before it is written;
- **restrict access** to the people who need it;
- **sample**: keep full text for a small share of requests;
- **expire**: set a retention period on log groups, trace stores and evaluation exports.

## Deletion requests

People can ask you to delete their data. In an AI app, personal data can be in more places than the main database:

| Place | What deletion means |
|---|---|
| Application database | delete or anonymise the rows |
| Vector index | delete the chunks and embeddings from their documents |
| Logs and traces | rely on masking and short retention, or delete by user id |
| Evaluation sets | remove or replace their examples |
| Backups | expire on schedule; don't restore deleted data |

Keep a written procedure and test it once.

## Worked example

```python
import re

PATTERNS = {
    "EMAIL": re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"),
    "PHONE": re.compile(r"(?:\+91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}"),
}

def redact_pii(text: str) -> str:
    for label, pattern in PATTERNS.items():
        text = pattern.sub(f"<{label}>", text)
    return text

print(redact_pii("Call 98765 43210 or write to asha@example.com"))
# Call <PHONE> or write to <EMAIL>
```

The order id stays, because the assistant needs it to look up the order through a tool that checks it belongs to this customer.

## Try it

1. Run the code above with three messages of your own, using example.com addresses.
2. Add a pattern for 16-digit card numbers and test it.
3. Write down which places in your app hold prompts (logs, traces, evaluation files) and their retention.
4. Nothing to clean up.

## Common mistakes

- Pasting whole customer records into prompts.
- Redacting the prompt but logging the raw message.
- Assuming provider terms without reading them.
- Forgetting the vector index and evaluation sets when deleting a person's data.

## Key terms

- **PII**: personally identifiable information.
- **Data minimisation**: collecting and sending only what the task needs.
- **Zero data retention**: a provider arrangement where inputs aren't stored after processing.
- **Data residency**: keeping data in a required country or region.
