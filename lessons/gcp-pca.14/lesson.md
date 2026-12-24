# Migration Center: discovery, assessment, TCO and planning migration waves

A company has a data centre lease ending in eighteen months and a spreadsheet that claims there are 400 servers. Nobody is sure which ones still matter, what talks to what, or what they'd cost on Google Cloud. Moving without answers is how migrations stall halfway. **Migration Center** is Google Cloud's hub for the first two phases of a migration: finding out what you have and planning how to move it.

## The migration journey

Google describes four phases:

1. **Assess:** discover the estate, measure it and estimate the cost on Google Cloud.
2. **Plan:** build the foundation (landing zone, network, identity) and group workloads into waves.
3. **Deploy (migrate):** move each wave with the right tool, test and cut over.
4. **Optimise:** right-size, modernise and use managed services once you're running.

## Discovery

Migration Center needs an inventory of assets: servers, their CPU, memory, storage, operating systems and, ideally, how they perform over time.

- **Discovery client:** a small application you run in the data centre that scans VMware environments and servers, collecting configuration, performance data and network connections over a period (weeks, not hours, to see real peaks).
- **Imports:** upload exports from tools you already have, such as RVTools for VMware, or CMDB and CSV exports using Migration Center's templates.
- Data from other clouds (for example, AWS and Azure) can be imported too.

## Assessment and TCO

- **Groups:** put related assets together (by application, team or environment) so reports make sense.
- **Recommendations:** Migration Center suggests right-sized Compute Engine machine types and, for suitable workloads, GKE. Right-sizing from real utilisation, not allocated size, often cuts the estimate a lot.
- **Pricing and TCO reports:** compare what the estate would cost on Google Cloud (with options such as committed use discounts and licence choices) against current on-premises cost. These reports feed the business case.

## Dependencies and waves

- **Dependency mapping** shows which servers talk to each other, from the network connections the discovery client collected.
- **Waves** move groups that depend on each other together, so a cut-over doesn't leave an app calling a database across a slow link.
- Start with a **pilot wave**: something useful but low risk, to prove the foundation, tools and runbook.
- Leave the most complex or tightly coupled systems for later waves, when the team has practice.

## Getting ready for cut-over

- **Network:** connectivity (Interconnect or HA VPN) in place before the first wave; IP ranges that don't overlap; a DNS plan for switching names.
- **Testing:** test clones before cut-over, with performance and integration tests against real dependencies.
- **Rollback:** decide what triggers a rollback and how to do it, before you need it.

## Migration documents

An architect produces: current-state and target **architecture diagrams**, a **wave plan** with dates and owners, a **runbook** for each cut-over (steps, checks, rollback), and the business case with TCO.

## Worked example

A retailer with 400 servers and an 18-month lease:

1. Run the discovery client for four weeks to capture month-end peaks.
2. Group assets by application; drop 60 servers nobody uses (the retire option).
3. Use right-sized recommendations and a TCO report for the business case.
4. Use dependency mapping to plan six waves: a pilot of internal tools, then stores, then the order system with its database.

## Try it

1. In the console, open **Migration Center** and look at the **Getting started** page.
2. Download the **asset import templates** (CSV) and note which fields an import needs.
3. If you have test data, create a small import and a group, and open a pricing report. Delete the import afterwards.

## Exam tips

- "Don't know what we have" or "need a TCO for the business case": Migration Center.
- Move dependent systems in the same wave; start with a low-risk pilot.
- Collect performance data over weeks to right-size, not just a single snapshot.
- Plan connectivity, IP ranges and DNS before cut-over.

## Key terms

- **TCO:** total cost of ownership, including hardware, licences, power, staff and facilities.
- **Wave:** a group of workloads migrated together.
- **Right-sizing:** choosing a machine size from real usage.
- **Runbook:** step-by-step instructions for a cut-over and its rollback.
