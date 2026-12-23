# Right-sizing EC2: Compute Optimizer, metrics, tags, Graviton and placement groups

Most EC2 fleets have two problems at once: some instances are too big and waste money, and a few are too small and slow everything down. Right-sizing means matching each workload to the instance type, size and placement that fits its real use, and checking again as the workload changes.

## Start with the metrics

| Metric | Tells you | Watch for |
|---|---|---|
| `CPUUtilization` | how busy the vCPUs are | weeks under 10%: oversized; sustained near 100%: undersized |
| `NetworkIn` / `NetworkOut` | traffic volume | close to the instance type's network limit |
| `CPUCreditBalance` | credits left on a burstable instance | falling to zero |
| `CPUSurplusCreditBalance` | credits borrowed in unlimited mode | charges for surplus credits |
| `mem_used_percent` (CloudWatch agent) | memory use | high memory with low CPU: a memory-optimised family |

EC2 can't see inside the operating system, so **memory and disk use need the CloudWatch agent**.

## Burstable instances and CPU credits

T instances (T3, T3a, T4g) earn **CPU credits** while running below a baseline and spend them to burst above it.

- **Standard mode**: when credits run out, the instance is held at its baseline. Symptom: an instance that is fine for an hour and then crawls, with `CPUCreditBalance` at zero.
- **Unlimited mode** (the default for T3 and T4g): the instance can keep bursting, and you pay for surplus credits if the average stays above baseline.

If a T instance runs above baseline most of the time, a fixed-performance instance such as M7g or C7i is usually cheaper and faster.

## Instance families

- **General purpose** (M, T): balanced.
- **Compute optimised** (C): batch, web servers, encoding.
- **Memory optimised** (R, X): databases, in-memory caches.
- **Storage optimised** (I, D): high local disk IOPS or throughput.
- **Accelerated computing** (P, G, Inf, Trn): GPUs and machine learning chips.

**AWS Graviton** (the `g` in M7g, C7g, R8g) uses AWS-designed Arm processors and usually gives better price-performance for Linux workloads whose software runs on Arm.

## AWS Compute Optimizer

Compute Optimizer uses machine learning on your CloudWatch metrics to recommend better resources for:

- EC2 instances and Auto Scaling groups
- EBS volumes
- Lambda functions (memory size)
- Amazon ECS services on Fargate
- some RDS and Aurora databases, and commercial software licences

Each finding is **Under-provisioned**, **Over-provisioned** or **Optimized**, with options and estimated savings and performance risk. You **opt in** first (per account, or for the organization from the management account). It needs about **30 hours** of metrics, looks back 14 days by default (93 days with the paid enhanced infrastructure metrics setting), and **only recommends memory changes if the CloudWatch agent sends memory metrics**.

## Tags for ownership

**Cost allocation tags** (such as `Owner`, `Team`, `Environment`) must be activated in the Billing console before they appear in Cost Explorer and the Cost and Usage Report. With them, a list of idle or oversized instances becomes a list of people to talk to. Tag policies in AWS Organizations keep tag keys and values consistent.

## Placement groups

| Type | Layout | Use for |
|---|---|---|
| **Cluster** | packed close together in one Availability Zone | lowest latency and highest throughput between instances (HPC) |
| **Spread** | each instance on separate hardware, up to 7 running instances per AZ per group | a few critical instances that must not fail together |
| **Partition** | groups of instances on separate racks, up to 7 partitions per AZ | large distributed systems such as HDFS, Cassandra and Kafka |

If a cluster placement group launch fails with **insufficient capacity**, launch all instances in one request, use one instance type, or stop and start all instances to try again.

## Networking features

- **Enhanced networking (ENA)**: higher bandwidth and packet rates, lower latency; on by default on current instance types.
- **Elastic Fabric Adapter (EFA)**: ENA plus OS-bypass for tightly coupled HPC and machine learning training.
- **EBS-optimised**: dedicated bandwidth to EBS, the default on current instance types. Each type also has a maximum EBS bandwidth, which can be the real limit on disk speed.

## Try it

1. In **AWS Compute Optimizer**, check whether your account is opted in, and opt in if you are happy to.
2. Open **EC2 > Instances**, choose an instance, and open its **Monitoring** tab to read CPU and network.
3. For a T instance, find `CPUCreditBalance` in CloudWatch.

## Exam tips

- Memory recommendations need the CloudWatch agent.
- T instance slow after a while: CPU credits exhausted; use unlimited mode or a fixed-performance type.
- Lowest latency between instances: cluster placement group. Separate hardware for a few instances: spread.
- Better price-performance with a supported Linux stack: Graviton.

## Key terms

- **Right-sizing**: matching instance type and size to measured use.
- **CPU credit**: a unit of burst capacity on T instances.
- **Placement group**: a rule for where EC2 places instances on hardware.
