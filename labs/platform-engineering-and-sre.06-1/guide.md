# Lab: Write a blameless postmortem for the game day

## Goal

Turn the timeline from your incident game day into a complete, blameless postmortem: a summary, the impact in error budget, the timeline, at least three contributing factors (none of them "human error"), what went well, where you got lucky, and at least four action items with an owner, a date and a type.

## Where and cost

- **Where:** your `platform-lab` Codespace. This lab only writes files, so the cluster doesn't need to be running.
- **Time:** about 30 minutes.
- **Cost:** free within your monthly Codespaces hours. Stop the Codespace when you finish.

## Before you start

Continue in your `platform-lab` Codespace from the game day lab. You need `incidents/2026-game-day.md` (your timeline) and `slo/budget.py` from the SLO document lab. Open the incident file in the editor.

## Copy the template

Create `postmortems/2026-game-day.md`:

```bash
mkdir -p postmortems
cat > postmortems/2026-game-day.md <<'EOT'
# Postmortem: podinfo errors after release 2026.12.1

- **Date of incident:**
- **Severity:**
- **Authors:**
- **Status:** draft

## Summary
<two or three sentences anyone in the company can read>

## Impact
<who was affected, how many requests, for how long, error budget used>

## Timeline (UTC)
| Time | What happened or what was done |
|---|---|

## Detection
<how you found out and how long it took>

## Response
<what was tried, what worked, time to mitigate>

## Contributing factors
<the conditions that together led to the incident>

## What went well

## Where we got lucky

## Action items
| Action | Type | Owner | Due |
|---|---|---|---|

## Lessons
EOT
```

## Summary, impact and timeline

1. **Summary.** For example: "After release 2026.12.1 turned on a random-error setting, about one request in three to the podinfo home page failed (about 11% with a 5xx) for N minutes. The burn-rate alert paged after M minutes and a rollback restored service."
2. **Timeline.** Copy the rows from `incidents/2026-game-day.md`, keeping UTC times.
3. **Impact.** Work out the error budget used. Count the minutes between the release and the rollback finishing, and estimate the failed requests. Your traffic was 20 requests per second, so one minute is 1,200 requests, and about 11% of them failed with a 5xx. For example, for 12 minutes:

```bash
python3 -c "print(12 * 60 * 20 * 0.11)"
```

That prints `1584.0` failed requests. Compare it with the budget for a typical 28 days at the same traffic (20 requests per second is 48,384,000 requests):

```bash
python3 slo/budget.py --target 99.5 --days 28 --requests 48384000
```

It shows `Failed requests allowed: 241,920`. So 12 minutes at 11% errors used about 0.65% of the 28-day budget: write the share for your own numbers in the Impact section. Then note the other view: the same error ratio for a whole day would have used a far larger share, which is why the page alert matters.

4. **Detection** and **Response.** Time to detect is the alert time minus the release time. Time to mitigate is the rollback time minus the alert time. Write both.

## Contributing factors

Write at least three. None of them names a person or says "human error". Ask how the system made the problem possible and how it made it worse. Ideas from this game day:

- The release changed a runtime setting, and nothing in the pipeline tested the home page before rollout.
- The release rolled out to all pods within a minute, with no canary and no automated check, so every user was exposed.
- Detection depended on a burn-rate alert, which by design waits until a meaningful share of budget is spent.
- The SLI counts every 4xx as good, so it saw about a third of the failures users saw.
- The change cause was only in a Deployment annotation, not linked from the alert or a deploy dashboard.

## What went well and where you got lucky

- **Went well:** for example, the rollout history named the release, and the rollback took under a minute.
- **Got lucky:** for example, the bad setting had no data side effects, so a rollback was enough; and it happened when someone was watching.

## Action items

Write at least four, each specific, with an owner role, a due date and a type: **prevent**, **detect**, **mitigate** or **process**. For example:

```markdown
| Action | Type | Owner | Due |
|---|---|---|---|
| Add a smoke test of `GET /` to the deploy pipeline that blocks the rollout on any 5xx | prevent | Platform team | 2027-01-15 |
| Roll out podinfo as a canary to 10% of traffic before the rest | prevent | Platform team | 2027-01-31 |
| Add a deploy annotation to the SLO dashboard so changes show on the graph | detect | SRE on-call lead | 2027-01-15 |
| Add "check rollout history" as the first step of every service runbook template | process | SRE on-call lead | 2027-01-10 |
```

Prefer actions that remove or guard against the hazard over actions that only document it.

## Read it back

Read the whole postmortem with this blameless checklist, and rewrite any sentence that fails it:

- Does any sentence name a person as the cause, or use "should have", "failed to" or "carelessly"?
- Is there a contributing factor that is only "human error"?
- Does every action item have an owner, a date and a type?
- Could someone from another team understand the summary without asking you?
- Is there at least one thing in "Where we got lucky"?

Set **Status** to `final` and commit:

```bash
git add postmortems && git commit -m "Blameless postmortem for the game day" && git push
```

## Check your work

- Every section of `postmortems/2026-game-day.md` is filled in.
- There are at least three contributing factors, and none of them is "human error".
- There are at least four action items, each with an owner, a date and a type.

## Clean up

Nothing to clean up: this lab writes files only. Keep the postmortem committed; the capstone review checks its action items.
