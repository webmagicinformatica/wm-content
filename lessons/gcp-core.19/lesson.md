# Cloud Load Balancing: choosing a load balancer, and Network Service Tiers

A shop serves customers in the US, Europe and India from one region. Pages are slow far away, and when that region has trouble the whole shop is down. A global load balancer with backends in three regions fixes both, with one IP address. Picking the right load balancer comes down to three questions.

## Three questions

1. **What traffic?** HTTP and HTTPS (layer 7), or plain TCP and UDP (layer 4)?
2. **Who are the clients?** The internet (**external**) or systems inside your VPC (**internal**)?
3. **Where are the backends?** In one region (**regional**) or several (**global**)?

## The main load balancers

**Application Load Balancers** (layer 7, HTTP and HTTPS):

- **Global external Application Load Balancer**: one **anycast** IP, served from Google's edge worldwide, sending each user to the nearest healthy backend in any region. Supports URL maps (route `/api` to one service and `/` to another), managed SSL certificates, **Cloud CDN** and **Google Cloud Armor** (web application firewall and DDoS protection).
- **Regional external Application Load Balancer**: the same features in one region, for when data or traffic must stay in that region.
- **Internal Application Load Balancer**: layer 7 load balancing for clients inside your VPC, regional or cross-region.

**Network Load Balancers** (layer 4, TCP and UDP):

- **Proxy Network Load Balancers**: TCP with optional SSL offload, terminated at Google's proxies; external (global or regional) and internal.
- **Passthrough Network Load Balancers**: regional; packets pass straight to backends, which see the client's own IP address. External passthrough suits UDP, games and protocols that aren't HTTP; **internal passthrough** is also a next hop for routes, for example to firewall appliances.

## Backends and health checks

- A load balancer sends traffic to a **backend service**, which points to **backends**: **managed instance groups**, **network endpoint groups (NEGs)** for GKE Pods, Cloud Run services (serverless NEGs) or endpoints outside Google Cloud, and Cloud Storage buckets through **backend buckets**.
- **Health checks** probe backends; unhealthy ones get no traffic. Health check probes come from known Google ranges (`35.191.0.0/16` and `130.211.0.0/22`), so firewall rules must allow them.
- Managed instance groups with **autoscaling** add and remove VMs as load changes.

## Network Service Tiers

**Network Service Tiers** decide how traffic travels between users and Google Cloud.

- **Premium Tier** (the default): traffic enters and leaves Google's network at the point closest to the user and travels on Google's private backbone. Lower latency and higher reliability; needed for global load balancers and global anycast IPs.
- **Standard Tier**: traffic travels over the public internet and enters Google's network in the region of your resources. Cheaper, regional only, and it suits cost-sensitive workloads whose users are near the region.

## Worked example: one global front end

```bash
gcloud compute health-checks create http web-hc --port=80 --request-path=/healthz

gcloud compute backend-services create web-bes --global \
  --protocol=HTTP --health-checks=web-hc --load-balancing-scheme=EXTERNAL_MANAGED

gcloud compute backend-services add-backend web-bes --global \
  --instance-group=web-us --instance-group-region=us-central1

gcloud compute url-maps create web-map --default-service=web-bes
```

You'd then add backends in Europe and Asia, a target HTTPS proxy with a Google-managed certificate, and a global forwarding rule on a reserved global static IP.

## Try it

1. Behind a test managed instance group, create a health check and a global backend service.
2. Add a URL map, target HTTP proxy and forwarding rule, then open the IP in a browser.
3. Clean up: delete the forwarding rule, proxy, URL map, backend service and health check, in that order.

## Exam tips

- HTTP(S), worldwide users, one IP: global external Application Load Balancer.
- Non-HTTP TCP or UDP, keep the client IP: passthrough Network Load Balancer.
- Private traffic inside the VPC: internal Application or internal passthrough Network Load Balancer.
- Cloud Armor and Cloud CDN attach to Application Load Balancers; global load balancing needs Premium Tier.
- Allow the health check ranges in firewall rules.

## Key terms

- **Application Load Balancer**: layer 7 HTTP and HTTPS load balancer.
- **Network Load Balancer**: layer 4 TCP and UDP load balancer, proxy or passthrough.
- **Backend service**: the configuration that lists backends and their health check.
- **Network endpoint group (NEG)**: a set of endpoints, such as Pods or a Cloud Run service.
- **Premium / Standard Tier**: Google's backbone or the public internet.
