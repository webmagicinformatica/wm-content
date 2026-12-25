# Lab: Write an SLO document and an error budget calculator

## Goal

Turn podinfo's one-sentence promise into a real SLO document: two SLIs written as good events over valid events, targets on a 28-day rolling window, and a three-tier error budget policy. You'll also write a small Python calculator that turns any target into an error budget and burn-rate times, so the numbers in your policy are worked out, not guessed.

## Where and cost

- **Where:** your `platform-lab` Codespace. This lab only writes files, so the cluster doesn't need to be running.
- **Time:** about 30 minutes.
- **Cost:** free within your monthly Codespaces hours. Stop the Codespace when you finish.

## Before you start

Continue in your `platform-lab` Codespace from the lab where you set it up. You need the `PROMISE.md` sentence you wrote there. Open it in the editor to remind yourself of it.

## Copy the SLO document template

1. In the Explorer (left side bar), right-click the root of the repository and select **New Folder**. Name it `slo`.
2. Right-click `slo` > **New File**, name it `podinfo-slo.md`, and paste this template:

```markdown
# SLO: podinfo

- **Service:** podinfo (namespace `demo`)
- **Owner:** <your name or team>
- **Last reviewed:** <date>

## User journeys
<which journeys these SLOs protect>

## SLIs
| SLI | Good events | Valid events | Measured at |
|---|---|---|---|

## SLOs
| SLI | Target | Window |
|---|---|---|

## Rationale
<why these targets, and what users would notice below them>

## Error budget policy
| Budget state | What the team does |
|---|---|

## Exceptions
<what doesn't count against the budget, and how exceptions are recorded>
```

## Write the SLIs

Fill in the **User journeys** and **SLIs** sections. Use podinfo's home page request (`GET /`) as the journey that matters. Decide which requests are valid:

- **Exclude** the probe endpoints `/healthz` and `/readyz` and the `/metrics` scrape: they come from Kubernetes and Prometheus, not from users.
- **Exclude** the test endpoints `/status/...` and `/delay/...` for real users, but note that later labs deliberately count them to simulate failures.
- **Count** server errors (5xx) as bad. Client errors (4xx) caused by the user, such as a mistyped URL, are best left out of valid events. To keep the lab's queries simple, you'll count them as good instead: when they're rare the result is almost the same, and the game day lab shows when it isn't.

A completed SLIs section looks like this:

```markdown
## SLIs
| SLI | Good events | Valid events | Measured at |
|---|---|---|---|
| Availability | Responses that are not 5xx | All user requests, excluding probes and metrics scrapes | podinfo's `http_request_duration_seconds` histogram |
| Latency | Responses served in under 250 ms | The same valid requests | The same histogram, bucket `le="0.25"` |
```

## Set targets and a window

Fill in **SLOs** and **Rationale**. A reasonable start for a demo service with two replicas and no second region:

```markdown
## SLOs
| SLI | Target | Window |
|---|---|---|
| Availability | 99.5% | 28 days, rolling |
| Latency | 99% of requests under 250 ms | 28 days, rolling |

## Rationale
Two replicas in one cluster can't promise more than three nines. 99.5% allows about
3 hours 22 minutes of full outage in 28 days, enough for an occasional bad release.
A 28-day rolling window always contains four of each weekday.
```

Change the numbers if you think users need something different, but keep them below 100%.

## Write the error budget calculator

Right-click `slo` > **New File**, name it `budget.py`, and paste:

```python
"""Error budget calculator: turns an SLO into a budget and burn-rate times."""
import argparse

parser = argparse.ArgumentParser(description="Work out an error budget from an SLO.")
parser.add_argument("--target", type=float, required=True, help="SLO target in percent, for example 99.9")
parser.add_argument("--days", type=int, default=28, help="SLO window in days (default 28)")
parser.add_argument("--requests", type=int, default=0, help="valid requests expected in the window")
parser.add_argument("--error-ratio", type=float, action="append", default=[],
                    help="current error ratio in percent, for example 1 (repeat for several)")
args = parser.parse_args()

budget = 1 - args.target / 100           # allowed bad fraction, 0.001 for 99.9%
window_minutes = args.days * 24 * 60

print(f"SLO {args.target:g}% over {args.days} days")
print(f"  Error budget: {budget * 100:.3g}% of valid events")
print(f"  Full-outage minutes allowed: {budget * window_minutes:.1f}")
if args.requests:
    print(f"  Failed requests allowed: {budget * args.requests:,.0f} of {args.requests:,}")

for ratio in args.error_ratio:
    burn = (ratio / 100) / budget
    if burn > 0:
        hours_left = args.days * 24 / burn
        print(f"  At {ratio:g}% errors: burn rate {burn:.1f}, whole budget gone in {hours_left:.1f} hours ({hours_left / 24:.1f} days)")
```

The script uses only the Python standard library. The budget is `1 - target/100`; the burn rate is the error ratio divided by the budget, and a burn rate of 1 spends exactly the whole budget over the window.

## Run the numbers

In the terminal:

```bash
python3 slo/budget.py --target 99.9 --days 28 --requests 1000000
```

Expected output:

```text
SLO 99.9% over 28 days
  Error budget: 0.1% of valid events
  Full-outage minutes allowed: 40.3
  Failed requests allowed: 1,000 of 1,000,000
```

Now compare three targets against two error ratios:

```bash
for t in 99 99.9 99.99; do
  python3 slo/budget.py --target $t --error-ratio 1 --error-ratio 0.5
done
```

Read the output carefully. A 1% error ratio is a burn rate of 1.0 for a 99% SLO (the budget lasts the whole 28 days), 10.0 for 99.9% (gone in about 2.8 days) and 100.0 for 99.99% (gone in about 6.7 hours). The same incident is a shrug at two nines and an emergency at four.

Run it for your own podinfo target:

```bash
python3 slo/budget.py --target 99.5 --days 28 --requests 1000000 --error-ratio 1
```

It prints 201.6 minutes and 5,000 failed requests allowed, and a burn rate of 2.0 at 1% errors.

## Write the error budget policy

Fill in the last two sections of `slo/podinfo-slo.md`. Use the numbers you just worked out:

```markdown
## Error budget policy
| Budget state | What the team does |
|---|---|
| More than 50% left | Ship normally. Experiments and risky changes are fine. |
| 50% or less left | Slow down risky changes. The top reliability item in the backlog starts this week. |
| Exhausted | Freeze feature releases until the window recovers. Fixes, security patches and reliability work still ship. |

## Exceptions
- Planned maintenance announced 48 hours ahead doesn't count.
- An outage caused by the cluster or another dependency still counts, and goes into the SLO review.
- Every exception is written in this file with the date and who agreed it.
```

## Commit

```bash
git add slo && git commit -m "podinfo SLO document and budget calculator" && git push
```

## Check your work

- `python3 slo/budget.py --target 99.9 --days 28 --requests 1000000` prints a budget of 1,000 requests and 40.3 minutes.
- `slo/podinfo-slo.md` has SLIs, targets, a window, an owner, a rationale and an error budget policy with three tiers.

## Clean up

Nothing to clean up: this lab writes files only. Keep them committed; the next labs measure these SLIs in Prometheus and turn the SLO into code.
