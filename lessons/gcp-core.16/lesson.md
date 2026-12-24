# VPC networks: global networks, regional subnets, IP ranges and routes

A team builds its first app in the `default` network. A year later they need to connect it to the office network, and discover that the default network's address ranges overlap the office's. Renumbering is painful. A few decisions made at the start, about mode, ranges and routes, avoid it.

## A VPC network is global

A **Virtual Private Cloud (VPC) network** is your private network in Google Cloud. Unlike in some other clouds, a VPC network is **global**: one network can have subnets in many regions, and VMs in any of those regions talk to each other over **internal IP addresses** on Google's private network, without VPNs or gateways between regions.

- The **network** is global.
- **Subnets** are **regional**: each has one IP range and lives in one region, across all its zones.
- Resources such as VMs get their internal address from a subnet in their region.

## Auto mode and custom mode

- **Auto mode** networks get one subnet in every region automatically, from the range `10.128.0.0/9`, and new subnets as Google adds regions. The `default` network that new projects often have is an auto mode network with permissive firewall rules.
- **Custom mode** networks start empty: you choose which regions get subnets and which ranges they use.

Use **custom mode** for anything real. You control the ranges, so you can plan them to avoid overlaps with on-premises networks, other clouds and other VPCs you might connect later. An auto mode network can be converted to custom mode, but not back.

## Subnet IP ranges

- Each subnet has a **primary range**, such as `10.10.1.0/24`. VMs get their internal IPs from it. Four addresses in every primary range are reserved by Google Cloud.
- A subnet can also have **secondary ranges**, used mainly for GKE Pod and Service IPs (alias IP ranges).
- You can **expand** a subnet's primary range (for example from `/24` to `/23`) without downtime, as long as the larger range doesn't overlap another subnet. You can't shrink it.
- Subnets can be **dual-stack**, with IPv6 ranges as well as IPv4.
- Turn on **VPC Flow Logs** per subnet to record samples of network flows for troubleshooting and security analysis.

## Internal and external IPs, and internal DNS

A VM gets an **internal IP** from its subnet and, optionally, an **external IP** for internet access. Either can be **ephemeral** (changes when the VM is recreated) or **static** (reserved and kept). Inside the network, VMs can reach each other by internal DNS names such as `web-1.us-central1-a.c.my-project.internal`, which Google Cloud creates automatically.

## Routes

**Routes** tell traffic where to go. Every network has:

- **Subnet routes**, created automatically, so every subnet can reach every other subnet in the network;
- a **default route** (`0.0.0.0/0`) to the **default internet gateway**, used by VMs with external IPs (and by Cloud NAT);
- **custom static routes** that you add, with a next hop such as a VM (for example a firewall appliance), an internal passthrough load balancer, a VPN tunnel or the internet gateway;
- **dynamic routes** learned through **Cloud Router** using BGP, from VPN tunnels and Interconnect links. The network's **dynamic routing mode** decides whether a Cloud Router shares learned routes only in its own region (regional) or with every region (global).

The most specific matching route wins; when several match equally, priority decides.

## Worked example: a planned custom network

```bash
gcloud compute networks create shop-vpc --subnet-mode=custom --bgp-routing-mode=global

gcloud compute networks subnets create web-us --network=shop-vpc \
  --region=us-central1 --range=10.10.1.0/24 --enable-flow-logs

gcloud compute networks subnets create app-eu --network=shop-vpc \
  --region=europe-west1 --range=10.20.1.0/24

# Later, more addresses are needed in the US subnet
gcloud compute networks subnets expand-ip-range web-us \
  --region=us-central1 --prefix-length=23
```

The plan keeps all ranges inside `10.0.0.0/12` and away from the office's `192.168.0.0/16`, leaving room for future regions. A VM in `web-us` can reach a VM in `app-eu` by its internal IP straight away, once firewall rules allow it.

## Try it

1. Create a custom-mode network `practice-vpc` with one subnet `10.50.0.0/24` in your region.
2. List its routes: `gcloud compute routes list --filter="network:practice-vpc"` and find the default route and the subnet route.
3. Expand the subnet to `/23` and describe it.
4. Clean up: delete the subnet, then the network.

## Exam tips

- VPC networks are global; subnets are regional. VMs in different regions of one VPC talk over internal IPs with no extra set-up beyond firewall rules.
- Use custom mode for production to control ranges and avoid overlaps; auto mode to custom is one-way.
- You can expand a subnet's primary range but never shrink it.
- GKE Pod and Service ranges use subnet secondary ranges; routes learned over BGP come through Cloud Router.

## Key terms

- **VPC network**: a global private network in Google Cloud.
- **Subnet**: a regional IP range within a VPC network.
- **Auto mode / custom mode**: subnets created for you in every region, or only the ones you create.
- **Secondary range**: an extra subnet range, used for alias IPs such as GKE Pods.
- **Route**: a rule that sends traffic for a destination range to a next hop.
- **Cloud Router**: the managed BGP router that exchanges dynamic routes.
