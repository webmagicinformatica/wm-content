# Lab: Compute DORA metrics from deployment and incident data

## Goal

Compute the DORA metrics yourself from raw data: deployment frequency, median change lead time, change fail rate, median failed deployment recovery time and rework rate, for two services over two quarters. Then compare each service with its own previous quarter and decide what to improve first, without ranking the teams.

## Where and cost

- **Where:** your `platform-lab` Codespace, using Python 3 with the standard library only. The cluster isn't needed.
- **Time:** about 30 minutes.
- **Cost:** free within your Codespaces hours.

## Before you start

Continue in your `platform-lab` Codespace from the earlier labs, with a terminal open in the repository root. Check that Python is there:

```bash
python3 --version
```

It prints `Python 3.` followed by the rest of the version number.

## Generate the sample data

Real data would come from your CI/CD system and incident tool. Here a small script writes realistic sample data for two services, `checkout` and `search`, for the third and fourth quarters of 2026. It uses a fixed random seed, so everyone gets exactly the same files.

1. Create the generator and run it:

```bash
mkdir -p data metrics
cat > data/generate.py <<'PY'
"""Writes sample deployment and incident data for two services over two quarters."""
import csv
import random
from datetime import datetime, timedelta

random.seed(42)

# service: (deploys per quarter, typical lead time hours, failure chance, rework chance) per quarter
PLAN = {
    "checkout": {"2026-Q3": (12, 120, 0.25, 0.17), "2026-Q4": (26, 30, 0.12, 0.08)},
    "search":   {"2026-Q3": (40, 20, 0.10, 0.05), "2026-Q4": (38, 22, 0.16, 0.13)},
}
STARTS = {"2026-Q3": datetime(2026, 7, 1), "2026-Q4": datetime(2026, 10, 1)}

deploys, incidents = [], []
for service, quarters in PLAN.items():
    for quarter, (count, lead, p_fail, p_rework) in quarters.items():
        start = STARTS[quarter]
        for i in range(count):
            deploy_time = start + timedelta(days=2 + i * 88 / count, hours=random.randint(9, 17))
            commit_time = deploy_time - timedelta(hours=random.uniform(0.5, 2) * lead)
            failed = random.random() < p_fail
            rework = random.random() < p_rework
            deploy_id = f"{service}-{quarter}-{i + 1:03d}"
            deploys.append([service, deploy_id, commit_time.isoformat(timespec="minutes"),
                            deploy_time.isoformat(timespec="minutes"),
                            "yes" if failed else "no", "yes" if rework else "no"])
            if failed:
                started = deploy_time + timedelta(minutes=random.randint(5, 60))
                resolved = started + timedelta(minutes=random.randint(20, 240))
                incidents.append([f"INC-{len(incidents) + 1:03d}", service, deploy_id,
                                  started.isoformat(timespec="minutes"),
                                  resolved.isoformat(timespec="minutes")])

with open("data/deployments.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["service", "deploy_id", "commit_time", "deploy_time", "caused_failure", "unplanned_fix"])
    w.writerows(deploys)
with open("data/incidents.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["incident_id", "service", "deploy_id", "started", "resolved"])
    w.writerows(incidents)
print(f"Wrote {len(deploys)} deployments and {len(incidents)} incidents")
PY
python3 data/generate.py
```

It prints `Wrote 116 deployments and 12 incidents`.

2. Look at the first lines of each file:

```bash
head -3 data/deployments.csv data/incidents.csv
```

`deployments.csv` has one row per production deployment: the service, an ID, when the change was committed, when it was deployed, whether it caused a failure, and whether it was an unplanned fix. `incidents.csv` links each failure to the deployment that caused it, with start and resolve times.

## Write the metrics script

Each metric is one function and one line in the `METRICS` list, so adding a metric later is a one-line change:

```bash
cat > metrics/dora.py <<'PY'
"""Computes DORA metrics per service and quarter from two CSV files.

Usage: python3 metrics/dora.py data/deployments.csv data/incidents.csv
"""
import csv
import sys
from collections import defaultdict
from datetime import datetime
from statistics import median

WEEKS_PER_QUARTER = 13


def hours(start, end):
    return (datetime.fromisoformat(end) - datetime.fromisoformat(start)).total_seconds() / 3600


def lead_time(rows, recovery):
    return f"{median(hours(r['commit_time'], r['deploy_time']) for r in rows):.1f}"


def fail_rate(rows, recovery):
    return f"{sum(r['caused_failure'] == 'yes' for r in rows) / len(rows):.0%}"


def recovery_time(rows, recovery):
    times = [recovery[r["deploy_id"]] for r in rows if r["deploy_id"] in recovery]
    return f"{median(times):.1f}" if times else "-"


# (column heading, function) - one line per metric
METRICS = [
    ("deploys", lambda rows, rec: str(len(rows))),
    ("per week", lambda rows, rec: f"{len(rows) / WEEKS_PER_QUARTER:.1f}"),
    ("lead time h", lead_time),
    ("fail rate", fail_rate),
    ("recovery h", recovery_time),
]


def main(deploy_file, incident_file):
    with open(incident_file, newline="") as f:
        recovery = {r["deploy_id"]: hours(r["started"], r["resolved"]) for r in csv.DictReader(f)}
    groups = defaultdict(list)
    with open(deploy_file, newline="") as f:
        for r in csv.DictReader(f):
            d = datetime.fromisoformat(r["deploy_time"])
            groups[(r["service"], f"{d.year}-Q{(d.month - 1) // 3 + 1}")].append(r)

    print(f"{'service':<10}{'quarter':<9}" + "".join(f"{name:>12}" for name, _ in METRICS))
    for (service, quarter), rows in sorted(groups.items()):
        print(f"{service:<10}{quarter:<9}" + "".join(f"{fn(rows, recovery):>12}" for _, fn in METRICS))


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
PY
```

How each metric is computed:

| Metric | Calculation |
|---|---|
| Deployment frequency | Deployments in the quarter, and per week (13 weeks a quarter) |
| Change lead time | Median hours from commit to deploy |
| Change fail rate | Share of deployments with `caused_failure` = `yes` |
| Failed deployment recovery time | Median hours from incident start to resolution |

The median is used instead of the average, so one very slow change doesn't hide what is typical.

## Run it and compare each service with itself

```bash
python3 metrics/dora.py data/deployments.csv data/incidents.csv
```

The output:

```
service   quarter       deploys    per week lead time h   fail rate  recovery h
checkout  2026-Q3            12         0.9       154.8         17%         0.6
checkout  2026-Q4            26         2.0        34.4         12%         1.0
search    2026-Q3            40         3.1        23.6          5%         2.4
search    2026-Q4            38         2.9        26.2         13%         3.0
```

Read each service against its own previous quarter, not against the other service:

- **checkout** deployed twice as often in Q4, and its median lead time fell from about 155 hours to about 34, while its change fail rate and rework rate also fell. Most measures improved together; its failed deployment recovery time rose slightly (0.6 to 1.0 hours) and is worth watching.
- **search** kept a similar pace and lead time, but its change fail rate rose from 5% to 13% and recovery took a little longer.

## Add rework rate

Rework rate is the share of deployments that were unplanned fixes for problems users saw. Open `metrics/dora.py`, find the `METRICS` list, and add this line after the `("recovery h", recovery_time),` line:

```python
    ("rework", lambda rows, rec: f"{sum(r['unplanned_fix'] == 'yes' for r in rows) / len(rows):.0%}"),
```

Run it again:

```bash
python3 metrics/dora.py data/deployments.csv data/incidents.csv
```

```
service   quarter       deploys    per week lead time h   fail rate  recovery h      rework
checkout  2026-Q3            12         0.9       154.8         17%         0.6         25%
checkout  2026-Q4            26         2.0        34.4         12%         1.0          4%
search    2026-Q3            40         3.1        23.6          5%         2.4          2%
search    2026-Q4            38         2.9        26.2         13%         3.0          8%
```

checkout's rework rate fell from 25% to 4%; search's rose from 2% to 8%, in step with its higher change fail rate.

## Write what you would improve first

Create `metrics/findings.md` with three sentences that compare each service only with itself. For example:

```markdown
# DORA findings, Q4 2026

checkout improved throughput and stability together, so its team should keep making smaller, more frequent changes.
search's change fail rate and rework rate both rose while its pace stayed the same, so the first thing to look at is what changed in its testing or review before release.
We will discuss search's failed deployments in its next retrospective instead of comparing it with checkout, because the two services have different risks and histories.
```

Commit your work:

```bash
git add data metrics && git commit -m "DORA metrics from deployment and incident data" && git push
```

## Check your work

- `python3 metrics/dora.py data/deployments.csv data/incidents.csv` prints one row per service and quarter, with a `rework` column.
- The numbers match the check values: checkout 2026-Q3 has 12 deploys, a lead time of 154.8 hours and a 25% rework rate; search 2026-Q4 has 38 deploys, a 13% fail rate and an 8% rework rate.
- `metrics/findings.md` has three sentences that compare each service with its own previous quarter.

## Clean up

Nothing to clean up: this lab writes files only. Commit them.
