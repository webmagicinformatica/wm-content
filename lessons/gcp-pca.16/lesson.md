# Licensing and the financial impact of a migration: BYOL, licence-included images and TCO

A finance director asks a simple question: "Will moving to the cloud save us money?" The honest answer depends on details that are easy to miss: software licences that cost more than the servers they run on, two environments running in parallel during the move, and discounts you only get if you commit. An architect has to work these out and present them clearly, because the business case decides whether the migration happens at all.

## Licence-included or bring your own

| Option | How it works | Good when |
|---|---|---|
| **Licence-included (premium) images** | Windows Server, SQL Server, Red Hat Enterprise Linux or SUSE Linux Enterprise Server licences are billed with the VM, per use | You don't own licences, or want flexibility to scale down |
| **Bring your own licence (BYOL)** | You use licences you already own | You have paid-up licences and the terms allow the move |

Licence terms decide what's allowed. Some licences can move to shared cloud servers (Microsoft **License Mobility** through Software Assurance covers products such as SQL Server). Others, especially per-core or per-socket licences for Windows Server, need dedicated hardware.

## Sole-tenant nodes for BYOL

**Sole-tenant nodes** are Compute Engine servers dedicated to your project. They let you:

- Bring licences that are tied to physical cores or sockets.
- Track core and socket use for licence reporting.
- Keep VMs on the same physical server where terms require it (a **restart in place** maintenance policy helps).

They cost more than shared VMs, so compare the licence savings with the node cost.

## Databases and Oracle

Database licences are often the biggest line in the business case.

- **Oracle:** options include **Bare Metal Solution** (dedicated hardware for licensing and certification) and **Oracle Database@Google Cloud** (Oracle's database services running in Google Cloud data centres). Check Oracle's licensing terms for each.
- **Move to an open engine:** converting Oracle or SQL Server to Cloud SQL for PostgreSQL or AlloyDB removes the commercial licence, but needs schema and code changes (Database Migration Service with a conversion workspace helps).

## The financial picture

- **CapEx to OpEx:** buying hardware every few years becomes a monthly bill that follows use.
- **TCO:** compare full costs: hardware, licences, power, space, staff and support on-premises versus compute, storage, network, licences and operations in the cloud. Migration Center's TCO reports help.
- **Discounts:** **committed use discounts** (one or three years) for steady workloads, **sustained use discounts** for some machine types, **Spot VMs** for fault-tolerant batch work.
- **Programmes and credits:** Google offers migration programmes (such as the Rapid Migration and Modernization Program) that can include assessments and credits. Ask your account team.

## The overlap cost

During a migration you run **two environments**: the data centre (until the lease ends) and Google Cloud. Plan for it:

- Shorten the overlap with a clear wave plan.
- Decommission servers as soon as each wave is stable.
- Show the overlap as a temporary bump in the business case, not a surprise.

## Reporting the business case

A good business case has four parts: **costs** (one-off migration costs and running costs), **savings** (hardware, facilities, licences, staff time), **risks** (licence audits, overlap, skills) and a **timeline** that shows when savings start.

## Worked example

A company runs 200 Windows Server VMs and 20 SQL Server databases.

- Windows Server licences are per-core without mobility rights, so the team compares sole-tenant nodes with BYOL against licence-included images. Licence-included wins for 150 small VMs that scale down at night; sole-tenant BYOL wins for 50 steady large ones.
- SQL Server with Software Assurance uses License Mobility on shared VMs.
- Three-year committed use discounts cover the steady base.
- The business case shows a six-month overlap and savings from month nine.

## Try it

1. Open the **Google Cloud pricing calculator** and add a Compute Engine instance.
2. Switch the operating system between a free Linux image and Windows Server, and see the licence line change.
3. Add a one-year and a three-year committed use discount and compare totals.

## Exam tips

- Per-core licences without mobility rights: sole-tenant nodes with BYOL.
- No licences owned, variable demand: licence-included images.
- Steady workloads: committed use discounts.
- Remove licence cost long term: move to an open engine, with the effort that implies.
- Always include the overlap of two environments.

## Key terms

- **BYOL:** bring your own licence.
- **Sole-tenant node:** a physical server dedicated to your VMs.
- **CapEx / OpEx:** capital spending up front versus operating spending over time.
- **Committed use discount:** a lower price in exchange for a one- or three-year commitment.
