# Amazon DynamoDB: keys, capacity modes, indexes and global tables

A mobile game must save millions of players' progress, read any player's data in milliseconds and survive a launch day with a hundred times the usual traffic. **Amazon DynamoDB** is a serverless key-value and document database that gives **single-digit millisecond** performance at any scale, as long as the table is designed around its keys.

## What DynamoDB is

- **Key-value and document** database: an item is a set of attributes (strings, numbers, lists, maps), similar to a JSON document. Items can be up to **400 KB**; store larger objects in S3 with a pointer.
- **Serverless**: no instances, versions or patching. Data is stored across three AZs.
- Reads are **eventually consistent** by default; **strongly consistent** reads are available within a Region at twice the read cost. **Transactions** update several items all-or-nothing.

## Keys and partitions

- The **partition key** is hashed to decide which **partition** stores the item.
- An optional **sort key** orders items with the same partition key (a **composite primary key**), so you can query ranges: "player p-101's games after 1 December, newest first".
- **Query** reads items by key efficiently; **Scan** reads the whole table and is slow and costly on large tables.
- Good keys have **many distinct values used evenly** (user IDs, device IDs, order IDs). Keys with few values (a status, a date) create **hot partitions** that throttle. Add a suffix to spread very hot keys when needed.
- Design the table around the application's **access patterns** first, not around entities.

## Capacity modes

| | On-demand | Provisioned |
|---|---|---|
| Billing | Per read and write request | Per hour for the capacity you set |
| Planning | None; scales with traffic | Set RCUs and WCUs; auto scaling adjusts them |
| Best for | Most new tables, spiky or unknown traffic | Steady, predictable traffic that uses its capacity well |

On-demand is the **default and recommended** mode for most new tables. Provisioned capacity can cost less for steady, well-forecast workloads.

- **Read capacity unit (RCU)**: one strongly consistent read per second (or two eventually consistent reads) of an item up to 4 KB.
- **Write capacity unit (WCU)**: one write per second of an item up to 1 KB.

## Secondary indexes

| | Global secondary index (GSI) | Local secondary index (LSI) |
|---|---|---|
| Keys | Any partition key and sort key | Same partition key, different sort key |
| When created | Any time | Only with the table |
| Consistency | Eventually consistent | Eventually or strongly consistent |
| Capacity | Its own (in provisioned mode) | Shares the table's |

A GSI is a second, automatically maintained view of the items, for a new query pattern such as "all orders with status SHIPPED". Choose which attributes to **project** into it to control size and cost.

## Features

- **DynamoDB Accelerator (DAX)**: a managed in-memory cache in your VPC that serves eventually consistent reads in **microseconds**, with the same API, so little or no code changes.
- **DynamoDB Streams**: an ordered record of item changes (kept for 24 hours) that can invoke **AWS Lambda**, for example to update aggregates or send events. **Kinesis Data Streams** can also capture changes.
- **Time to live (TTL)**: set an attribute with an epoch time; DynamoDB deletes expired items in the background at no cost. Ideal for sessions and temporary data.
- **Point-in-time recovery (PITR)**: continuous backups; restore to any second within a retention period of up to 35 days, into a new table. **On-demand backups** keep full copies until deleted. AWS Backup can manage both.

## Global tables

- A **global table** keeps replicas in several Regions you choose. Applications read and write their nearest replica: **multi-Region, active-active**.
- Changes replicate asynchronously, typically within a second. Conflicting writes to the same item are resolved with **last writer wins**. Check the documentation for the multi-Region strong consistency option.
- If a Region becomes unavailable, applications use another Region's replica.

## Worked example

The game table `players` uses `playerId` as the partition key and `gameDate` as the sort key, in **on-demand** mode. A GSI on `level` lists players by level. A TTL attribute removes guest sessions after 24 hours. Streams invoke a Lambda function that updates a leaderboard. **DAX** serves profile reads, PITR is on, and the table is a **global table** in two Regions for players on two continents.

## Try it

1. In the DynamoDB console, choose **Create table**: name `demo-players`, partition key `playerId` (String), sort key `gameDate` (String). Keep the default settings (on-demand).
2. Choose **Explore table items > Create item**, add two items for the same player with different dates, and run a **Query** on that `playerId`.
3. Clean up: delete the table.

## Exam tips

- "Single-digit millisecond latency at any scale, serverless" points to DynamoDB.
- "Unpredictable traffic" or "new application" points to on-demand; "steady, predictable traffic, lowest cost" to provisioned with auto scaling.
- "Microsecond reads from DynamoDB with minimal code changes" points to DAX.
- "React to item changes" points to DynamoDB Streams with Lambda; "expire old items automatically" to TTL.
- "Multi-Region, active-active, low-latency writes" points to global tables.

## Key terms

- **Partition key**: the attribute hashed to place an item.
- **Sort key**: the attribute that orders items within a partition key.
- **Hot partition**: a partition receiving a disproportionate share of traffic.
- **GSI**: an index with its own partition and sort key, added any time.
- **Global table**: a table replicated across Regions for active-active use.
