# High availability, scalability, elasticity and agility on AWS

A ticket website goes on sale at nine in the morning. At 8:59 it has a few hundred visitors; at 9:01 it has fifty thousand. At 9:05 one of its servers fails. Whether customers notice depends on four ideas that come up in almost every conversation about the cloud: **high availability**, **scalability**, **elasticity** and **agility**.

## High availability and fault tolerance

- **High availability** means a system keeps serving users when a part of it fails. On AWS the usual way is to run copies of your application in **more than one Availability Zone**, behind a load balancer. If one Availability Zone has a problem, the others carry on. Each Availability Zone has its own power and networking, and the zones in a Region are physically separate but joined by fast private links.
- **Fault tolerance** is a stronger promise: the system keeps working with **no interruption at all** when a component fails, usually by running fully redundant parts at the same time. High availability may allow a short recovery; fault tolerance aims for none.
- **Durability** is different again: it is about **not losing data**. Amazon S3, for example, is designed for very high durability by storing data redundantly across multiple Availability Zones. Data can be durable but briefly unavailable, and the exam likes that distinction.

## Scalability

**Scalability** is the ability to handle more load by adding resources.

| Direction | What changes | Example |
|---|---|---|
| **Scale up** (vertical) | A bigger server: more CPU or memory | Change an EC2 instance to a larger size |
| **Scale out** (horizontal) | More servers sharing the work | Add instances behind a load balancer |

Scaling out is usually preferred in the cloud: there is no ceiling of one machine's size, and many small servers also improve availability.

## Elasticity

**Elasticity** is scaling **out and back in automatically** as demand changes, so capacity follows the load and you pay only for what you use.

- **Amazon EC2 Auto Scaling** adds instances when load rises and removes them when it falls.
- **AWS Lambda** runs as many copies of a function as requests need, and nothing when there are none.
- **Amazon DynamoDB** on-demand capacity serves whatever traffic arrives and bills per request.

Scalability says *can it grow*; elasticity says *does it grow and shrink by itself, with demand*.

## Agility

**Agility** is how quickly you can try, change and release things. In the cloud a new environment is minutes away and costs little, so teams can run experiments, fail fast and cheaply, and release more often. Managed services add to agility because teams spend less time on undifferentiated work such as patching servers.

## Worked example: the ticket sale

| Moment | What happens | Idea |
|---|---|---|
| 8:59, quiet | Two small instances in two Availability Zones | High availability |
| 9:01, rush | Auto Scaling adds instances within minutes | Elasticity |
| 9:05, one instance fails | The load balancer stops sending it traffic; a replacement starts | High availability |
| 11:00, quiet again | Auto Scaling removes the extra instances | Elasticity (and lower cost) |
| Next week | The team tests a new queue feature in a copy of the setup for an afternoon | Agility |

## Try it

1. In the AWS Management Console, open **EC2**, then **Auto Scaling groups**, and read the Create Auto Scaling group page: note the minimum, desired and maximum capacity fields and the choice of subnets in several Availability Zones.
2. Cancel without creating anything. Nothing to clean up.

## Exam tips

- "Unpredictable or spiky traffic, pay only for what is used" points to **elasticity** (Auto Scaling, Lambda, DynamoDB on-demand).
- "Keep running if a data centre fails" points to **multiple Availability Zones** for **high availability**.
- "Experiment quickly and cheaply" or "faster time to market" points to **agility**.
- Scaling **out** (horizontal) adds instances; scaling **up** (vertical) makes one instance bigger.
- Durability (not losing data) is not the same as availability (being able to reach it).

## Key terms

- **High availability**: the system keeps serving when a component fails, usually by spreading across Availability Zones.
- **Fault tolerance**: no interruption at all when a component fails.
- **Scalability**: the ability to handle more load by adding resources.
- **Elasticity**: automatic scaling out and in to match demand.
- **Agility**: the speed at which a team can try, change and release.
