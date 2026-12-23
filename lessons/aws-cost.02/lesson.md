# Beyond On-Demand: Dedicated Hosts, Dedicated Instances, Capacity Reservations and Reserved Instance flexibility

A retailer has three different needs. Its database software is licensed per physical processor core. Its big sale day must not fail because an instance type runs out in one Availability Zone. And its finance team wants the Reserved Instances bought last year to keep saving money after the developers change instance sizes. On-Demand, Savings Plans, Reserved Instances and Spot don't answer all of that on their own. This topic covers the options that do.

## Dedicated Instances

**Dedicated Instances** are EC2 instances that run on hardware dedicated to a single customer. Other customers' instances never share that physical server. You are billed **per instance**, and you don't see or control the underlying server: AWS may place your instances on different dedicated hardware over time.

## Dedicated Hosts

A **Dedicated Host** is a **whole physical server** set aside for your use. You can see its **sockets and physical cores**, and you control instance placement on it. That matters for:

- **Bring your own licence (BYOL)** software licensed per socket or per core, such as some database and operating system licences.
- Some compliance or regulatory requirements for physical isolation.

Dedicated Hosts are generally the most expensive EC2 option, because you pay for the whole server.

| | Dedicated Instances | Dedicated Hosts |
|---|---|---|
| Hardware | Single-tenant | Single-tenant whole server |
| Billing | Per instance | Per host |
| Socket and core visibility | No | Yes |
| Best for | Isolation | BYOL per-core licences, compliance |

## On-Demand Capacity Reservations

An **On-Demand Capacity Reservation** reserves capacity for a chosen instance type in **one Availability Zone**, for **any duration** you choose. You pay the On-Demand rate for the reserved capacity **whether you use it or not**. It is like booking a table at a restaurant: you pay for it whether you turn up or not.

It has no term commitment and gives no discount by itself. To get a discount, combine it with **Savings Plans** or **Regional Reserved Instances**, which apply to the reserved capacity.

## Reserved Instances: types and terms

- **Standard RIs** give the bigger discount, but you can't change the instance family.
- **Convertible RIs** give a smaller discount, but you can exchange them for RIs with different attributes, such as another instance family.
- **Terms**: 1 year or 3 years.
- **Payment**: All Upfront, Partial Upfront or No Upfront. Paying more up front gives a bigger discount.
- **Scope**: a **zonal RI** applies in one Availability Zone and **reserves capacity** there. A **Regional RI** applies in any AZ in the Region but **doesn't reserve capacity**.

## Reserved Instance flexibility

**Regional Linux RIs** (with default tenancy) have **size flexibility**: the discount applies to any size in the same instance family, using a normalisation factor. For example, a Regional RI bought for one large instance can cover two instances that are half that size in the same family. Regional RIs also apply across Availability Zones in the Region.

## Sharing in AWS Organizations

With **consolidated billing** in AWS Organizations, RI and Savings Plans discounts are **shared across all accounts** in the organization by default. If one account doesn't use its RI in a given hour, the discount can apply to matching usage in another account. The **management account** can turn sharing off for specific accounts.

## Choosing

| Need | Option |
|---|---|
| Steady baseline usage | Savings Plans or Reserved Instances |
| Per-core or per-socket licences, physical isolation rules | Dedicated Hosts |
| Single-tenant hardware without managing a host | Dedicated Instances |
| Guaranteed capacity for an event in one AZ | On-Demand Capacity Reservation |
| Interruptible, flexible work | Spot Instances |

## Worked example

The retailer puts its per-core licensed database on a **Dedicated Host**. Two weeks before the sale it creates a **Capacity Reservation** in one AZ for the sale period and cancels it afterwards. Its Regional Linux RI bought for one large instance now covers two smaller instances in the same family, and because of consolidated billing, unused RI hours in one account apply to another account's matching instances.

## Try it

1. In the EC2 console, open **Capacity Reservations** and choose **Create Capacity Reservation**. Look at the fields (instance type, Availability Zone, end date) and cancel without creating one, because a reservation is billed whether used or not.
2. Open **Reserved Instances** and choose **Purchase Reserved Instances**. Compare offering classes (Standard and Convertible), terms and payment options, without buying.
3. Nothing was created, so there is nothing to clean up.

## Exam tips

- Per-socket or per-core licences (BYOL) point to **Dedicated Hosts**.
- Guaranteed capacity in a specific AZ with no long-term commitment points to an **On-Demand Capacity Reservation**.
- **Convertible RIs** can change instance family; **Standard RIs** give the larger discount.
- Only **zonal RIs** reserve capacity; Regional RIs give size and AZ flexibility.
- In AWS Organizations, RI and Savings Plans discounts are shared across accounts by default.

## Key terms

- **Tenancy**: whether hardware is shared or dedicated to one customer.
- **BYOL**: bring your own licence.
- **Capacity Reservation**: reserved EC2 capacity in one AZ, billed at On-Demand rates.
- **Size flexibility**: an RI discount applying across sizes in one instance family.
- **Consolidated billing**: one bill for all accounts in an organization.
