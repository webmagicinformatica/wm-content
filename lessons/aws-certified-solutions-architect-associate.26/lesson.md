# Cost-optimized networking: data transfer, NAT gateways and endpoints

Network cost on AWS depends on the path data takes, and it often surprises teams because it doesn't appear on any instance. A secure design that sends all traffic through a NAT gateway, or a chatty application split across Availability Zones, can cost more than the servers. Knowing which paths are charged lets you design cheaper ones.

## What costs money

| Path | Charged? |
|---|---|
| Data in from the internet | Free |
| Data out to the internet | Charged per GB (tiered) |
| Between AWS Regions | Charged per GB |
| Between AZs in the same Region | Charged per GB, in each direction |
| Within one AZ over private IPs | Generally free |
| Through a NAT gateway | Per hour plus per GB processed, on top of transfer charges |
| Through a Transit Gateway | Per attachment hour plus per GB processed |
| Through interface VPC endpoints | Per endpoint per AZ per hour plus per GB |
| Through gateway VPC endpoints (S3, DynamoDB) | Free |

Check the current pricing page for rates; they vary by Region.

## NAT gateways and endpoints

- A **gateway endpoint** for **Amazon S3** or **Amazon DynamoDB** is free. Add it to the private subnets' route tables, and traffic to those services skips the NAT gateway entirely. This is often the single biggest network saving.
- **Interface endpoints** (AWS PrivateLink) reach other services privately. They have hourly and per-GB charges; compare with NAT gateway processing for your traffic. They also improve security.
- **One NAT gateway per AZ** vs **one shared**:

| | One per AZ | One shared |
|---|---|---|
| Resilience | Survives the loss of an AZ | Single point of failure |
| Cross-AZ charges | None to reach the gateway | Other AZs pay cross-AZ transfer |
| Hourly charges | One per AZ | One |
| Fit | Production | Development, where downtime is acceptable |

A regional NAT gateway (since November 2025) gives per-AZ resilience from one resource; check its pricing.

## Data out to users: CloudFront

- **Amazon CloudFront** caches content at edge locations; the origin serves each object once per cache period rather than once per user.
- Data transfer from AWS origins (S3, ALB, EC2) to CloudFront is not charged, and CloudFront's data-out rates are often lower than serving directly from the origin.
- Caching also reduces origin load, which can allow a smaller origin.

## Hybrid connections

| Option | Cost profile | Fit |
|---|---|---|
| Internet | No setup; standard data-out rates | Small, occasional transfers |
| **Site-to-Site VPN** | Hourly per connection plus data out | Smaller or intermittent hybrid traffic; quick to set up |
| **AWS Direct Connect** | Port hours plus a lower data-out rate | Steady, large transfers; choose a bandwidth (port speed or hosted connection) that matches the traffic |

## Connecting VPCs

- **VPC peering**: no hourly charge; you pay data transfer (free within the same AZ, cross-AZ and cross-Region rates otherwise). Best for a few VPCs or a pair that exchanges a lot of data.
- **AWS Transit Gateway**: a per-attachment hourly charge plus per-GB processing. Worth it for many VPCs and central routing; for two heavy-traffic VPCs, peering is cheaper.

## Placement

- Keep **chatty components** (for example a batch job and its cache, or an analytics cluster) in the same AZ where availability allows.
- Keep production tiers spread across AZs for availability; accept the cross-AZ cost there.
- Process and compress data close to where it is stored before moving it.

## Worked example

Before: private analytics instances read 50 TB a month from S3 through one shared NAT gateway in AZ A; instances in AZ B cross AZs to reach it; images are served directly from an ALB.

After:

1. S3 gateway endpoint: the S3 traffic no longer touches the NAT gateway.
2. NAT gateway per AZ for the remaining internet traffic: no cross-AZ hops, and no single point of failure.
3. CloudFront in front of the ALB for images.
4. The nightly Spark job and its cache run in one AZ.

## Try it

1. In the VPC console, open **Endpoints > Create endpoint**, search for `s3`, and note the **Gateway** type and the route table selection. Cancel (or create it in a test VPC and delete it afterwards; gateway endpoints are free).
2. In **Cost Explorer**, filter **Usage type group** for data transfer and NAT gateway usage to see what your account pays.
3. Nothing needs to remain, so there is nothing to clean up.

## Exam tips

- Scenario questions about "reduce NAT gateway cost for S3 or DynamoDB traffic" point to gateway endpoints.
- "Reduce data transfer out cost for global users" points to CloudFront.
- "Steady, large transfers from on premises with consistent performance" points to Direct Connect.
- "Two VPCs exchanging a lot of data" points to peering; "many VPCs" points to Transit Gateway.
- Data in is free; data out, cross-Region and cross-AZ traffic are charged.

## Key terms

- **Data transfer out (DTO)**: data leaving AWS to the internet.
- **Gateway endpoint**: a free route-table target for S3 or DynamoDB.
- **Interface endpoint**: a PrivateLink network interface for an AWS or partner service.
- **NAT processing charge**: the per-GB fee for traffic through a NAT gateway.
- **Attachment**: a VPC, VPN or Direct Connect link connected to a Transit Gateway.
