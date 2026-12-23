# Cloud economics: fixed vs variable costs, total cost of ownership, licensing and rightsizing

A finance manager compares two numbers: the price of a new server, and the monthly bill for a similar virtual server on AWS. Over three years, the server looks cheaper. But the comparison is missing most of the costs. Cloud economics is about comparing the **whole** cost, and about the new ways the cloud lets you save.

## Fixed costs and variable costs

- **Fixed costs** don't change with how much you use. On premises, most IT costs are fixed: servers, storage arrays, network equipment, data centre space, bought up front as **capital expense (CapEx)** and depreciated over years.
- **Variable costs** rise and fall with use. In the cloud, most costs are **operating expense (OpEx)**: you pay per hour, per gigabyte or per request, and stop paying when you stop using.

Variable costs make it cheap to start, cheap to experiment and cheap to stop. They also mean that costs grow with usage, so they must be watched.

## What on-premises really costs

A fair comparison counts more than the hardware:

- **Facilities**: space, power, cooling, physical security.
- **Hardware**: servers, storage and network, plus spares, and a **refresh** every few years.
- **Software**: operating system, virtualisation and database licences, and support contracts.
- **People**: staff time to rack, patch, back up and repair.
- **Over-provisioning**: capacity bought for the peak and idle the rest of the time.
- **Opportunity cost**: weeks of waiting for hardware delay new products.

## Total cost of ownership (TCO)

**Total cost of ownership** compares everything it takes to run a workload on premises with everything it takes on AWS, over the same period. **Migration Evaluator** helps build that business case from data about your current servers, and **AWS Pricing Calculator** estimates the AWS side.

## Licensing: bring your own or included

| Model | What it means | When it fits |
|---|---|---|
| **License included** | The software licence is part of the AWS price (for example Windows Server on Amazon EC2, or SQL Server on Amazon RDS) | No existing licences, or you want flexibility to stop any time |
| **Bring Your Own License (BYOL)** | You use licences you already own on AWS, subject to the vendor's terms; some need **Dedicated Hosts** (per-socket or per-core licences) | You already own licences with years of value left |

**AWS License Manager** tracks licences across accounts and helps you stay within your entitlements.

## Rightsizing

**Rightsizing** means matching instance types and sizes to what a workload actually uses. A server running at 10% CPU all month is paying for 90% it doesn't use. **AWS Compute Optimizer** and **AWS Cost Explorer** give rightsizing recommendations based on usage data. Because changing size in the cloud takes minutes, rightsizing is a habit, not a project.

## Automation saves money

- Stop development and test environments outside working hours.
- Scale with demand using Auto Scaling, instead of running for the peak.
- Rebuild from templates instead of spending hours repairing.

## Economies of scale

AWS buys hardware, power and network capacity at a scale few companies can match. Those lower costs have been passed on to customers as **price reductions** over time.

## Worked example

A team compares a three-year on-premises plan for a web application with AWS:

| On premises | On AWS |
|---|---|
| Buy servers sized for the yearly peak | Run small instances, scale out for the peak |
| Data centre space, power, cooling | Included in AWS prices |
| Staff time for hardware and patching | Managed services reduce it |
| Hardware refresh in year four | No refresh to plan |

The AWS side is not automatically cheaper; it is cheaper when the team rightsizes, scales with demand and switches off what it doesn't need.

## Try it

1. Open **AWS Pricing Calculator** and estimate one small Amazon EC2 instance running all month, then the same instance running only 40 hours a week.
2. Compare the two monthly figures. Save nothing; nothing to clean up.

## Exam tips

- "No up-front investment" or "pay only for what you use" means **variable expense** (OpEx) instead of fixed expense (CapEx).
- On-premises costs include facilities, power, cooling, staff, hardware refresh and idle capacity: questions about TCO count all of them.
- **BYOL** uses licences you already own; **license included** puts the licence in the AWS price.
- Rightsizing tools: **AWS Compute Optimizer** and **AWS Cost Explorer**; licence tracking: **AWS License Manager**.

## Key terms

- **CapEx / OpEx**: up-front capital spending vs ongoing operating spending.
- **Total cost of ownership (TCO)**: the full cost of running a workload over a period.
- **BYOL**: Bring Your Own License.
- **Rightsizing**: matching resources to actual use.
