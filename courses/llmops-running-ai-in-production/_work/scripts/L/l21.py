import sys; sys.path.insert(0, "/tmp/claude-0/s/322869351738/scratchpad")
from mk import build
KEY = "llmops-running-ai-in-production.21"
TITLE = "Logging prompts and responses safely: privacy, retention and sampling"
notes = r'''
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
'''
lines = [
 ("t1","title","A user pastes a card number into the helpdesk chat. Another pastes an API key. If you log every prompt in full, both now sit in your log store, your backups and every dashboard with log access."),
 ("t2","title","Logging everything is a breach waiting to happen. Logging nothing makes bad answers impossible to debug. The answer is a policy in between."),
 ("w1","risk","Start with what is inside LLM content. Personal data, such as names, emails and account details. Secrets that users paste, such as passwords and keys."),
 ("w2","risk","Confidential documents that retrieval adds to the prompt. And the model's answer, which can repeat any of these. Treat logged content as the most sensitive data you store."),
 ("w3","risk","And content is copied further than you think: into backups, search indexes, exported traces and the tools of anyone who helps debug."),
 ("v1","levels","There are three levels of logging. The first is metadata only: the trace id, a pseudonymous user id, the model, prompt version, tokens, latency and scores. That is the default for all traffic."),
 ("v2","levels","The second is redacted content, with personal data and secrets replaced by labels. It suits debugging and review where your policy allows."),
 ("v3","levels","The third is full content. Keep it for a small sample, users who opted in, or short-lived debugging with approval."),
 ("v4","levels","Most teams combine them: metadata for everything, redacted content for a sample, and full content only in tightly controlled cases. Metadata and a trace id find a problem; content explains it."),
 ("p1","pipeline","Here is the pipeline. A request first passes through redaction, before anything is stored."),
 ("p2","pipeline","Then a sampling switch decides whether content is captured at all: a small percentage, flagged requests, or opted-in testers. The same switch drives content capture in your traces."),
 ("p3","pipeline","The log store has a retention clock and a lock: content expires after days or weeks, and only a few roles can read it."),
 ("c1","code","Redaction can start simple. A table of patterns finds card-like numbers, emails, phone numbers and key-like strings."),
 ("c2","code","The redact function replaces each match with a label, such as card or email in square brackets, so the log still shows that something was there."),
 ("c3","code","But detection is imperfect. Patterns miss names and addresses, and dedicated detection tools still miss things. So redaction is one layer, never the only protection."),
 ("c4","code","If many services send telemetry, the OpenTelemetry Collector can also drop or rewrite sensitive attributes centrally, as a second line of defence."),
 ("a1","access","Around it, add the other layers. Short retention for content, while metadata can live longer."),
 ("a2","access","Restricted roles, so most engineers see metadata only. Audit logs of who viewed which content and when."),
 ("a3","access","And deletion on request. A pseudonymous user id on every record makes it possible to find and delete one user's data."),
 ("a4","access","In the helpdesk, that means two percent of requests and every flagged one keep a redacted question and answer for fourteen days, readable only by the support quality role."),
 ("g1","law","Match the policy to the law that applies to your users, for example the GDPR in Europe and India's DPDP Act. Both expect minimal data, a clear purpose and deletion."),
 ("g2","law","Check your contracts too, since some customers forbid storing their content. And read your provider's data retention terms, because a hosted provider may keep prompts for a period, for example for abuse monitoring."),
 ("q1","quiz","Quick question. Your team logs full prompts for every request and plans to hide personal data in the dashboard. What is wrong with that plan?"),
 ("q2","quiz","The data is already stored. Redact before storage, log metadata by default, and capture content only for a sample, with short retention."),
 ("r1","recap","So, log metadata for every request, and content only for a sample, flagged requests or opted-in users."),
 ("r2","recap","Redact before storage, and remember that redaction is imperfect, so combine it with access control and short retention."),
 ("r3","recap","Audit who views content, support deletion, and match the policy to the law, your contracts and your provider's terms."),
 ("o1","outro","Next, we'll look at SLIs, SLOs and error budgets."),
]
scenes = [
 {"id":"title","template":"title","title":TITLE,"items":["Debug bad answers without storing a breach"]},
 {"id":"risk","template":"bullets","title":"What LLM content holds",
  "items":["**Personal data**","Pasted **secrets**","**Confidential** documents","Answers that **repeat** them"],
  "cues":[("w1","personal"),("w1","secrets"),("w2","confidential"),("w2","repeat")]},
 {"id":"levels","template":"bullets","title":"Three levels of logging",
  "items":["**Metadata only**: the default","**Redacted** content: where allowed","**Full** content: sample or opt-in"],
  "cues":[("v1","metadata"),("v2","redacted"),("v3","full")]},
 {"id":"pipeline","template":"diagram","title":"A safe logging pipeline",
  "items":["Request -> Redaction","Redaction -> Sampling switch: sample, flagged, opt-in","Sampling switch -> Log store: retention, locked"],
  "cues":[("p1","redaction"),("p2","sampling"),("p3","store")]},
 {"id":"code","template":"code","title":"Redact before storage","language":"python",
  "code":"PATTERNS = {\n    \"CARD\": re.compile(r\"\\b(?:\\d[ -]?){13,16}\\b\"),\n    \"EMAIL\": re.compile(r\"[\\w.+-]+@[\\w-]+\\.[\\w.-]+\"),\n    \"KEY\": re.compile(r\"\\b(?:sk|pk)-[A-Za-z0-9_-]{16,}\\b\"),\n}\n\ndef redact(text: str) -> str:\n    for label, pattern in PATTERNS.items():\n        text = pattern.sub(f\"[{label}]\", text)\n    return text",
  "items":["Labels show **something was there**","Detection is **imperfect**"],
  "cues":[("c1","patterns"),("c2","redact")]},
 {"id":"access","template":"bullets","title":"Retention and access",
  "items":["**Short retention** for content","**Restricted roles**","**Audit logs** of views","**Deletion** on request"],
  "cues":[("a1","retention"),("a2","roles"),("a2","audit"),("a3","deletion")]},
 {"id":"law","template":"bullets","title":"Law, contracts and providers",
  "items":["**GDPR**, India's **DPDP Act**","Customer **contracts**","Provider **retention terms**"],
  "cues":[("g1","GDPR"),("g2","contracts"),("g2","provider")]},
 {"id":"quiz","template":"quiz","title":"Full prompts are logged for every request; personal data will be hidden in the dashboard. The flaw?",
  "items":["Dashboards can't display long text","The data is already stored unredacted","Metadata takes more space than content","Prompts never contain personal data"],"answer":"B",
  "cues":[("q2","stored")]},
 {"id":"recap","template":"recap","title":"Quick recap",
  "items":["**Metadata** always, **content** by sample","**Redact before storage**, plus access control","**Audit**, delete, follow law and terms"],
  "cues":[("r1","metadata"),("r2","redact"),("r3","audit")]},
 {"id":"outro","template":"outro","title":"Thanks for learning with us","items":["Next: SLIs, SLOs and error budgets"]},
]
yt = {"summary":"Prompts and answers contain personal data, pasted secrets and confidential documents, so logging them all is risky, while logging nothing makes debugging impossible. This lesson covers three levels of logging, redaction before storage, sampling, retention and access control, and matching the policy to laws such as GDPR and India's DPDP Act and to your provider's terms.",
      "hashtags":["LLMOps","DataPrivacy"],
      "tags":["logging LLM prompts","PII redaction","log retention","LLM privacy","GDPR logging","DPDP Act","sampling content capture","LLM observability","LLMOps"]}
build(KEY, notes, "Metadata always, content carefully", lines, scenes, yt, "llmops-safe-logging")
