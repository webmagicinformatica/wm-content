# Integration patterns: APIs, webhooks, files and queues

A new ticket arrives in Saffron Freight's ticket system. Within seconds, the assistant should start drafting a reply for the agent. But how does it find out that the ticket exists, and how does it get the shipment status? Every customer integration answers those questions with one of four patterns, and each pattern has its own failure modes.

## The four patterns

| Pattern | How it works | Strength | Risk |
|---|---|---|---|
| Poll a REST API | You call the system on a schedule: "anything new since 10:05?" | You control the pace; simple to reason about | Delay between polls; wasted calls; rate limits |
| Webhooks | The system calls your endpoint when something happens | Near real time; no wasted calls | You must verify, answer fast, and handle retries and duplicates |
| Batch files | A nightly export lands in shared storage | Simple; common in older systems | Late, partial or malformed files; data is a day old |
| Queues and event streams | Messages wait in a broker until the receiver is ready | Decouple systems; absorb bursts | Another component to run; duplicates still possible |

## Calling REST APIs

When you call an API, you are a guest on someone else's system:

- **Rate limits**: how many calls you may make per period. Respect them, back off when you get a "too many requests" response (HTTP 429), and read any retry hint the API sends.
- **Pagination**: large results come in pages. Follow the next-page cursor or link until there are none left, or you will silently miss data.
- **Versioning**: pin the API version you built on, and watch for the vendor's change notices.

## Webhooks, done properly

1. **Verify the signature.** Most providers sign each delivery, typically with an HMAC of the raw request body using a shared secret, sent in a header. Compute the same value and compare with a constant-time function. Many providers also sign a timestamp so you can reject old, replayed deliveries. The header name and exact scheme come from the provider's documentation.
2. **Answer quickly.** Store the event (on a queue or in a table) and return a 2xx success code at once. Do the slow work, such as drafting a reply, in a background worker. If you are slow, the sender may time out and retry.
3. **Expect retries.** If the sender does not get a 2xx in time, it sends the event again. Retries are useful: they cover your short outages.
4. **Handle duplicates with an idempotency key.** Each event carries a unique id. Record the ids you have processed; if one arrives again, return success and do nothing.

```python
import hashlib, hmac

def verify(secret: bytes, body: bytes, signature: str) -> bool:
    expected = hmac.new(secret, body, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)

seen, queue = set(), []

def accept(event: dict) -> int:
    if event["event_id"] in seen:
        return 200  # duplicate delivery: already queued
    seen.add(event["event_id"])
    queue.append(event)  # a worker processes it later
    return 200
```

In production, `seen` is a database table with a unique constraint on the event id, so two workers cannot both process the same event. Store the event and its id in one transaction (an inbox table that the worker reads), or mark an id processed only after the worker finishes; otherwise a crash between "mark as seen" and "put on the queue" loses the event for good.

## Batch files

Nightly exports to storage are simple and still common in older systems. Plan for:

- **Late files**: alert if the file has not arrived by an agreed time.
- **Partial files**: compare row counts with a count the sender provides, or a trailer row.
- **Malformed rows**: quarantine bad rows and report them instead of failing the whole load.

## Queues and event streams

A queue sits between sender and receiver. The sender drops messages; the receiver takes them when ready. This decouples the two systems and absorbs bursts, such as Monday morning at Saffron, when weekend tickets arrive at once. Most queues deliver "at least once", so duplicate handling still matters.

## Write down the integration contract

Before building, agree and record:

- payload examples and the meaning of each field (and which fields can be missing);
- authentication method and credentials owner;
- rate limits, timeouts, error codes and error handling;
- retries and duplicate handling on both sides;
- who owns each side, and who to call when it breaks (for Saffron: Anil Desai, IT platform manager, for HelpDesk Cloud and TrackOne; the FDE for the Aster AI side).

## Use supported interfaces

Prefer the customer's supported, documented interfaces. Scraping screens or reading their production database directly is fragile (it breaks when they change a screen or a column), may bypass their access controls, and nobody will support it when it fails.

## Worked example

For Saffron, you choose HelpDesk Cloud webhooks for new tickets (near real time, with a poll every 15 minutes as a safety net for missed events) and direct TrackOne API calls for status lookups (one call per ticket, well within rate limits). Each choice and its reasons go into the integration contract.

## Try it

1. Pick a SaaS product you use that offers webhooks and open its webhook documentation.
2. Find how it signs deliveries, how it retries, and which field could serve as an idempotency key.
3. Write a five-line integration contract for one event type.

## Common mistakes

- **No retry or duplicate handling**, so a retried event creates two drafts.
- **Assuming fields are always present**; validate and handle missing values.
- **Building on an undocumented endpoint** you found in the browser's network tab.
- Doing slow processing before replying to a webhook.

## Key terms

- **Webhook**: an HTTP call a system makes to your endpoint when an event happens.
- **HMAC**: a hash-based message authentication code; proves a message came from someone holding the shared secret and was not changed.
- **Idempotency key**: a unique id that lets you process the same request only once, however many times it arrives.
- **Pagination**: splitting large API results into pages.
- **Integration contract**: the written agreement on payloads, auth, limits, errors and owners.
