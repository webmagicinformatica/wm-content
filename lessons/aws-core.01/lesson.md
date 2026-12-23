# AWS global infrastructure: Regions, Availability Zones and edge locations

A shop in Mumbai wants its website to be fast for local customers, its customer data kept in India, and the site still running if a data centre loses power. Each of those needs maps to a different part of the AWS global infrastructure. A simple picture helps: a **Region** is a city, **Availability Zones** are separate neighbourhoods with their own power stations, and **edge locations** are corner shops near every customer.

## Regions

A Region is a separate geographic area, such as Asia Pacific (Mumbai) or Europe (Frankfurt). Regions are isolated from each other, and each has its own code, for example `ap-south-1` or `us-east-1`. Each Region contains several Availability Zones; Regions today have at least three.

Choose a Region by four factors:

| Factor | Question to ask |
|---|---|
| Latency | Where are most of my users? |
| Compliance | Do laws or contracts require data to stay in a country (data residency)? |
| Service availability | Does this Region offer every service and feature I need? New features do not reach every Region at once. |
| Price | What does the same resource cost here? Prices differ between Regions. |

Data does not leave a Region unless you, or a service you configure, copy it out.

## Availability Zones

An Availability Zone (AZ) is one or more data centres with independent power, cooling and networking. The AZs in a Region are physically separated so that a fire, flood or power failure in one should not affect the others. They are connected by fast, low-latency private links, close enough for **synchronous replication**, for example between a database and its standby.

**AZ names and AZ IDs.** The name `us-east-1a` is mapped to a physical zone separately for each account, so `us-east-1a` in your account may be a different zone from `us-east-1a` in another account. The **AZ ID** (for example `use1-az1`) is the same in every account. Use AZ IDs when you coordinate resources between accounts, such as shared subnets.

## Designing across AZs and Regions

- **High availability**: run copies of the application in two or more AZs behind a load balancer, and use services that replicate across AZs (for example a Multi-AZ database). If one AZ fails, the others keep serving, so keep enough spare capacity in the remaining AZs to carry the load.
- **Disaster recovery**: copy data and, where needed, infrastructure to a second Region, so that you can recover from a problem that affects a whole Region.

Multi-AZ is the normal starting point for production. Multi-Region adds cost and complexity, so use it when the recovery objectives or the users' locations require it.

## Closer to users: Local Zones, Wavelength Zones and Outposts

- **Local Zones** extend a Region into a large metropolitan area, for single-digit-millisecond latency to users there (media rendering, real-time gaming, some hybrid migrations).
- **Wavelength Zones** place AWS compute and storage inside telecom providers' 5G networks, for mobile and connected-device apps that need very low latency.
- **AWS Outposts** brings AWS-managed racks and servers into your own data centre, for workloads that must stay on premises because of latency to local systems or data residency.

## Edge locations

Edge locations are sites in many cities worldwide, far more numerous than Regions.

- **Amazon CloudFront** caches content at edge locations, with larger **regional edge caches** between the edge and your origin.
- **Amazon Route 53** answers DNS queries from edge locations.
- **AWS Global Accelerator** brings user traffic onto the AWS global network at the nearest edge location.

## Global and regional services

Most services are **regional**: an EC2 instance, an RDS database or a VPC lives in one Region, and the console shows resources only for the Region you have selected. A few services are **global**: IAM, Route 53 and CloudFront. An IAM role or a Route 53 hosted zone works in every Region.

**Shared responsibility in one line**: AWS is responsible for the security *of* the cloud (Regions, AZs, data centres, hardware), and you are responsible for security *in* the cloud (your data, identities and configuration).

## Worked example

The Mumbai shop picks **Asia Pacific (Mumbai)** for latency and data residency, and checks that the Region offers every service it needs. It runs web servers in three AZs behind a load balancer, with a Multi-AZ database. It serves images and scripts through CloudFront, so customers in other cities load them from a nearby edge location. Backups are copied to a second Region in India for disaster recovery.

## Try it

Run these in AWS CloudShell. They only read information and cost nothing.

1. List the Regions enabled for your account:
   ```bash
   aws ec2 describe-regions --query 'Regions[].RegionName' --output text
   ```
2. List the AZ names and AZ IDs in your current Region:
   ```bash
   aws ec2 describe-availability-zones --query 'AvailabilityZones[].[ZoneName,ZoneId,ZoneType]' --output table
   ```
3. Compare the names with the IDs. If you have a second account, run the same command there and compare.
4. In the console, open the Region picker in the top bar and notice that IAM and CloudFront show "Global".

## Exam tips

- "Survive the failure of a data centre" points to Multi-AZ. "Survive the failure of a Region" points to a second Region.
- Data residency requirements are met by choosing the Region; data stays there unless you copy it out.
- Use AZ IDs, not AZ names, when coordinating subnets or capacity across accounts.
- Single-digit-millisecond latency to a city points to Local Zones; to 5G mobile devices, Wavelength Zones; on premises, AWS Outposts.
- IAM, Route 53 and CloudFront are global; most other services are regional.

## Key terms

- **Region**: an isolated geographic area containing several Availability Zones.
- **Availability Zone (AZ)**: one or more data centres with independent power and networking.
- **AZ ID**: a zone identifier that is the same in every account.
- **Edge location**: a site used by CloudFront, Route 53 and Global Accelerator to serve users nearby.
- **Data residency**: a requirement that data is stored in a particular country or area.
