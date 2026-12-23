# Azure Cosmos DB consistency levels and global distribution

When data is copied to several replicas and regions, a read might reach a copy that hasn't seen the latest write yet. Every distributed database has to choose between fresher reads and faster, more available ones. Azure Cosmos DB makes that choice explicit with **five consistency levels**, and lets you place data in any number of Azure regions.

## The five consistency levels

From strongest to weakest:

| Level | Guarantee | Typical use |
|---|---|---|
| **Strong** | Reads always return the latest committed write (linearizability) | Financial balances in one region, where stale reads are never acceptable |
| **Bounded staleness** | Reads lag writes by at most K versions or T time | Global apps that need a known, limited lag, such as stock tickers |
| **Session** (default) | Within a session, you **read your own writes**, in order | Most user-facing apps: carts, profiles, posts |
| **Consistent prefix** | Reads never see writes out of order, though they may be behind | Feeds and timelines where order matters more than freshness |
| **Eventual** | No order guarantee; replicas converge over time | Likes, view counts, telemetry where speed matters most |

Moving from strong towards eventual gives **lower latency, higher availability and higher throughput** (reads cost fewer RUs), in exchange for weaker guarantees. Strong and bounded staleness reads cost about twice as many RUs as the weaker levels.

You set a **default level on the account**, and a client can request a **weaker** level for its own requests, never a stronger one.

## Session consistency

**Session** is the default and the right choice for most apps. A user who updates their profile sees the change at once, because their session token tells Cosmos DB which writes they have seen. Other users may see it a moment later, which is usually fine.

## Strong consistency and multiple regions

**Strong** consistency makes a write wait until a majority of replicas in **all regions** commit it, so write latency grows with the distance between regions. Accounts with **multi-region writes can't use strong consistency**. Use strong only when correctness is worth the latency, ideally in one region or regions close together.

## Global distribution

- **Add regions** to an account from the portal or with infrastructure as code; Cosmos DB replicates data to each one.
- **Single-region writes:** one write region, many read regions. Enable **service-managed failover** so Cosmos DB promotes a read region if the write region fails; set **failover priorities**.
- **Multi-region writes:** every region accepts writes, giving the **lowest write latency worldwide** and the highest availability. Concurrent writes to the same item can conflict, so you choose a **conflict resolution policy**: **last writer wins** on a timestamp or property (the default), or a **custom** stored-procedure policy.
- Clients use the SDK's **preferred regions** list to read from the nearest one.

## Availability zones and SLAs

Enable **availability zones** in each region so a datacentre failure doesn't cause an outage. A single-region account offers 99.99% availability (99.995% with zones); a **multi-region** account offers **99.999%** read availability, and 99.999% for writes with multi-region writes.

## Exam patterns

- "**Users must always see their own updates**": **session**.
- "**Reads must never return stale data**", one region: **strong**.
- "Lag can be at most five minutes, worldwide": **bounded staleness**.
- "**Lowest-latency writes worldwide**": **multi-region writes**.
- "Survive a regional outage automatically": add regions and enable **service-managed failover**.

## Worked example

A global gaming company stores player profiles and match results. Players are in Europe, the Americas and Asia. The design: an account with regions in **West Europe, East US and Southeast Asia**, **availability zones** in each, and **multi-region writes** so every player writes to a nearby region. **Session** consistency means players always see their own progress. Conflicts on the same profile are rare and resolved with **last writer wins** on a timestamp. A separate account for the in-game currency ledger runs in **one region** with **strong** consistency, because balances must never be stale.

## Try it

1. Open an Azure Cosmos DB account in the portal (any account works for viewing, including a free-tier or serverless one).
2. Open **Default consistency** and look at the five levels and the animation of reads and writes.
3. Open **Replicate data globally** to see where regions are added, and the **multi-region writes** setting (serverless accounts are single-region, so the option is unavailable).
4. Clean up: delete the resource group if you created one.

## Exam tips

- The default is **session**: read your own writes.
- **Strong** isn't available with multi-region writes and adds write latency across regions.
- Clients can choose a **weaker** level than the account default, never stronger.
- Multi-region accounts give **99.999%** availability.

## Key terms

- **Consistency level:** the guarantee about how fresh and ordered reads are.
- **Session consistency:** read-your-own-writes within a session.
- **Bounded staleness:** reads lag by at most a set number of versions or time.
- **Multi-region writes:** every region accepts writes.
- **Conflict resolution policy:** how concurrent writes to one item are settled.
