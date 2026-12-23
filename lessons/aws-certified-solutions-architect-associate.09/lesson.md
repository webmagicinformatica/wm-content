# Designing elastic, stateless web tiers on EC2

A shop's website runs on one EC2 instance. It slows down during every sale, and when the instance fails the shop is offline until someone restarts it. The fix is a **stateless, horizontally scaled** web tier: identical, disposable instances behind a load balancer, with all state kept somewhere shared.

## Vertical vs horizontal scaling

| | Vertical scaling (scale up) | Horizontal scaling (scale out) |
|---|---|---|
| How | A larger instance type | More instances |
| Downtime | Stop and start to resize | None; instances join while live |
| Limit | The largest instance size | Practically none |
| Failure | Still a single point of failure | Survives the loss of an instance or an AZ |
| Code changes | None | The application must be stateless |

## Move state out of the instance

Any instance must be able to serve any request, so nothing important can live only on one instance:

| State | Where it goes |
|---|---|
| User sessions | Amazon ElastiCache (Valkey, Redis OSS or Memcached), or Amazon DynamoDB with a time to live (TTL) |
| Uploaded files, generated reports | Amazon S3 |
| Files the app needs on a shared file system | Amazon EFS, mounted by every instance |
| Business data | Amazon RDS or Aurora (Multi-AZ), or DynamoDB |

Once state is external, instances are **disposable**: Auto Scaling can add, remove and replace them freely.

## The elastic web tier

1. **Amazon Route 53** resolves the domain to an **Application Load Balancer**.
2. The ALB spreads requests across an **Auto Scaling group** in **three Availability Zones**, with ELB health checks on so failed instances are replaced.
3. Sessions are stored in **ElastiCache**; uploads in **S3**.
4. Data lives in a **Multi-AZ** RDS database.

If one AZ fails, two thirds of the web tier keeps serving while the group launches replacements in the remaining AZs.

## Scale on the real bottleneck

| Bottleneck | Metric for target tracking |
|---|---|
| Compute-heavy pages | Average CPU utilisation |
| Many light requests; latency rises before CPU | ALB request count per target |
| Background workers reading a queue | SQS queue depth, ideally backlog per instance |

Choosing the wrong metric means scaling too late or not at all.

## Immutable deployments

Instead of patching instances in place:

1. Bake a new AMI with the new code or patches (EC2 Image Builder can automate this).
2. Create a new launch template version that uses it.
3. Roll it out with an **instance refresh**, or a blue/green deployment to a new group.
4. Roll back by returning to the previous launch template version.

No instance drifts from the others, because none is changed by hand.

## When the application cannot be changed

Some scenarios state that the application cannot be modified. The options are then:

- **Scale vertically**, accepting downtime to resize and the size ceiling.
- **Use a load balancer with sticky sessions**, so each user stays on the instance that holds their in-memory session. Load is uneven and a failed instance loses its users' sessions, but it needs no code changes.
- **Move a component to a managed service**, such as the database to Amazon RDS, which reduces operational work without code changes.

## Worked example

The shop moves its sessions from local memory to ElastiCache and its product images from local disk to S3. It builds an AMI with the application, creates a launch template, and runs an Auto Scaling group (minimum 3, maximum 15) across three AZs behind an ALB, with a target tracking policy on request count per target. A Route 53 alias record points `shop.example.com` at the ALB. During the next sale, the group grows to 12 instances and shrinks overnight; when one AZ has a problem, the site stays up.

## Try it

1. Look at an application you know and list everything it stores locally: sessions, uploads, caches, logs, configuration.
2. For each, write down where it would go in the table above.
3. Nothing is created, so there is nothing to clean up.

## Exam tips

- SAA-C03 questions about users losing sessions when instances change point to external session storage (ElastiCache or DynamoDB).
- "Highly available web tier" means an Auto Scaling group across at least two AZs behind a load balancer.
- "Scale based on the number of messages waiting" points to queue depth or backlog per instance.
- "The application cannot be changed" often points to sticky sessions, vertical scaling or a managed service.

## Key terms

- **Stateless**: an instance keeps no data that another instance would need.
- **Horizontal scaling**: adding instances rather than enlarging one.
- **Immutable deployment**: replacing instances with new ones built from a new image.
- **Backlog per instance**: queue messages divided by running instances, a common worker scaling metric.
- **Sticky session**: a load balancer cookie that keeps a user on one instance.
