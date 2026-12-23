# Amazon EC2 instances: families, AMIs, storage and user data

The Amazon EC2 launch page offers hundreds of instance types with names like `m7g.large` and `r6i.4xlarge`. Choose badly and you either pay for capacity you never use or your application runs slowly. This page explains how to read the names, pick a family and size, and launch identical, well-configured instances from AMIs and launch templates.

## Reading an instance type name

`m7g.large` breaks down as:

| Part | Meaning |
|---|---|
| `m` | Family: general purpose |
| `7` | Generation: higher is newer, usually better price-performance |
| `g` | Extra capability: AWS Graviton (Arm) processor |
| `large` | Size |

Other common extras: `i` (Intel), `a` (AMD), `d` (local NVMe instance store), `n` (enhanced networking). Each size step (`large`, `xlarge`, `2xlarge`, ...) roughly doubles vCPUs and memory. **Right-sizing** means choosing the smallest size that meets the workload's measured needs; AWS Compute Optimizer can recommend sizes from CloudWatch metrics.

## Instance families

| Family | Letters | Fits |
|---|---|---|
| General purpose | M, T (burstable) | Web and application servers, mixed workloads |
| Compute optimized | C | Batch processing, media encoding, high-traffic web servers |
| Memory optimized | R, X | Large databases, in-memory caches, analytics |
| Storage optimized | I, D | High local I/O, very large local data sets |
| Accelerated computing | P, G, Inf, Trn | ML training and inference, graphics |

**T instances** run at a baseline CPU level and spend CPU credits to burst above it, which suits workloads that are usually quiet with short peaks. **Graviton** instances (a `g` after the generation) often give the best price-performance for software that runs on Arm.

## AMIs and launch templates

- An **Amazon Machine Image (AMI)** is a template of the root volume (operating system and software) plus launch settings such as block device mappings.
- A **golden AMI** is your own hardened image with patches and agents preinstalled. **EC2 Image Builder** automates building, testing and distributing such images.
- A **launch template** stores the AMI, instance type, security groups, key pair, **instance profile** (IAM role), storage and user data. Templates are **versioned**, and Auto Scaling groups launch from them.

## User data and instance metadata

**User data** is a script passed at launch. By default it runs once, as root, at the first boot:

```bash
#!/bin/bash
dnf install -y nginx
systemctl enable --now nginx
```

Code on the instance reads facts about itself from the **instance metadata service** at `169.254.169.254`. With **IMDSv2**, a session token is required:

```bash
TOKEN=$(curl -s -X PUT "http://169.254.169.254/latest/api/token" \
  -H "X-aws-ec2-metadata-token-ttl-seconds: 300")
curl -s -H "X-aws-ec2-metadata-token: $TOKEN" \
  http://169.254.169.254/latest/meta-data/instance-id
```

The command prints the instance ID, such as `i-0abc...`. Requiring IMDSv2 (in the launch template or instance settings) blocks a common way of stealing role credentials through request forgery.

## Root volume: EBS or instance store

| | Amazon EBS | Instance store |
|---|---|---|
| Attachment | Network-attached | Physically attached to the host |
| Persistence | Survives stop and start; snapshots for backup | Lost on stop, hibernate or terminate (survives reboot) |
| Best for | Root volumes, databases, anything important | Scratch data, caches, buffers |

## Placement groups and hibernation

| Strategy | What it does | Use for |
|---|---|---|
| **Cluster** | Packs instances close together in one AZ | Lowest latency, highest throughput between instances |
| **Spread** | Places each instance on distinct hardware | A small number of critical instances |
| **Partition** | Divides instances into partitions on separate racks | Hadoop, Cassandra, Kafka |

**Hibernation** writes the instance's memory to its encrypted EBS root volume on stop; on start, applications resume where they were. It must be enabled at launch, and not every instance type supports it; check the current documentation.

## Worked example

A team runs a Java API on `m7i.large` instances but CPU sits at 10%. Testing shows the software runs on Arm, so they move to `m7g.medium`, after checking memory headroom in CloudWatch. They build a golden AMI with EC2 Image Builder, create launch template version 3 with the new AMI, an instance profile, IMDSv2 required and user data that registers the instance with monitoring, and their Auto Scaling group picks up the new version.

## Try it

1. In the EC2 console in `us-east-1`, choose **Launch instance**. Name: `lab-web`; AMI: Amazon Linux 2023; Instance type: a Free Tier eligible type.
2. Under **Advanced details**, set **Metadata version** to **V2 only (token required)**, and paste the three-line nginx script into **User data**.
3. Allow HTTP in the security group, launch, wait a minute and open the instance's public IPv4 address in a browser: you should see the nginx welcome page.
4. Clean up: select the instance and choose **Instance state > Terminate instance**.

## Exam tips

- "Lowest latency between instances" points to a cluster placement group; "critical instances must not share hardware" points to spread.
- Instance store data is lost on stop or terminate; persistent data belongs on EBS.
- Graviton instance types are a common answer for better price-performance.
- Launch templates (not launch configurations) are the current way to define instances for Auto Scaling.

## Key terms

- **Instance family**: a group of instance types optimised for one kind of workload.
- **AMI**: the image an instance boots from.
- **Launch template**: a versioned set of launch parameters.
- **User data**: a script that runs at first boot.
- **IMDSv2**: the token-based version of the instance metadata service.
