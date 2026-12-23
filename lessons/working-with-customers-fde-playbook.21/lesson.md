# Debugging in someone else's environment: reproduce, observe, keep a hypothesis log

Monday, 08:31. Priya Menon writes in the pilot channel: "Lots of drafts say *status unknown* this morning." On Friday everything worked. Over the weekend, something changed, and it was not in your code. You can't log in to Saffron Freight's servers, you can't read TrackOne's code, and forty agents are waiting. This is normal FDE work: debugging a system you only partly see.

## 1. Stop the harm first

Before you look for a cause, protect the users. Ask: is anything wrong reaching customers, or wasting agents' time?

- If wrong information could be sent, switch the feature off (the feature flag you built for the pilot) or fall back to the normal process.
- If the failure is safe but noisy, hide the affected drafts so agents don't have to read and discard them.

At Saffron, the drafts said "status unknown" rather than a wrong status, so no customer was misled. But agents were opening drafts that didn't help. Hiding drafts with an unknown status took one setting and gave you time to investigate calmly.

## 2. Reproduce

A bug you can reproduce is half fixed. Collect the exact input, the time, the user and the environment: ticket `HD-204411`, shipment `SF10021187`, 08:02, production. Then try to make it happen again on purpose, ideally in the test environment. If it only happens in production, find out what differs between the two.

## 3. Observe: your logs first, then theirs

Start with what you own: your service's logs and traces. Every request your code makes should carry a **correlation id**: one id per ticket that appears in every log line and is sent to the customer's system in a header such as `X-Correlation-Id`. Then one search finds the whole story of one draft.

```text
08:02:14 trackone-client  http.response    corr=c-7f3a01 status_code=200 latency_ms=184
08:02:14 status-mapper    unknown_status   corr=c-7f3a01 raw_status="in-transit"
08:02:15 drafter          draft.created    corr=c-7f3a01 status_used=UNKNOWN
```

When you need the customer's logs, ask precisely. Not "can you send the logs?", but:

> Anil, could you send the TrackOne API gateway log for client `aster-pilot-prod` between 07:50 and 08:30 IST today, especially requests with `X-Correlation-Id` c-7f3a01 and c-7f3a02? We see HTTP 200 responses but unexpected status values.

A time window, a client name and request ids turn an afternoon of searching into five minutes for them.

## 4. Keep a hypothesis log

A **hypothesis log** is a short table you keep while debugging: each possible cause, the evidence for and against it, the test you ran, and the result. It stops the team going in circles, shows the customer you are working methodically, and makes handover easy if someone else takes over.

| Hypothesis | For | Against | Test | Result |
|---|---|---|---|---|
| Expired OAuth secret | Secret expires soon (warning in log) | Tokens issued fine; no 401s | Count 401 responses | Refuted |
| Proxy or firewall change | Weekend change window | All calls return 200 with a body | Check gateway log for our calls | Refuted |
| Rate limiting | Monday burst; a few 429s | 429s are under 1% and retried; unknowns are on 200s | Compare unknowns with 429s | Refuted |
| Status format changed | Unknowns only for multi-word codes; raw value `in-transit` | None | Ask Anil about weekend changes | **Confirmed** |

Notice that the right hypothesis was not the first one. Writing every idea down, with evidence, is what gets you there without guessing.

## 5. Change one thing at a time, through their process

When you find the cause, fix one thing and check the result before changing anything else. If the fix touches the customer's systems, it goes through their change process (Saffron's change board meets on Thursdays; an emergency route exists for incidents). Write down what you changed and why. At Saffron, the fix was in your own code: the status mapping now accepts both `IN_TRANSIT` and `in-transit`, and it was tested against the golden set and a sample of live responses before release.

## The usual suspects

Most failures in customer environments come from a short list. Check them early:

- **Expired or rotated credentials**: OAuth client secrets, API keys, certificates.
- **Firewall and proxy rules**: a new rule blocks your outbound calls.
- **TLS inspection**: a proxy that re-signs traffic with its own certificate your client doesn't trust.
- **Rate limits**: shared limits hit during a busy hour.
- **Schema or format changes** in their systems: a renamed field, a new status format.
- **Time zones**: timestamps in UTC on one side and IST on the other.
- **Data quality**: missing fields, duplicates, unexpected values.

## Try it

1. Think of a recent bug you worked on, at work or in a project.
2. Write its hypothesis log after the fact: at least four hypotheses, the evidence for and against each, and the test that settled it.
3. Write the precise log request you would send to another team, with a time window and request ids.

## Common mistakes

- Guessing in production: changing settings until something works, without knowing why.
- Blaming the customer's systems before you have evidence.
- Changing several things at once, so you can't tell which one helped.
- Fixing the problem without writing down the cause, so it returns next month.

## Key terms

- **Reproduce**: make a failure happen again on purpose, with known inputs.
- **Correlation id**: an id attached to one request or ticket and carried through every system it touches.
- **Hypothesis log**: a table of possible causes, evidence for and against, tests and results.
- **TLS inspection**: a proxy that decrypts and re-encrypts traffic, often with its own certificate.
