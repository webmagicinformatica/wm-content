# EC2 purchasing options: On-Demand, Savings Plans, Reserved Instances and Spot

Two companies can run exactly the same EC2 instances all year and pay very different amounts. The difference is how they buy compute. Each purchasing option trades some flexibility for a lower price, and most real workloads mix several of them.

## On-Demand

- Pay for compute **by the second** for Linux and Windows instances (60-second minimum); some other operating systems bill by the hour.
- **No commitment**: start and stop at any time.
- The **highest** hourly rate. Right for new, short-lived, spiky or unpredictable workloads.

## Savings Plans and Reserved Instances

You commit to steady usage for **1 or 3 years** in exchange for a discount of **up to about 72%** compared with On-Demand. Paying all upfront and choosing three years gives the deepest discount; no-upfront payment is also available.

| Option | You commit to | Flexibility |
|---|---|---|
| **Compute Savings Plan** | A spend per hour ($/hour) | Any instance family, size, Region, OS and tenancy; also AWS Fargate and AWS Lambda |
| **EC2 Instance Savings Plan** | A spend per hour in one family and Region | Any size, OS and tenancy within that family and Region; bigger discount |
| **Reserved Instances** | A specific instance configuration | Standard RIs give the largest discount; Convertible RIs can be exchanged for other configurations |

Usage above the commitment is charged at On-Demand rates. For most new commitments, Savings Plans are simpler than Reserved Instances. Check the current pricing pages for the exact discounts.

## Spot Instances

- Use spare EC2 capacity at discounts of **up to about 90%**.
- When AWS needs the capacity back, it interrupts the instance with a **two-minute notice**, available from instance metadata and Amazon EventBridge.
- Suits **stateless, fault-tolerant, flexible** work: batch jobs, data processing, CI builds, rendering, test environments, and web servers behind a load balancer.
- Does not suit a single database, or anything that cannot be interrupted.
- Be flexible: allow several instance types and Availability Zones so one capacity change does not interrupt everything.

## On-Demand Capacity Reservations

A Capacity Reservation guarantees capacity for an instance type in **one Availability Zone**, for as long as you keep it. You pay the On-Demand rate whether or not instances use it, with no term commitment, and a Savings Plan can reduce that rate. Use it for planned events, critical launches or disaster recovery capacity.

## Dedicated Hosts and Dedicated Instances

| | Dedicated Host | Dedicated Instance |
|---|---|---|
| What you get | A whole physical server for your use | Instances on hardware not shared with other customers |
| Host visibility | Sockets, cores and host ID visible; you control placement | No visibility or control of the host |
| Typical reason | Bring-your-own licences counted per socket or core; strict compliance | Isolation requirements without licence needs |

## Mixing options

A retail site's daily load might be covered like this:

| Part of the load | Option |
|---|---|
| Steady 24/7 baseline | Compute Savings Plan |
| Daytime peaks, handled by Auto Scaling | On-Demand |
| Nightly batch recommendations job | Spot Instances |
| Extra capacity for a planned sale | On-Demand Capacity Reservation |

## Worked example

A company runs 20 instances all day, rising to 50 at peak, and a nightly batch job on 30 instances. It buys a Compute Savings Plan sized for the 20-instance baseline, so the commitment is fully used; the extra 30 daytime instances run On-Demand under Auto Scaling; the batch job runs on Spot across several instance types and AZs, with checkpoints so an interrupted task restarts where it left off. Before its annual sale, it creates a Capacity Reservation for the expected extra instances and cancels it afterwards.

## Try it

1. In the AWS Billing and Cost Management console, open **Savings Plans > Recommendations** and see what AWS suggests based on your recent usage (there may be none for a new account).
2. In the EC2 console in `us-east-1`, open **Spot Requests > Pricing history** and view the recent Spot price for a small instance type.
3. Nothing is created, so there is nothing to clean up.

## Exam tips

- "Steady, predictable usage for one or three years" points to Savings Plans or Reserved Instances.
- "Can be interrupted", "fault-tolerant" or "flexible start time" with "most cost-effective" points to Spot.
- "Guaranteed capacity in a specific AZ, no long-term commitment" points to an On-Demand Capacity Reservation.
- "Per-socket or per-core licences" points to Dedicated Hosts.
- Compute Savings Plans also cover Fargate and Lambda.

## Key terms

- **On-Demand**: pay-as-you-go compute with no commitment.
- **Savings Plan**: a 1- or 3-year commitment to an hourly spend for a discount.
- **Reserved Instance**: a 1- or 3-year commitment to an instance configuration.
- **Spot Instance**: spare capacity at a discount, with a two-minute interruption notice.
- **Dedicated Host**: a physical server dedicated to one customer.
