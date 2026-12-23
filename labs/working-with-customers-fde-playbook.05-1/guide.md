# Lab: Profile Saffron Freight's ticket data with SQL

**Goal:** profile a support-ticket export with SQL, check what Saffron Freight told you in discovery, and write the baseline and data-quality findings that go into the pilot scope.

**Where and cost:** your computer with Python 3 (any recent version; nothing to install, `sqlite3` is part of the standard library), or a free GitHub Codespace. About 35 minutes. Nothing to pay. You save the write-up in your `fde-playbook` folder.

**Before you start:** Saffron Freight, Aster AI, HelpDesk Cloud and TrackOne are fictional, and every row in the database is synthetic: there is no real personal data. On Windows, type `python` or `py` wherever this guide says `python3`.

## The situation

In discovery, Meera Iyer (VP Customer Support) said: "About 45% of our tickets are 'where is my shipment?' questions, and each one takes an agent about nine minutes." Anil Desai (IT platform manager) has given you a read-only export of three months of tickets from HelpDesk Cloud and the matching shipments from TrackOne. Before those numbers go into the scope document as the baseline, you check them, and you note anything about the data that could change the plan.

The export has two tables:

| Table | Columns |
|---|---|
| `tickets` | `id`, `ticket_ref` (the HelpDesk Cloud reference), `created_at`, `channel` (email or chat), `category` (`wismo` means "where is my shipment?"), `status`, `handling_minutes`, `shipment_id`, `language`, `customer_ref` (a pseudonymous id) |
| `shipments` | `shipment_id`, `origin_city`, `destination_city`, `booked_at`, `promised_date`, `status` |

## Step 1: Create the database

1. In your `fde-playbook` folder, create a subfolder `05-data` and open a terminal in it (in a Codespace: **Terminal > New Terminal**, then `mkdir 05-data && cd 05-data`).
2. Create a file named `setup_saffron.py` and paste this script into it:

```python
"""Create saffron.db: synthetic Saffron Freight support data for the SQL profiling lab.

Saffron Freight is a fictional company and every row here is made up. Run: python3 setup_saffron.py
The same seed gives the same database every time, so your results match the guide.
"""
import math
import os
import random
import sqlite3
from datetime import datetime, timedelta

DB = "saffron.db"
rnd = random.Random(20261201)


def pick(options):
    """Weighted choice from [(value, weight), ...]. Only rnd.random() is used, so results are the same on every Python 3."""
    total = sum(w for _, w in options)
    x = rnd.random() * total
    for value, w in options:
        x -= w
        if x < 0:
            return value
    return options[-1][0]


def lognormal(median, sigma):
    """A skewed positive number whose median is `median` (Box-Muller normal, then exp)."""
    u1 = 1.0 - rnd.random()
    u2 = rnd.random()
    z = math.sqrt(-2.0 * math.log(u1)) * math.cos(2.0 * math.pi * u2)
    return median * math.exp(sigma * z)


if os.path.exists(DB):
    os.remove(DB)
con = sqlite3.connect(DB)
con.executescript("""
CREATE TABLE shipments (
    shipment_id      TEXT PRIMARY KEY,
    origin_city      TEXT,
    destination_city TEXT,
    booked_at        TEXT,
    promised_date    TEXT,
    status           TEXT
);
CREATE TABLE tickets (
    id               INTEGER PRIMARY KEY,
    ticket_ref       TEXT,
    created_at       TEXT,
    channel          TEXT,
    category         TEXT,
    status           TEXT,
    handling_minutes REAL,
    shipment_id      TEXT,
    language         TEXT,
    customer_ref     TEXT
);
""")

cities = ["Pune", "Mumbai", "Coimbatore", "Chennai", "Bengaluru", "Delhi", "Hyderabad", "Ahmedabad", "Kolkata", "Jaipur"]
start = datetime(2026, 9, 1)

shipments = []
for n in range(3000):
    sid = f"SF{10000000 + n * 37:08d}"
    origin = cities[int(rnd.random() * len(cities))]
    dest = cities[int(rnd.random() * len(cities))]
    if dest == origin:
        dest = cities[(cities.index(origin) + 1) % len(cities)]
    booked = start + timedelta(minutes=int(rnd.random() * 91 * 24 * 60))
    promised = (booked + timedelta(days=2 + int(rnd.random() * 4))).date().isoformat()
    status = pick([("DELIVERED", 62), ("IN_TRANSIT", 20), ("OUT_FOR_DELIVERY", 7), ("DELAYED", 8), ("BOOKED", 3)])
    shipments.append((sid, origin, dest, booked.strftime("%Y-%m-%d %H:%M:%S"), promised, status))
con.executemany("INSERT INTO shipments VALUES (?, ?, ?, ?, ?, ?)", shipments)

categories = [("wismo", 45), ("delivery_issue", 15), ("billing", 12), ("pickup_request", 10),
              ("address_change", 8), ("damage_claim", 6), ("other", 4)]
medians = {"wismo": 9, "delivery_issue": 16, "billing": 12, "pickup_request": 7,
           "address_change": 8, "damage_claim": 24, "other": 10}
closed_labels = [("Closed", 50), ("closed", 15), ("Resolved", 15), ("CLOSED", 6),
                 ("resolved - customer informed", 8), ("done", 3), ("Closed ", 3)]

rows = []
for n in range(4000):
    created = start + timedelta(minutes=int(rnd.random() * 91 * 24 * 60))
    category = pick(categories)
    channel = pick([("email", 55), ("chat", 45)])
    language = pick([("en", 70), ("hi", 14), ("ta", 9), ("mr", 7)])
    is_open = rnd.random() < 0.06
    status = pick([("Open", 60), ("open", 25), ("pending", 15)]) if is_open else pick(closed_labels)
    minutes = None if is_open else round(lognormal(medians[category], 0.45), 1)
    if minutes is not None and rnd.random() < 0.02:
        minutes = round(240 + rnd.random() * 600, 1)  # left open over a weekend, then closed
    shipment_id = None
    if category in ("wismo", "delivery_issue", "damage_claim", "address_change"):
        shipment_id = shipments[int(rnd.random() * len(shipments))][0]
        if rnd.random() < 0.04:
            shipment_id = shipment_id.lower()  # typed by hand in the web form
    rows.append([f"HD-{200000 + n}", created.strftime("%Y-%m-%d %H:%M:%S"), channel, category, status,
                 minutes, shipment_id, language, f"C-{10000 + int(rnd.random() * 9000)}"])

for row in rows:
    if rnd.random() < 0.012:
        row[1] = None  # created_at lost in an old import

duplicates = [list(rows[int(rnd.random() * len(rows))]) for _ in range(60)]  # imported twice
all_rows = rows + duplicates
for i in range(len(all_rows) - 1, 0, -1):  # shuffle with rnd.random() only, same on every Python 3
    j = int(rnd.random() * (i + 1))
    all_rows[i], all_rows[j] = all_rows[j], all_rows[i]
con.executemany(
    "INSERT INTO tickets (ticket_ref, created_at, channel, category, status, handling_minutes, shipment_id, language, customer_ref)"
    " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", all_rows)
con.commit()

print("tickets:", con.execute("SELECT COUNT(*) FROM tickets").fetchone()[0])
print("shipments:", con.execute("SELECT COUNT(*) FROM shipments").fetchone()[0])
con.close()
print("Created", DB)
```

3. Run it:

```bash
python3 setup_saffron.py
```

Expected output: `tickets: 4060`, `shipments: 3000` and `Created saffron.db`. The seed is fixed, so your numbers match this guide exactly. Running it again deletes and recreates the database.

4. Create a second file named `q.py`, the query runner (the `sqlite3` command-line tool may not be installed, so this replaces it):

```python
"""Run one SQL query against saffron.db (read-only) and print the result as a table.

    python3 q.py "SELECT COUNT(*) FROM tickets"
    python3 q.py -f query.sql
"""
import sqlite3
import sys

if len(sys.argv) == 3 and sys.argv[1] == "-f":
    sql = open(sys.argv[2], encoding="utf-8").read()
elif len(sys.argv) == 2:
    sql = sys.argv[1]
else:
    sys.exit('usage: python3 q.py "SELECT ..."   or   python3 q.py -f query.sql')

con = sqlite3.connect("file:saffron.db?mode=ro", uri=True)  # read-only: the query cannot change data
cur = con.execute(sql)
rows = cur.fetchall()
cols = [d[0] for d in cur.description]
cells = [cols] + [["NULL" if v is None else str(v) for v in r] for r in rows]
widths = [max(len(r[i]) for r in cells) for i in range(len(cols))]
for i, r in enumerate(cells):
    print(" | ".join(c.ljust(w) for c, w in zip(r, widths)))
    if i == 0:
        print("-+-".join("-" * w for w in widths))
print(f"({len(rows)} row{'' if len(rows) == 1 else 's'})")
```

5. Test it:

```bash
python3 q.py "SELECT COUNT(*) AS tickets FROM tickets"
```

Expected output: a small table with one column, `tickets`, and the value `4060`. The runner opens the database read-only, the way you should work on any customer copy. For long queries, save the SQL in a file and run `python3 q.py -f query.sql`.

## Step 2: Run the profiling queries

Run each query with `python3 q.py "..."` and copy the query and its result into your notes as you go.

1. Look at a sample: `SELECT * FROM tickets LIMIT 5`. Note which columns hold personal or free-text data.
2. Date range: `SELECT MIN(created_at) AS first_ticket, MAX(created_at) AS last_ticket FROM tickets`
3. Missing values (`COUNT(column)` skips NULLs):

```sql
SELECT COUNT(*) - COUNT(created_at) AS no_created_at,
       COUNT(*) - COUNT(handling_minutes) AS no_handling_time,
       COUNT(*) - COUNT(shipment_id) AS no_shipment_id
FROM tickets
```

4. Find out why some handling times are missing: `SELECT status, COUNT(*) AS n FROM tickets WHERE handling_minutes IS NULL GROUP BY status`
5. Duplicates:

```sql
SELECT COUNT(*) AS refs_with_copies, SUM(n) - COUNT(*) AS extra_rows
FROM (SELECT ticket_ref, COUNT(*) AS n FROM tickets
      GROUP BY ticket_ref HAVING COUNT(*) > 1)
```

6. Status values, with brackets to make stray spaces visible: `SELECT '[' || status || ']' AS status, COUNT(*) AS n FROM tickets GROUP BY status ORDER BY n DESC`
7. Tickets by category: `SELECT category, COUNT(*) AS n FROM tickets GROUP BY category ORDER BY n DESC`

## Step 3: Join, share and median

1. WISMO share, counting each ticket once (`MIN(id)` keeps one row per `ticket_ref`):

```sql
SELECT COUNT(*) AS unique_tickets,
       SUM(category = 'wismo') AS wismo,
       ROUND(100.0 * SUM(category = 'wismo') / COUNT(*), 1) AS wismo_pct
FROM tickets
WHERE id IN (SELECT MIN(id) FROM tickets GROUP BY ticket_ref)
```

2. Join WISMO tickets to shipments and count how many match:

```sql
SELECT COUNT(*) AS wismo_tickets, COUNT(s.shipment_id) AS matched
FROM tickets t LEFT JOIN shipments s ON s.shipment_id = t.shipment_id
WHERE t.category = 'wismo'
```

3. If some do not match, look at a few of them:

```sql
SELECT t.shipment_id
FROM tickets t LEFT JOIN shipments s ON s.shipment_id = t.shipment_id
WHERE t.category = 'wismo' AND s.shipment_id IS NULL
LIMIT 3
```

   Then run the join from item 2 again with `ON s.shipment_id = UPPER(t.shipment_id)` and compare the `matched` count.
4. What are customers asking about? Group the unique WISMO tickets by the shipment's real status:

```sql
SELECT s.status AS shipment_status, COUNT(*) AS wismo_tickets
FROM tickets t JOIN shipments s ON s.shipment_id = UPPER(t.shipment_id)
WHERE t.category = 'wismo'
  AND t.id IN (SELECT MIN(id) FROM tickets GROUP BY ticket_ref)
GROUP BY s.status ORDER BY wismo_tickets DESC
```

5. Average, minimum and maximum handling time for unique WISMO tickets:

```sql
SELECT COUNT(handling_minutes) AS closed_wismo,
       ROUND(AVG(handling_minutes), 1) AS avg_minutes,
       MIN(handling_minutes) AS min_minutes,
       MAX(handling_minutes) AS max_minutes
FROM tickets
WHERE category = 'wismo'
  AND id IN (SELECT MIN(id) FROM tickets GROUP BY ticket_ref)
```

6. The median. SQLite, as bundled with Python, usually has no `MEDIAN` function, so sort the values and take the middle one (or the average of the two middle ones when the count is even). Save this as `median.sql` and run `python3 q.py -f median.sql`:

```sql
WITH w AS (
  SELECT handling_minutes AS m
  FROM tickets
  WHERE category = 'wismo'
    AND handling_minutes IS NOT NULL
    AND id IN (SELECT MIN(id) FROM tickets GROUP BY ticket_ref)
)
SELECT AVG(m) AS median_minutes
FROM (SELECT m FROM w ORDER BY m
      LIMIT 2 - (SELECT COUNT(*) FROM w) % 2
      OFFSET ((SELECT COUNT(*) FROM w) - 1) / 2);
```

7. Check it in Python. Save as `median.py` and run `python3 median.py`:

```python
import sqlite3
import statistics

con = sqlite3.connect("file:saffron.db?mode=ro", uri=True)
rows = con.execute("""
    SELECT handling_minutes FROM tickets
    WHERE category = 'wismo' AND handling_minutes IS NOT NULL
      AND id IN (SELECT MIN(id) FROM tickets GROUP BY ticket_ref)
""").fetchall()
minutes = [r[0] for r in rows]
print("closed WISMO tickets:", len(minutes))
print("median minutes:", statistics.median(minutes))
print("average minutes:", round(statistics.mean(minutes), 1))
```

## Step 4: Write the data profile

Create `05-data-profile.md` in your `fde-playbook` folder with this template:

```markdown
# Saffron Freight ticket data profile

Source: read-only export, HelpDesk Cloud tickets and TrackOne shipments, <date range>.
Prepared by: <you>, Aster AI. Data is synthetic for the lab.

## Queries and results
| # | Question | Query (short) | Result |
|---|---|---|---|

## What customers ask about
<share of WISMO tickets; what their shipments' real status is>

## Baseline for the scope document
<metric, value, how it was computed, what was excluded>

## Data-quality findings
1. <finding> - evidence: <query and result> - impact on the plan: <...>
2. ...
3. ...

## Questions for Saffron
- ...
```

Fill in every section from your results. Each finding needs evidence (the query and its result) and its impact on the pilot.

## Check your work

- `05-data-profile.md` lists each query you ran with its result.
- It states the share of WISMO tickets, counted without duplicates.
- It states the median WISMO handling time as the baseline, says how it was computed (closed, unique tickets) and explains why the median is used instead of the average.
- It has at least three data-quality findings, each with evidence and an impact.
- Your numbers match the model answer below. If they do not, rerun `python3 setup_saffron.py` and check you are querying the new `saffron.db`.

## Clean up

Delete `saffron.db` when you finish if you like; the setup script can recreate it. Keep `05-data-profile.md`, and keep the scripts if you want to rerun the queries later.

## Model answer

**Results (what you should see).**

| # | Question | Result |
|---|---|---|
| 1 | Rows | 4,060 tickets; 3,000 shipments |
| 2 | Date range | 2026-09-01 00:44:00 to 2026-11-30 23:11:00 |
| 3 | Missing values | 32 tickets with no `created_at`; 258 with no `handling_minutes`; 1,033 with no `shipment_id` |
| 4 | Why handling time is missing | All 258 are open: `Open` 135, `open` 72, `pending` 51 |
| 5 | Duplicates | 60 ticket references appear twice: 60 extra rows (for example HD-200030, HD-200064, HD-200117) |
| 6 | Status values | `Closed` 1912, `closed` 583, `Resolved` 572, `resolved - customer informed` 313, `CLOSED` 214, `Open` 135, `Closed ` (trailing space) 105, `done` 103, `open` 72, `pending` 51 |
| 7 | By category (raw) | wismo 1807, delivery_issue 648, billing 463, pickup_request 412, address_change 340, damage_claim 232, other 158 |
| 8 | WISMO share (unique) | 1,783 of 4,000 unique tickets: 44.6% |
| 9 | Join to shipments | 1,717 of 1,807 WISMO rows match; the 90 others have lower-case ids such as `sf10069486`; with `UPPER()` all 1,807 match |
| 10 | Real status of WISMO shipments (unique) | DELIVERED 1093, IN_TRANSIT 395, OUT_FOR_DELIVERY 125, DELAYED 110, BOOKED 60 |
| 11 | WISMO handling time (closed, unique) | 1,677 tickets; average 18.5 min; min 2.2; max 822.1 |
| 12 | WISMO median | 9.0 minutes (SQL and Python agree) |

**Baseline.** Median handling time for WISMO tickets: **9.0 minutes**, from 1,677 closed, unique WISMO tickets between 1 September and 30 November 2026 (open tickets and duplicates excluded). The average, 18.5 minutes, is not used: a small number of tickets left open for hours (28 WISMO tickets took over four hours) pull it up, and the median is robust to them. This confirms Meera's figure and becomes the baseline for the target of 6 minutes.

**Data-quality findings.**

1. **Free-text status values.** "Closed" is written four ways (`Closed`, `closed`, `CLOSED` and `Closed ` with a trailing space), and with `Resolved`, `resolved - customer informed` and `done`, seven different labels mean closed. Impact: metrics and the assistant need a mapping table from raw status to a small set of states; ask Saffron which values mean "resolved".
2. **Duplicate tickets.** 60 tickets were imported twice. Impact: deduplicate on `ticket_ref` before every metric; ask Anil how the export was produced so the pilot's data feed does not repeat it.
3. **Shipment ids in lower case.** 90 WISMO rows use ids like `sf10069486`, which miss the join. Impact: normalise ids with `UPPER()` before every lookup, and the assistant's `get_shipment_status` tool must do the same.
4. **Missing timestamps.** 32 tickets have no `created_at`. Impact: exclude them from time-based metrics and say so in the report.

**Discovery note.** About 61% of unique WISMO tickets (1,093 of 1,783) ask about shipments that TrackOne already shows as delivered. Drafts for those tickets should include delivery details, and the finding is worth raising with Meera: some of these questions might be prevented with better delivery notifications.

**Bonus: median per category** with window functions and `GROUP BY` (save as a file and run with `-f`):

```sql
WITH t AS (
  SELECT category, handling_minutes AS m,
         ROW_NUMBER() OVER (PARTITION BY category ORDER BY handling_minutes) AS rn,
         COUNT(*) OVER (PARTITION BY category) AS n
  FROM tickets
  WHERE handling_minutes IS NOT NULL
    AND id IN (SELECT MIN(id) FROM tickets GROUP BY ticket_ref)
)
SELECT category, MAX(n) AS closed_tickets, ROUND(AVG(m), 1) AS median_minutes
FROM t WHERE rn IN ((n + 1) / 2, (n + 2) / 2)
GROUP BY category ORDER BY closed_tickets DESC;
```

Expected: wismo 9.0, delivery_issue 16.4, billing 12.5, pickup_request 6.8, address_change 7.9, damage_claim 22.9, other 11.0.
