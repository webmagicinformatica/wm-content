# Logging prompts and responses safely: privacy, retention and sampling

A user pastes their card number into the helpdesk chat, asking why a payment failed. Another pastes an API key from a script that "doesn't work". If your service logs every prompt and answer in full, both are now in your log store, copied to backups, visible to everyone with log access and kept for as long as your logs live. Logging everything by default is a data breach waiting to happen. Logging nothing makes bad answers impossible to debug. This page is about the policy in between.

## What is in LLM content

Prompts and responses can contain:

- personal data: names, emails, phone numbers, addresses, account details;
- secrets users paste: passwords, API keys, tokens;
- confidential documents retrieved by RAG or uploaded by users;
- the model's answer, which may repeat any of the above.

Treat logged content as the most sensitive data your service stores.

## Three levels of logging

| Level | What is stored | Good for |
|---|---|---|
| Metadata only | Trace id, user or tenant id (pseudonymous), model, prompt version, tokens, latency, scores, flags | Default for all traffic |
| Redacted content | Prompt and answer with detected personal data and secrets replaced | Debugging and review where allowed |
| Full content | Exact prompt and answer | A small sample, opted-in users, or short-lived debugging with approval |

Most teams log metadata for everything, redacted content for a sample, and full content only in tightly controlled cases. Metadata plus a trace id is often enough to find a problem; content is needed to understand it.

## Redact before storage

Redact in the application or the telemetry pipeline, before the data reaches any store. Replace detected values with a label:

```python
import re

PATTERNS = {
    "CARD": re.compile(r"\b(?:\d[ -]?){13,16}\b"),
    "EMAIL": re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"),
    "PHONE": re.compile(r"\+?\d[\d ()-]{7,}\d"),
    "KEY": re.compile(r"\b(?:sk|pk)-[A-Za-z0-9_-]{16,}\b"),
}

def redact(text: str) -> str:
    for label, pattern in PATTERNS.items():
        text = pattern.sub(f"[{label}]", text)
    return text
```

Detection is imperfect. Regular expressions miss names and addresses and sometimes over-match; dedicated PII detection libraries and services catch more but still miss things. That's why redaction is one layer, combined with access control and short retention, never the only protection. The OpenTelemetry Collector can also drop or transform attributes centrally, which helps when many services send telemetry.

## Sampling

Content logging doesn't have to be all or nothing. A sampling switch decides, per request, whether content is captured:

- a fixed small percentage of traffic, redacted;
- every request that an online eval or a user flagged;
- all requests from users or tenants who opted in, for example internal testers;
- temporarily higher for one route during an incident, with an approval and an end date.

The same switch drives the OpenTelemetry content-capture setting, so traces and logs follow one policy.

## Retention and access

- **Short default retention** for content: days or weeks, not the years your metrics may keep. Metadata can live longer.
- **Restricted roles**: only the people who need content for debugging or review can read it; most engineers see metadata only.
- **Audit logs** of who viewed which content and when.
- **Deletion on request**: you must be able to find and delete a user's content when they ask, which is easier with a pseudonymous user id on every record.

## Law, contracts and providers

Match the policy to the law that applies to your users and to your contracts, for example the EU's GDPR and India's Digital Personal Data Protection (DPDP) Act. Both expect purpose limitation, minimal data and deletion. Customer contracts may forbid storing their content at all.

Your provider's terms matter too. A hosted model provider may retain prompts for abuse monitoring for a period, and options such as zero data retention may be available for some accounts. Check the provider's current data usage and retention terms; your own careful logging doesn't help if the content is kept elsewhere.

## Worked example

The helpdesk policy:

- every request: metadata with trace id, pseudonymous user id, model, prompt version, tokens, latency, guardrail flags;
- 2% of requests and all flagged ones: redacted question and answer, retained for 14 days, readable by the support-quality role;
- full content: only for internal test accounts;
- every view of content is written to an audit log.

When a user asks for deletion, a job deletes all records with their pseudonymous id.

## Try it

1. Write the three logging levels for a feature you know and decide which applies to which traffic.
2. Run the redaction function above on five sample prompts that include an email, a card-like number and a key-like string. Note what it misses.
3. Decide retention periods for metadata and content, and who can read each.

## Common mistakes

- Logging full prompts by default "just for now".
- Redacting in the dashboard instead of before storage.
- Trusting regex redaction as the only control.
- Keeping content as long as metrics.
- Forgetting the provider's own retention.

## Key terms

- **Redaction**: replacing sensitive values with labels before storage.
- **Pseudonymous id**: an identifier that links records to a user without naming them.
- **Retention**: how long data is kept before deletion.
- **Sampling switch**: the rule that decides which requests get content captured.
- **Zero data retention**: a provider option not to store prompts; availability varies.
