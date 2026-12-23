# High availability and scalability: SLAs, scaling up, scaling out and elasticity

A ticket-selling website has two problems. When a server fails, the site goes down and sales stop. And when a famous band announces a tour, traffic jumps fifty times in a minute and the site crawls. The first problem is about **high availability**; the second is about **scalability**. The cloud helps with both, and the exam asks you to tell them apart.

## High availability

**High availability** means keeping a service **running**, with **as little downtime as possible**, **regardless of disruptions** such as a failed server, a failed rack or a failed datacenter. In Azure, you design for it by running **more than one instance** and spreading instances across **fault domains**, **availability zones** or even **regions**, so one failure doesn't take everything down.

## Service-level agreements

A **service-level agreement (SLA)** is Microsoft's **formal commitment** for a service's **uptime**, written as a **percentage** over a month.

| SLA | Maximum downtime per month (about) |
|---|---|
| 99% | 7 hours 18 minutes |
| 99.9% | 43 minutes |
| 99.95% | 22 minutes |
| 99.99% | 4 minutes |

- Each extra "nine" cuts the allowed downtime by about **ten times**.
- The SLA usually **rises** when you use **multiple instances** or **zone redundancy**. For example, VMs spread across availability zones get a higher SLA than a single VM.
- If Microsoft misses the SLA, customers can claim **service credits** (a discount on the bill), according to the SLA's terms.
- Free and preview services usually have **no SLA**.

## Scalability

**Scalability** is the ability to **adjust resources to meet demand**. When demand rises, add resources; when it falls, remove them, and because you pay for what you use, you **stop paying** for the extra when you scale back down.

There are two ways to scale.

### Vertical scaling: scale up or down

Give **one resource more or less power**: more **CPUs** and **memory**, or fewer. For example, resize a VM from 2 vCPUs to 8 vCPUs. It's simple, but there's a limit to how big one machine can get, and resizing can mean a restart.

### Horizontal scaling: scale out or in

**Add or remove instances**: go from 2 web servers to 10, then back to 2. A **load balancer** spreads traffic across them. There's almost no upper limit, and if one instance fails, the others keep serving, which also helps availability.

## Elasticity

**Elasticity** is scaling **automatically** as demand changes. In Azure, **autoscale** rules do it for you: for example, add an instance when average CPU goes above 70%, remove one when it drops below 30%. Elasticity means you don't have to watch the traffic yourself.

## Telling them apart

| Term | Question it answers |
|---|---|
| **High availability** | Does it **stay up** when something fails? |
| **Scalability** | Can it **grow (or shrink)** to meet demand? |
| **Elasticity** | Does it scale **automatically**? |
| **Scale up** | Bigger machine |
| **Scale out** | More machines |

## A worked example

1. The ticket site runs **three web instances across three availability zones**, so one zone failing doesn't stop sales (**high availability**, higher **SLA**).
2. When the tour is announced, **autoscale** adds instances as CPU rises (**elasticity**, **scaling out**).
3. The database is resized to a larger tier for the sale day (**scaling up**), then back afterwards.
4. After the rush, instances are removed, and the bill drops.

## Exam tips

- **Scale up** = more power for one resource; **scale out** = more instances.
- **Elasticity** = scaling **automatically**.
- A **higher SLA percentage** means **less** allowed downtime.

## Key terms

- **SLA**: a formal uptime commitment.
- **Service credit**: a refund or discount when an SLA is missed.
- **Autoscale**: rules that add or remove instances automatically.
