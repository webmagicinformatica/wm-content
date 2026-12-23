# AWS Global Accelerator vs CloudFront: choosing global distribution

A gaming company has players on every continent. Its game servers speak UDP, partners must allow-list fixed IP addresses in their firewalls, and when a Region fails, players should move to another in seconds. Its website, meanwhile, serves the same images and pages to millions of people. Both needs involve global users and the AWS edge network, but they call for different services: AWS Global Accelerator and Amazon CloudFront.

## AWS Global Accelerator

**AWS Global Accelerator** gives your application **two static anycast IP addresses**. Anycast means the same addresses are announced from many AWS edge locations, so each user connects to the nearest one. From there, traffic travels over the **AWS global network** instead of the public internet to your endpoints in one or more Regions.

- **Endpoints**: Application Load Balancers, Network Load Balancers, EC2 instances and Elastic IP addresses.
- **Protocols**: **TCP and UDP**, so it suits gaming, voice, IoT and any non-HTTP application, as well as HTTP.
- **Static IP addresses** that never change, even when you add or replace Regions and load balancers. Partners can allow-list them, and you never depend on DNS changes.
- **Fast failover**: Global Accelerator health-checks endpoints and moves traffic to healthy ones within seconds, without waiting for DNS caches to expire.
- **No caching**: every request reaches your endpoint. It speeds up the path, not the content.

### Endpoint groups, traffic dials and weights

- A **listener** accepts traffic on chosen ports and protocols.
- An **endpoint group** holds the endpoints in one Region. Its **traffic dial** (0 to 100 percent) sets how much of that Region's share of traffic it accepts. Turn a Region's dial down to 0 to drain it for maintenance, or up gradually for a new Region.
- **Endpoint weights** split traffic between endpoints within a group, for example 90 to the blue load balancer and 10 to the green one in a blue/green deployment.
- **Client affinity** can keep a user on the same endpoint when the application needs it.

Health checks for load balancer endpoints use the load balancer's own target health; for EC2 and Elastic IP endpoints, Global Accelerator runs its own checks on the listener's port.

## Amazon CloudFront

**Amazon CloudFront** is a content delivery network for **HTTP and HTTPS**.

- It **caches** content at edge locations, so repeated requests are served without reaching your origin. This cuts latency, origin load and internet egress cost.
- It also accelerates **dynamic** content that cannot be cached, by reusing connections to the origin over the AWS network.
- It works at layer 7: path-based behaviors, cache policies, AWS WAF, CloudFront Functions and Lambda@Edge.
- Users reach it through a **DNS name**, and its edge IP addresses change; there are no fixed addresses to allow-list.

## Choosing between them

| Requirement in the question | Choose |
|---|---|
| Static IP addresses, or partners must allow-list IPs | Global Accelerator |
| UDP, or a non-HTTP TCP protocol | Global Accelerator |
| Failover between Regions in seconds, independent of DNS TTLs | Global Accelerator |
| Caching static content such as images, video, downloads | CloudFront |
| Lower origin load and internet egress cost | CloudFront |
| HTTP features: path routing, WAF at the edge, edge functions | CloudFront |

They can be combined: CloudFront for the website, Global Accelerator in front of the game servers' Network Load Balancers.

## Costs at a glance

- **Global Accelerator**: a fixed hourly fee for each accelerator, plus a data transfer premium per gigabyte that depends on where traffic comes from and goes to.
- **CloudFront**: charges per request and per gigabyte delivered to viewers, varying by geography; data transfer from AWS origins to CloudFront has no charge.

Prices change; check the current pricing pages. Both include AWS Shield Standard protection at the edge.

## Worked example

The gaming company creates an accelerator with a UDP listener on port 7777. It adds endpoint groups in two Regions, each with a Network Load Balancer, and sets both traffic dials to 100. Partners allow-list the two static IP addresses. For maintenance in one Region, the team sets its traffic dial to 0, and players move to the other Region without any DNS change. The website stays on CloudFront with an S3 origin.

```bash
aws globalaccelerator list-accelerators --region us-west-2
aws globalaccelerator update-endpoint-group \
  --endpoint-group-arn <endpoint-group-arn> \
  --traffic-dial-percentage 0 --region us-west-2
```

The Global Accelerator API is served from US West (Oregon), so CLI calls use `--region us-west-2` whatever Regions your endpoints are in.

## Try it

1. Open **AWS Global Accelerator** in the console and choose **Create accelerator** to read the listener and endpoint group steps. Cancel before creating it: accelerators bill by the hour.
2. Open **CloudFront > Distributions** and compare the settings: origins and behaviors instead of listeners and endpoint groups.
3. Nothing to clean up if you only looked.

## Exam tips

- Static IPs, UDP or non-HTTP traffic: Global Accelerator.
- Caching and HTTP features: CloudFront.
- Global Accelerator fails over in seconds without depending on DNS TTLs.
- Traffic dials shift traffic between Regions; endpoint weights shift it within a Region.
- Global Accelerator does not cache; CloudFront does.

## Key terms

- **Anycast**: one IP address announced from many locations, so users reach the nearest.
- **Endpoint group**: the endpoints for one Region in an accelerator.
- **Traffic dial**: the percentage of traffic an endpoint group accepts.
- **Endpoint weight**: the share of a group's traffic an endpoint receives.
- **Edge location**: an AWS site close to users where traffic enters the AWS network.
