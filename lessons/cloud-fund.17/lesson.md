# Load balancers, DNS and content delivery networks on three clouds

You type a shop's web address on your phone and the page appears in a moment. Behind that moment are several cloud services working in a row: DNS finds the address, a content delivery network serves what it can from nearby, a load balancer picks a healthy server, and the server talks to a database. Each cloud has its own names for these pieces, but the path is the same.

## DNS: from a name to an address

The **Domain Name System (DNS)** turns a name such as `shop.example.com` into the address of a server or service. Each cloud has a managed DNS service:

- **Amazon Route 53**
- **Azure DNS**
- **Cloud DNS** on Google Cloud

Beyond simple lookups, cloud DNS can make routing decisions. **Latency-based routing** sends users to the region that answers them fastest. **Failover routing** sends users to a backup site when health checks show the main one is down. Route 53 offers these routing policies directly; on Azure, Azure Traffic Manager and Azure Front Door provide similar routing; on Google Cloud, Cloud DNS routing policies and global load balancing do.

## Load balancers

A **load balancer** receives requests and spreads them across several servers. It runs **health checks**, regular test requests to each server, and stops sending traffic to any server that fails them. When the server recovers, it is added back.

Think of the queue manager at a bank who sends each customer to the next free counter, and skips the one that is closed.

Load balancers work at different layers:

- **Layer 7 (application)**: understands HTTP. It can route by path (`/images` to one group, `/api` to another) or by host name, and can handle HTTPS.
- **Layer 4 (network)**: works with TCP and UDP connections without reading their content. It is very fast and suits non-web traffic.

| | AWS | Microsoft Azure | Google Cloud |
|---|---|---|---|
| Family | Elastic Load Balancing | Several services | Cloud Load Balancing |
| Layer 7 | Application Load Balancer | Azure Application Gateway (regional), Azure Front Door (global) | Application load balancers (global or regional) |
| Layer 4 | Network Load Balancer | Azure Load Balancer | Network load balancers |

## Content delivery networks

A **content delivery network (CDN)** caches copies of content, such as images, scripts, videos and even whole pages, at **edge locations** close to users. A user in Pune gets a picture from a nearby edge instead of a server on another continent. Pages load faster, and your servers handle fewer requests. The first user in an area may wait while content is fetched from your servers; after that, nearby users get the cached copy.

- **Amazon CloudFront**
- **Azure Front Door**, which combines a CDN with global load balancing
- **Cloud CDN**, used with Google Cloud's external application load balancer

## TLS certificates made easy

HTTPS needs a **TLS certificate** to prove a site's identity and encrypt traffic. Managing certificates by hand, and remembering to renew them, used to be a common cause of outages. All three clouds can issue and renew certificates for you:

- **AWS Certificate Manager**, for load balancers and CloudFront
- **Managed certificates** in Azure App Service and Azure Front Door
- **Google-managed certificates** for Google Cloud load balancers

## The full path of one request

1. The browser asks DNS for `shop.example.com` and gets the address of the CDN or load balancer.
2. The request reaches a **CDN edge** near the user. If the content is cached, it is returned at once.
3. If not, the edge forwards the request to the **load balancer**, which ends HTTPS using its managed certificate.
4. The load balancer picks a **healthy server** and skips any that failed health checks.
5. The server reads from the **database** and returns the page, which the edge may cache for the next user.

## A worked example

A shop runs three web servers in two zones. One server crashes during a sale. Its health checks start failing, so the load balancer stops sending it traffic within moments, and customers keep using the other two. Meanwhile, product images come from CDN edges, so the remaining servers only handle orders and searches. When the crashed server is replaced, it passes its health checks and rejoins.

## Try it

1. Open a terminal and run `nslookup example.com`, or use an online DNS lookup tool.
2. Note the address returned. That is DNS doing its job.
3. Open the load balancing page of a cloud console and read the list of load balancer types offered.
4. Nothing was created, so there is nothing to clean up.

## Common mistakes

- Running one server with no load balancer, so one crash means an outage.
- Health checks that test a page which always works, even when the app is broken.
- Caching personal or changing pages on a CDN.
- Managing certificates by hand and letting them expire.

## Key terms

- **DNS**: the system that turns names into addresses.
- **Load balancer**: a service that spreads requests across healthy servers.
- **Health check**: a regular test request that decides whether a server gets traffic.
- **Layer 7 and layer 4**: load balancing by HTTP content, or by network connection.
- **CDN**: a network of edge locations that caches content near users.
- **TLS certificate**: proof of a site's identity, used for HTTPS.
