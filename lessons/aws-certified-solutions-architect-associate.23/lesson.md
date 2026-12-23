# Hybrid and edge compute: AWS Outposts, Local Zones, Wavelength and ECS Anywhere

Most workloads run happily in an AWS Region. Some can't: the data must stay in the company's own building, users in one city need very low latency, or mobile devices need the shortest possible path. AWS extends its infrastructure to those places, and offers its tools for your own hardware.

## The options at a glance

| Option | Where it runs | Who owns the hardware | Typical reason |
|---|---|---|---|
| **AWS Outposts** | Your data centre or site | AWS (installed and maintained by AWS) | Data residency, local data processing, low latency to on-premises systems |
| **AWS Local Zones** | AWS facilities near large cities | AWS | Single-digit-millisecond latency for users in a metro area |
| **AWS Wavelength Zones** | Inside telecom providers' 5G networks | AWS, in the carrier's facilities | Ultra-low latency for mobile and connected devices |
| **Amazon ECS Anywhere** / **Amazon EKS Anywhere** | Your own servers | You | Consistent container tooling on existing hardware |

Outposts, Local Zones and Wavelength Zones are all **extensions of a parent Region**: you manage them with the same console, APIs and tools, and they appear as places to create subnets in your VPC.

## AWS Outposts

- AWS-designed hardware in your facility: **Outposts racks** (full racks) or **Outposts servers** (smaller units for sites such as branch offices or stores).
- AWS delivers, installs, monitors, patches and replaces the hardware.
- Run services such as Amazon EC2, Amazon EBS, Amazon ECS, Amazon EKS, Amazon RDS and Amazon S3 on Outposts locally (the services available depend on the Outposts form; check the documentation).
- Managed from the parent Region over a **service link**, so it needs reliable connectivity to the Region. It is not designed to run disconnected.
- Priced as a capacity commitment; check the current pricing page.

## AWS Local Zones

- AWS compute, storage, database and other selected services placed close to large population and industry centres.
- **Opt in** to the Local Zone, then create a subnet in it in your VPC; instances in that subnet run in the zone.
- Uses: real-time gaming, media and entertainment content creation, live video, hybrid migrations that need low latency back to an on-premises site.

## AWS Wavelength

- AWS compute and storage inside **telecom 5G networks**. Traffic from mobile devices reaches your application without leaving the carrier network.
- Create a subnet in a Wavelength Zone; a **carrier gateway** connects it to the carrier network.
- Uses: connected vehicles, augmented and virtual reality, live video analysis, smart factories.

## ECS Anywhere and EKS Anywhere

- **Amazon ECS Anywhere**: register your own servers or VMs as external instances in an ECS cluster and run the same task definitions there, managed from the Region.
- **Amazon EKS Anywhere**: create and operate Kubernetes clusters on your own infrastructure (for example VMware vSphere or bare metal) using Amazon EKS Distro.
- Unlike Outposts, you buy and maintain the hardware; you gain consistent tools, not managed hardware.

## Edge processing

Processing data where it is created, then sending only the results (an alert, a summary, a small image), reduces latency and **data transfer cost**. Example: cameras in a factory analysed on an Outposts server; only defect alerts and samples go to the Region.

## Worked example

| Requirement | Choice |
|---|---|
| Hospital records must stay in the hospital's building, team wants RDS and EC2 | AWS Outposts |
| Game servers with single-digit-millisecond latency for players in one city | Local Zone in that city |
| Real-time video analysis from connected cars on 5G | Wavelength Zone |
| Run existing ECS tasks on servers already in a factory | ECS Anywhere |

## Try it

1. In the EC2 console, open **Settings > Zones** (or the Availability Zones section of the EC2 dashboard) and look for Local Zones and Wavelength Zones available to us-east-1. Don't opt in.
2. Open the **AWS Outposts** console and read the ordering overview.
3. Nothing is created, so there is nothing to clean up.

## Exam tips

- Scenario questions about "data residency in our data centre" with AWS services point to Outposts.
- "Single-digit-millisecond latency for users in a specific city" points to Local Zones.
- "Mobile or 5G edge applications" points to Wavelength.
- "Run containers on existing on-premises servers with ECS" points to ECS Anywhere; Outposts is wrong when the company wants to keep its own hardware.
- Edge processing reduces data transfer cost by sending results, not raw data.

## Key terms

- **Parent Region**: the Region that manages an Outpost, Local Zone or Wavelength Zone.
- **Service link**: the connection between an Outpost and its Region.
- **Carrier gateway**: connects a Wavelength subnet to the telecom network.
- **Data residency**: a requirement that data stays in a given place.
- **Edge computing**: processing data near where it is created or used.
