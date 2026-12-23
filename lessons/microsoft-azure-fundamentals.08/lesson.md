# Reliability and predictability: resilience, performance and costs you can forecast

A travel company's booking system must keep working when things go wrong, respond quickly whether ten people or ten thousand are booking, and cost roughly what the finance team planned. Those are three promises: **reliability**, **performance predictability** and **cost predictability**. The exam lists them among the **benefits of using cloud services**.

## Reliability

**Reliability** is the ability of a system to **recover from failures and keep working**. Failures will happen: disks break, servers crash, networks drop and, rarely, a whole region has trouble. A reliable system expects that and keeps going.

The cloud helps because of its **global, decentralised design**:

- **Availability zones**: separate datacenters within a region, with their own power, cooling and networking. Run copies of your app in several zones, and one zone failing doesn't stop you.
- **Multiple regions**: deploy to a second region, or replicate data to one, for **disaster recovery** if a whole region is affected.
- **Managed services** that replicate data and replace failed instances automatically.
- **Backup** and **site recovery** services that copy your data and machines to another location.

Reliability and **high availability** are related: high availability is about keeping downtime low; reliability is the broader ability to **recover** and keep working.

## Reliability is shared

Microsoft builds reliable **infrastructure**, but your **application** is reliable only if you design it that way. A single VM in one zone has no copy to fail over to, however good the datacenter is. Decide for each workload:

- How much **downtime** can the business accept? This is often called the **recovery time objective (RTO)**.
- How much **data** can it afford to lose? This is the **recovery point objective (RPO)**.

Lower targets need more copies and more regions, and cost more, so match the design to what the workload really needs.

## Predictability

Predictability means you can **forecast** how your system will behave and what it will cost.

### Performance predictability

**Performance predictability** means users get a **consistent experience**, whatever the load. The cloud provides tools for this:

- **Autoscaling**: add resources when demand rises, so response times stay steady.
- **Load balancing**: spread traffic across instances, so no single one is overloaded.
- **High availability**: keep enough instances healthy to serve everyone.

### Cost predictability

**Cost predictability** means you can **forecast** cloud spending and keep it within budget:

- **Before** you build, estimate costs with the **Azure pricing calculator**.
- **While** you run, track real spending and forecasts with **Microsoft Cost Management**, with **budgets** and **alerts**.
- **Commit** with **reservations** or a **savings plan**, so steady workloads have a fixed, discounted price.
- Use **cost analysis** to see trends and spot surprises early.

## Frameworks that help

- The **Microsoft Azure Well-Architected Framework** gives guidance for building good workloads. Its five pillars are **reliability**, **security**, **cost optimisation**, **operational excellence** and **performance efficiency**.
- The **Microsoft Cloud Adoption Framework for Azure** guides an organisation through **adopting** the cloud: strategy, planning, readiness, migration, governance and management.

## A worked example

1. The booking system runs in **three availability zones**, and its database replicates to a **second region** (**reliability**).
2. **Autoscale** and a **load balancer** keep page loads under two seconds during a holiday sale (**performance predictability**).
3. The team estimated the monthly cost with the **pricing calculator**, bought **reservations** for steady servers, and set a **budget** with alerts in **Cost Management** (**cost predictability**).
4. When a zone has a power problem, traffic moves to the other zones and bookings continue.

## Exam tips

- Clue words: **"recover from a region outage"** = **reliability**; **"consistent performance"** = **performance predictability**; **"forecast costs"** = **cost predictability**.
- **Pricing calculator** = estimate before; **Cost Management** = track after.
- **Well-Architected Framework** = how to design workloads; **Cloud Adoption Framework** = how to adopt the cloud.

## Key terms

- **Reliability**: the ability to recover from failures and continue working.
- **Disaster recovery**: restoring service in another location after a major outage.
- **Predictability**: being able to forecast performance and cost.
