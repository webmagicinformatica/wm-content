# Lab: Work an incident: hypothesis log and customer messages

**Goal:** work a real-feeling incident from the Saffron Freight pilot: find the cause from the evidence with a hypothesis log, write the three customer messages (first notice, update, resolved), and write a one-page blameless postmortem.

**Where and cost:** your private `fde-playbook` folder of Markdown documents (or a private GitHub repository). About 35 minutes. Nothing to install and nothing to pay.

**Before you start:** continue in your `fde-playbook` folder from the earlier labs. Saffron Freight, Aster AI, HelpDesk Cloud, TrackOne and every person here are fictional; all log lines, ids and numbers are synthetic. All times are IST.

## The setting

It is the Monday of pilot week 5. The assistant drafts replies to WISMO ("where is my shipment?") tickets for 40 agents in Pune. Agents approve or edit every draft; nothing is sent automatically. When the status mapping cannot recognise a TrackOne status code, the draft says "status unknown" instead of guessing (a fix from the golden-set evaluation).

### The severity scale (from the pilot working agreement)

| Severity | Meaning | Who is told | First message | Updates |
|---|---|---|---|---|
| SEV1 | Wrong information could reach customers, or the assistant is down for all pilot agents with no workaround | Meera Iyer, Anil Desai, Priya Menon, Kunal Shah; Aster AI support and Vikram Rao | Within 30 minutes | Every 30 minutes |
| SEV2 | Major degradation with a workaround (agents can look up status themselves) | Meera Iyer, Anil Desai, Priya Menon, Kunal Shah | Within 1 hour | Every hour |
| SEV3 | Minor problem, few users affected | Priya Menon, Kunal Shah | Same day | Weekly update |

### What you know at the start

- **Thursday (week 4):** Saffron's change board approved change CHG-4471, "TrackOne 5.0 upgrade", for the weekend window. Aster AI was not on the change notification list.
- **Saturday 22:00 to Sunday 01:30:** Saffron IT carried out CHG-4471. Saffron's network team also applied a scheduled proxy rule update on Saturday.
- **Friday 16:00:** everything worked; the nightly golden-set run on Sunday night passed at 88%. (The nightly run uses recorded TrackOne responses, not live calls.)
- **Monday 07:58:** first draft showing "status unknown".
- **Monday 08:31:** Priya Menon writes in the pilot channel: "Lots of drafts say *status unknown* this morning. Agents are looking up TrackOne by hand."
- **Monday 08:40:** you acknowledge in the channel and start investigating.

## The evidence

### Excerpt 1: Aster AI service logs (Monday)

```text
07:55:02 INFO trackone-client oauth.token.ok expires_in=3600
07:55:02 WARN trackone-client oauth.secret.expiry days_left=29
08:02:14 INFO trackone-client http.response corr=c-7f3a01 ticket=HD-204411 shipment=SF10021187 status_code=200 latency_ms=184
08:02:14 WARN status-mapper   unknown_status corr=c-7f3a01 raw_status="in-transit"
08:02:15 INFO drafter         draft.created corr=c-7f3a01 model=aster-assist-2026-10 prompt=wismo-v7 status_used=UNKNOWN
08:02:31 INFO trackone-client http.response corr=c-7f3a02 ticket=HD-204415 shipment=SF10021190 status_code=200 latency_ms=171
08:02:31 INFO status-mapper   mapped corr=c-7f3a02 raw_status="delivered" status=DELIVERED
08:02:32 INFO drafter         draft.created corr=c-7f3a02 model=aster-assist-2026-10 prompt=wismo-v7 status_used=DELIVERED
08:05:47 WARN status-mapper   unknown_status corr=c-7f3a19 raw_status="out-for-delivery"
09:04:51 WARN trackone-client http.response corr=c-7f3b88 status_code=429 retry_after=1
09:04:52 INFO trackone-client http.response corr=c-7f3b88 status_code=200 latency_ms=203 attempt=2
```

### Excerpt 2: Aster AI service logs (previous Friday)

```text
16:20:11 INFO trackone-client http.response corr=c-7e9c40 status_code=200 latency_ms=176
16:20:11 INFO status-mapper   mapped corr=c-7e9c40 raw_status="IN_TRANSIT" status=IN_TRANSIT
16:20:12 INFO drafter         draft.created corr=c-7e9c40 model=aster-assist-2026-10 prompt=wismo-v7 status_used=IN_TRANSIT
```

### Excerpt 3: summary query over Monday 07:00 to 09:00

```text
TrackOne calls: 1,904   HTTP 200: 1,896   HTTP 429: 8 (all retried, all 200 on retry)
HTTP 401/403: 0         timeouts: 0
WISMO drafts: 214       status_used=UNKNOWN: 112 (52%)
raw_status of UNKNOWN drafts: in-transit 71, out-for-delivery 33, delivery-attempted 6, rto-initiated 2
raw_status of mapped drafts:  delivered 88, delayed 9, booked 5
Model and prompt versions: unchanged since Thursday (aster-assist-2026-10, wismo-v7)
```

### Excerpt 4: TrackOne API gateway log, sent by Anil Desai at 09:50 (after your request)

```text
08:02:14 client=aster-pilot-prod GET /api/v1/shipments/SF10021187 200 bytes=412 x-correlation-id=c-7f3a01
08:02:31 client=aster-pilot-prod GET /api/v1/shipments/SF10021190 200 bytes=398 x-correlation-id=c-7f3a02
Proxy: no rule changes affect outbound traffic from aster-pilot-prod; the Saturday update touched staff web browsing only.
```

### Excerpt 5: Anil Desai, 10:20

"CHG-4471 included 'status codes normalised to lower-case kebab case' in the TrackOne 5.0 release notes. We didn't realise any integration depended on the old format. Sorry we didn't tell you."

## Step 1: Write the hypothesis log

1. Create `07-hypothesis-log.md` with a table: **Hypothesis**, **Evidence for**, **Evidence against**, **Test**, **Result**.
2. Add at least these four hypotheses: expired OAuth secret; proxy or firewall change; rate limiting; schema or format change. Add a fifth: model or prompt regression.
3. For each, quote the log line or number that supports or refutes it.
4. Mark each as refuted, open or confirmed, and write the confirmed cause in one sentence below the table.
5. Note why only about half the tickets were affected. Look at which raw values failed and which worked.
6. Add a line on the first thing you did at 08:40, before investigating, to stop the harm.

## Step 2: Write the three customer messages

In `07-incident-comms.md`:

1. Decide the severity and write one sentence on why.
2. **First notice** (sent at 09:05): subject line with severity; what is affected; since when; impact; what you are doing; next update time. No guess about the cause.
3. **Update** (sent at 09:35 or 10:35): what changed, what you have ruled out, current impact, next step, next update time.
4. **Resolved** (sent at 12:10): what happened, impact (time window, number of drafts, whether customers were affected), the fix and how you verified it, what will change, and the postmortem date.
5. List the recipients of each message, and who on your own side you told first.

Facts for the fix: at 10:30 you change the status mapping to accept both formats (case and separators ignored). It is tested against the golden set and against 50 live TrackOne responses, deployed through Aster AI's release process at 11:20 and confirmed at 11:40, when hidden drafts are switched back on.

## Step 3: Write the blameless postmortem

Create `07-postmortem.md`, one page:

1. Summary (two or three sentences).
2. Impact: duration, drafts and agents affected, customers affected.
3. Timeline from Thursday's change board to the resolved message.
4. Root cause and contributing factors (no people's names as causes).
5. What went well.
6. Three action items, each with an owner and a due date.

## Check your work

- [ ] The hypothesis log has at least four hypotheses with evidence for and against from the excerpts, a test for each, and reaches the format change as the confirmed cause.
- [ ] The log explains the "about half" pattern from the raw values.
- [ ] Each of the three messages has severity, impact, actions and a next-update time (or postmortem date for the close), with no speculation or blame.
- [ ] The postmortem has a timeline, cause, impact, what went well and three action items with owners and dates.

## Clean up

Nothing to clean up. Keep all three documents: the weekly update and the handover pack refer back to this incident.

## Model answer

### Hypothesis log (key parts)

| Hypothesis | Evidence for | Evidence against | Test | Result |
|---|---|---|---|---|
| Expired OAuth secret | WARN `oauth.secret.expiry days_left=29` | `oauth.token.ok` at 07:55; 0 responses with 401/403 | Count 401/403 responses | Refuted (but add renewal to the RAID log) |
| Proxy or firewall change | Proxy rule update on Saturday | 1,896 HTTP 200 responses with bodies; Anil: update affected staff browsing only | Gateway log for our client and correlation ids | Refuted |
| Rate limiting | 8 HTTP 429 during the Monday burst | All 8 retried to 200; the UNKNOWN drafts come from 200 responses (c-7f3a01) | Compare UNKNOWN correlation ids with 429s | Refuted |
| Model or prompt regression | Drafts changed | Model and prompt unchanged since Thursday; `status_used=UNKNOWN` is set by the mapper before the model runs | Check versions in `draft.created` | Refuted |
| Status format changed | `raw_status="in-transit"` on Monday vs `"IN_TRANSIT"` on Friday; only multi-word codes fail | None | Ask Anil about weekend changes to TrackOne | **Confirmed** (Anil, 10:20, CHG-4471) |

**Confirmed cause:** TrackOne 5.0 returns status codes in lower-case kebab case (`in-transit`); the assistant's mapping upper-cased the value but did not convert hyphens, so `IN-TRANSIT` did not match `IN_TRANSIT`. Single-word codes (`delivered`, `delayed`, `booked`) still matched, which is why about half of drafts (112 of 214) were affected.

**First action at 08:40 (stop the harm):** no wrong status was being sent, so the feature stayed on, but drafts with an unknown status were hidden (setting `suppress_unknown_status_drafts`) at 08:52 so agents were not slowed down by useless drafts.

### Messages (key parts)

**Severity:** SEV2. Drafts are degraded, no wrong status is reaching customers, and agents have a workaround.

**First notice, 09:05.** To Meera Iyer, Anil Desai, Priya Menon, Kunal Shah. (Vikram Rao and the Aster AI support desk told at 08:55.)

> **Subject: [SEV2] Saffron assistant: about half of WISMO drafts show "status unknown"**
> **Affected:** draft replies for WISMO tickets for the 40 pilot agents. **Since:** about 07:58 today.
> **Impact:** about half of drafts show "status unknown". No wrong status has been sent to customers. Agents are using their normal TrackOne lookup for those tickets.
> **What we are doing:** since 08:52, drafts with an unknown status are hidden so agents are not slowed down. We are investigating with Anil's team.
> **Next update:** 09:35, or sooner if we learn more.

**Update, 10:35.**

> **[SEV2] Update 2.** Cause identified: TrackOne now returns status codes in a new format after the weekend upgrade, and our mapping only accepted the old one. We have ruled out credentials, network and our model. A fix to accept both formats is being tested against our evaluation set and live responses. Impact unchanged; no wrong status sent. **Next update:** 11:35, or when the fix is live.

**Update, 11:35.**

> **[SEV2] Update 3.** The fix (accept both status formats) was released at 11:20 after passing our evaluation set and 50 live TrackOne responses. New drafts are showing correct statuses; we are watching them before switching hidden drafts back on. No wrong status sent. **Next update:** 12:10 with a full summary, or sooner if anything changes.

**Resolved, 12:10.**

> **[SEV2] Resolved.** **What happened:** the weekend TrackOne 5.0 upgrade changed status codes from `IN_TRANSIT` to `in-transit`. Our status mapping accepted only the old format. **Impact:** from 07:58 to 11:40, 112 of 214 WISMO drafts (52%) showed "status unknown" and were hidden from 08:52; agents handled those tickets manually. No wrong status was sent to any customer. **Fix:** the mapping now accepts both formats; tested on the golden set and 50 live responses, released at 11:20 and confirmed at 11:40. **What changes:** an alert when unknown statuses rise, a daily check against TrackOne's test environment, and Aster AI added to TrackOne change notifications. We're sorry agents lost time this morning. **Postmortem:** Thursday, at the weekly meeting.

### Postmortem (key parts)

- **Summary:** a planned TrackOne upgrade changed status code formats; the assistant's strict mapping produced "status unknown" for about half of WISMO drafts for under four hours. No customer received wrong information.
- **Root cause:** the status mapping matched exact codes only. **Contributing factors:** the integration contract did not list Aster AI as a consumer to notify of TrackOne changes; the nightly evaluation uses recorded responses, so it could not see the live change; no alert on unknown-status rate, so the first report came from agents (08:31), 33 minutes after onset; we had no alert.
- **What went well:** the "status unknown" fallback meant no wrong status reached customers; the feature flag hid useless drafts in minutes; correlation ids let Anil find our calls in five minutes; updates went out on time.
- **Action items:**

| Action | Owner | Due |
|---|---|---|
| Alert when unknown statuses exceed 5% of drafts in 15 minutes | Aster FDE | Friday, week 5 |
| Add Aster AI to the TrackOne change notification list and the integration contract | Anil Desai | Monday, week 6 |
| Daily contract check against TrackOne's test environment; product feedback for configurable status mapping | Aster FDE with Lena Fischer | Friday, week 6 |
