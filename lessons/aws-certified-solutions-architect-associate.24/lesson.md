# Cost-optimized compute: right-sizing, Spot, Savings Plans and serverless

Compute is usually the largest line on an AWS bill, and the easiest to waste: oversized instances, servers running when nobody uses them, and steady workloads paying On-Demand rates. Cost optimization follows a simple order: right-size, then choose purchase options, then stop paying for idle time, then change the platform where the load shape suits it.

## 1. Right-size

- **AWS Compute Optimizer** analyses utilization metrics and recommends instance types and sizes for EC2 instances, Auto Scaling groups, EBS volumes, Lambda functions and ECS services on Fargate.
- **Cost Explorer right-sizing recommendations** highlight idle and underused EC2 instances.
- **Graviton** (AWS-designed Arm processors) instances often give better price-performance for workloads that run on Arm: most Linux applications, Java, Python, Node.js and containers built for Arm.
- Right-size before buying commitments, so you don't commit to capacity you don't need. Change one thing at a time and watch the metrics.

## 2. Purchase options

| Option | How it works | Best for |
|---|---|---|
| **On-Demand** | Pay per second or hour, no commitment | Short, unpredictable peaks; new workloads |
| **Savings Plans** | Commit to a spend per hour for 1 or 3 years for a lower rate. **Compute Savings Plans** apply across instance families, sizes, Regions, Fargate and Lambda; **EC2 Instance Savings Plans** give a deeper discount for one family in one Region | The steady base load |
| **Reserved Instances** | Commit to an instance configuration for 1 or 3 years; Standard or Convertible | Steady EC2 (and RDS) use |
| **Spot Instances** | Spare capacity at a large discount; AWS can reclaim with a **two-minute warning** | Interruptible, flexible work: batch, CI, rendering, big data, stateless web behind Auto Scaling |

Spot best practices: diversify across instance types and Availability Zones, use the **price-capacity-optimized** allocation strategy, checkpoint long jobs, and handle the interruption notice.

## 3. Don't pay for idle capacity

- **Auto Scaling** with target tracking adds and removes instances with load.
- **Scheduled scaling** sets non-production groups to zero outside office hours. Stopped instances don't pay for compute, only for attached EBS storage (and any Elastic IP addresses).
- **EC2 hibernation** saves RAM to the encrypted EBS root volume, so long-warming instances resume where they left off.
- Match availability to the workload class:

| Class | Availability | Cost lever |
|---|---|---|
| Production | Multi-AZ, always on | Savings Plans for the base, Auto Scaling for peaks |
| Development and test | One AZ, office hours | Scheduled stop/start, smaller sizes, Spot where possible |

## 4. Serverless and containers

| | Lambda and Fargate | EC2 |
|---|---|---|
| Load shape | Spiky, unpredictable or mostly idle | Steady, high utilization |
| Billing | Per request and duration (Lambda), per vCPU and memory per second (Fargate) | Per instance per second or hour |
| Operations | No servers to manage | You patch and scale |
| Cost per unit at high, steady load | Usually higher | Usually lower, especially with Savings Plans |

Fargate also works with Fargate Spot for interruptible tasks, and Compute Savings Plans cover Fargate and Lambda.

## Worked example

Forty m-family instances averaging 15% CPU:

1. Compute Optimizer recommends smaller sizes; 25 move to Graviton equivalents after testing.
2. The production base (10 instances) is covered by a Compute Savings Plan; daytime peaks scale with On-Demand.
3. Development groups scale to zero at 20:00 and back at 08:00 on weekdays.
4. The nightly batch moves to Spot across five instance types with checkpoints.
5. A rarely used internal API moves from two always-on instances to Lambda.

## Try it

1. Open **AWS Compute Optimizer** (opt in if asked; it is free) and look at EC2 recommendations once data is available.
2. Open **Cost Explorer > Savings Plans > Recommendations** and note the suggested commitment.
3. In the EC2 console, open **Spot Requests > Pricing history** to see Spot prices for an instance type.
4. Nothing is created, so there is nothing to clean up.

## Exam tips

- Scenario questions about "interruptible", "can be restarted" or "fault-tolerant batch" point to Spot Instances.
- "Steady usage for one or three years" points to Savings Plans or Reserved Instances; "flexibility across instance families, Regions and Lambda" points to Compute Savings Plans.
- "Development environments idle at night" points to scheduled scaling or stopping instances.
- "Spiky or infrequent traffic" points to Lambda or Fargate; "steady, high utilization" points to EC2 with commitments.
- Right-size before committing; Compute Optimizer is the right-sizing tool.

## Key terms

- **Right-sizing**: matching instance size to actual need.
- **Savings Plan**: an hourly spend commitment for a lower rate.
- **Spot Instance**: spare EC2 capacity at a discount that can be reclaimed.
- **Graviton**: AWS-designed Arm processors for EC2.
- **Hibernation**: stopping an instance with its memory saved to disk.
