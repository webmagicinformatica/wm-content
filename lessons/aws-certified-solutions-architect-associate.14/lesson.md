# CloudFront vs Global Accelerator, and designing global applications

Both **Amazon CloudFront** and **AWS Global Accelerator** bring users onto the AWS global network at an edge location near them. They solve different problems, and Scenario questions often ask you to choose between them. The short version: CloudFront is about **caching HTTP content**; Global Accelerator is about **getting any TCP or UDP traffic to the right Region quickly, through fixed IP addresses**.

## Amazon CloudFront

- A content delivery network of edge locations and regional edge caches.
- Works with **HTTP and HTTPS** requests.
- **Caches** content: hits are answered at the edge, misses go to the origin (S3, a load balancer, EC2 or any HTTP server).
- Also speeds up dynamic, uncached requests by carrying them over the AWS network with reused connections.
- Users reach it through DNS names; its edge IP addresses change by default (static anycast IP lists exist for special cases).

## AWS Global Accelerator

- Gives you **two static anycast IPv4 addresses** (dual-stack accelerators add IPv6). Anycast means the same addresses are announced from many edge locations, and each user reaches the nearest.
- Traffic enters AWS at that edge and travels the **AWS global network** to **endpoint groups** in one or more Regions. Endpoints can be Application Load Balancers, Network Load Balancers, EC2 instances and Elastic IP addresses.
- Works at the network layer: **TCP and UDP**, any protocol on top.
- **No caching**: every packet goes to your application.
- **Health checks** move traffic away from an unhealthy endpoint or Region quickly. Because the IP addresses never change, there is no DNS caching delay for clients.
- **Traffic dials** set what share of traffic each Region's endpoint group receives, and **endpoint weights** split traffic inside a group, useful for blue/green and Regional migrations.
- Good for **gaming**, **voice over IP (VoIP)**, **IoT**, other non-HTTP protocols, and clients that need **fixed IP addresses** in firewall allow lists.

## Side by side

| | Amazon CloudFront | AWS Global Accelerator |
|---|---|---|
| Main job | Cache and deliver web content | Route traffic to the best Region |
| Protocols | HTTP, HTTPS (and WebSocket) | TCP, UDP |
| Caching | Yes | No |
| IP addresses | Changing by default (static anycast IP lists exist for special cases); use DNS names | Two static anycast IPs |
| Failover | Origin groups (per request) | Endpoint health checks across Regions, no DNS change |
| Typical use | Websites, APIs, video, downloads | Gaming, VoIP, IoT, static IP needs, fast Regional failover |

Both use the AWS edge network and both include AWS Shield Standard. Global Accelerator and Route 53 can both steer users to Regions; Global Accelerator avoids DNS caching and gives fixed IPs, while Route 53 is DNS-based and cheaper for simple cases.

## Designing a global application

A common pattern combines several services:

1. **Route 53** answers DNS. **Latency-based routing** with health checks sends each user to the closest healthy Region.
2. **CloudFront** serves static content (and can front the API too), caching from an S3 origin protected by origin access control.
3. The application runs in **two or more Regions**, each behind a load balancer.
4. Data is replicated across Regions: **DynamoDB global tables** (every Region writes) or **Aurora Global Database** (one writer Region, fast cross-Region reads and promotion).

If the protocol isn't HTTP, or clients need fixed IPs, put **Global Accelerator** in front of the Regional load balancers instead of (or alongside) Route 53 latency routing.

## Data transfer cost

- Every cache hit is a request the origin doesn't serve and data it doesn't send.
- Data transfer from AWS origins (such as S3 and Elastic Load Balancing) to CloudFront isn't charged, so serving through CloudFront often costs less than serving directly from the Region.
- **Price classes** can leave out more expensive edge Regions.
- Global Accelerator has its own hourly and data transfer charges. Check the current pricing pages before comparing.

## Edge processing for latency-sensitive work

- **CloudFront Functions**: lightweight JavaScript for header changes, redirects, URL rewrites and simple token checks on every request.
- **Lambda@Edge**: Node.js or Python on viewer and origin events, with network access.
- **AWS Local Zones**: AWS compute and storage placed in a metro area near users, for applications that need very low latency to that area (also see AWS Wavelength for mobile 5G networks).

## Worked example

A game studio has players worldwide:

- The website and patch downloads go through **CloudFront**, cached at the edge from S3.
- The game servers use **UDP**, so a **Global Accelerator** with two static IPs fronts Network Load Balancers in three Regions. Players' traffic reaches the nearest Region over the AWS network.
- When one Region fails its health checks, Global Accelerator sends players to the next nearest healthy Region, with no DNS change.
- Player profiles live in **DynamoDB global tables**, so every Region can read and write locally.

## Try it

1. In the Global Accelerator console (it's managed from us-west-2), choose **Create accelerator** and look at the listener options: ports and **TCP** or **UDP**. Cancel before creating, because an accelerator is charged by the hour.
2. In the CloudFront console, open **Create distribution** and compare: origins, cache behaviours and viewer protocols. Cancel.
3. Nothing is created, so there is nothing to clean up.

## Exam tips

- In scenario questions: "UDP", "non-HTTP", "gaming", "VoIP" or "IoT" with global users points to **Global Accelerator**.
- "Static IP addresses that customers can allow-list" for a global application points to **Global Accelerator**.
- "Cache static content close to users" or "reduce load on the origin" points to **CloudFront**.
- "Fast Regional failover without depending on DNS TTLs" points to **Global Accelerator**.
- "Lowest cost for global static content" usually points to **CloudFront** in front of S3.

## Key terms

- **Anycast IP**: one address announced from many locations; users reach the nearest.
- **Endpoint group**: the endpoints for one Region in an accelerator.
- **Traffic dial**: the share of traffic an endpoint group receives.
- **Edge location**: an AWS site near users where traffic enters the AWS network.
