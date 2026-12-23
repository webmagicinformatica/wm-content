# Reading customer data with SQL: the queries you write in week one

Meera Iyer, Saffron Freight's VP Customer Support, says most tickets are "where is my shipment?" (WISMO) questions and that they take about nine minutes each. Before that number goes into the pilot scope as a baseline, you check it yourself. You do it with a handful of SQL queries, and you learn a lot about the data on the way.

## Where you will meet customer data

SQL is still how most customer data is reached:

- a **read replica** of a production database (Saffron's TrackOne has one in PostgreSQL);
- a **data warehouse** used by their analysts;
- an **export** (CSV or similar) that you load into a small local database such as SQLite.

Rules that apply to all three: work on a **read-only** copy, select only the columns you need, and never export personal data you don't need. The examples below use a synthetic `tickets` table (id, ticket_ref, created_at, channel, category, status, handling_minutes, shipment_id, language) and a `shipments` table.

## The first queries

| Question | Query pattern |
|---|---|
| How big is it? | `SELECT COUNT(*) FROM tickets;` |
| What does a row look like? | `SELECT * FROM tickets LIMIT 10;` |
| What period does it cover? | `SELECT MIN(created_at), MAX(created_at) FROM tickets;` |
| What is missing? | `SELECT COUNT(*) - COUNT(created_at) FROM tickets;` |
| What is duplicated? | `GROUP BY ticket_ref HAVING COUNT(*) > 1` |
| What values does a field take? | `SELECT status, COUNT(*) FROM tickets GROUP BY status;` |

`COUNT(column)` counts only non-null values, so `COUNT(*) - COUNT(created_at)` is the number of missing timestamps.

```sql
SELECT MIN(created_at), MAX(created_at),
       COUNT(*) - COUNT(created_at) AS missing
FROM tickets;
-- 2026-09-01 00:44:00 | 2026-11-30 23:11:00 | 32

SELECT ticket_ref, COUNT(*) FROM tickets
GROUP BY ticket_ref HAVING COUNT(*) > 1;
-- 60 rows: 60 tickets were imported twice

SELECT status, COUNT(*) FROM tickets
GROUP BY status ORDER BY 2 DESC;
-- Closed 1912, closed 583, Resolved 572, resolved - customer informed 313,
-- CLOSED 214, Open 135, 'Closed ' 105, done 103, open 72, pending 51
```

## What customers actually ask about

Remove the duplicates first, so each ticket counts once: `id IN (SELECT MIN(id) FROM tickets GROUP BY ticket_ref)` keeps one row per ticket reference. Then group by category to see the share of each ticket type, and join to shipments to see the real status behind each question:

```sql
WITH u AS (SELECT * FROM tickets
           WHERE id IN (SELECT MIN(id) FROM tickets GROUP BY ticket_ref))
SELECT category, COUNT(*) AS n,
       ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM u), 1) AS pct
FROM u GROUP BY category ORDER BY n DESC;
-- wismo 1783 (44.6%), delivery_issue 640, billing 454, ...

SELECT s.status, COUNT(*) FROM tickets t
JOIN shipments s ON s.shipment_id = UPPER(t.shipment_id)
WHERE t.category = 'wismo'
  AND t.id IN (SELECT MIN(id) FROM tickets GROUP BY ticket_ref)
GROUP BY s.status ORDER BY 2 DESC;
-- DELIVERED 1093, IN_TRANSIT 395, OUT_FOR_DELIVERY 125, DELAYED 110, BOOKED 60
```

The second result is a discovery finding: most WISMO tickets ask about shipments that are already delivered, so the assistant's draft should often include delivery details, not only a status.

## A baseline: median, not average

Handling times are skewed: most tickets take minutes, a few sit open over a weekend and take hours. Those few pull the **average** up; the **median** (the middle value when sorted) barely moves. On this data, after removing duplicates, the WISMO average is 18.5 minutes and the median is 9.0 minutes. The median is the safer baseline for the scope document.

SQLite, as bundled with Python, usually has no `MEDIAN` function. Sort and take the middle row (averaging the two middle rows when the count is even):

```sql
WITH w AS (
  SELECT handling_minutes AS m FROM tickets
  WHERE category = 'wismo' AND handling_minutes IS NOT NULL
    AND id IN (SELECT MIN(id) FROM tickets GROUP BY ticket_ref)
)
SELECT AVG(m) AS median_minutes
FROM (SELECT m FROM w ORDER BY m
      LIMIT 2 - (SELECT COUNT(*) FROM w) % 2
      OFFSET ((SELECT COUNT(*) FROM w) - 1) / 2);
-- 9.0
```

Or compute it in Python with `statistics.median()` over the selected values. For a median per category, use window functions (`ROW_NUMBER() OVER (PARTITION BY category ...)`) with `GROUP BY category`; warehouses often have a built-in median or percentile function.

## Data-quality findings are discovery findings

Each of these changes the plan, so write it down with the query that found it and share it with the customer:

- **Free-text status values**: "Closed" is written four ways ("Closed", "closed", "CLOSED" and "Closed " with a trailing space), and seven different labels mean closed once you add "Resolved", "resolved - customer informed" and "done". The assistant and your metrics need a mapping table.
- **Missing timestamps**: decide a rule (exclude from time metrics) and state it.
- **Duplicates**: remove them before measuring anything, or every count is inflated.
- **Inconsistent keys** (lower-case shipment ids): they silently miss joins unless you normalise them.

## Try it

1. Load any CSV you have into SQLite with Python's `sqlite3` module (or use the Saffron Freight lab database).
2. Run the six first queries from the table above.
3. Find one skewed numeric column and compute its average and median.
4. Write two data-quality findings in one sentence each.
5. Delete the database file if it holds anything you should not keep.

## Common mistakes

- Using the average of a skewed time as the baseline.
- Measuring before removing duplicates.
- `SELECT *` exports that pull personal data you never needed.
- Running heavy queries against a production database instead of a replica or copy.

## Key terms

- **Read replica**: a read-only copy of a database kept in sync with the primary.
- **Median**: the middle value of sorted data; robust to outliers.
- **Skewed data**: values bunched at one end with a long tail at the other.
- **GROUP BY**: SQL clause that groups rows so you can count or summarise each group.
- **Data profiling**: checking a dataset's size, coverage, gaps and quality before using it.
