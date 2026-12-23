# Choosing a load-balancing and routing service: Load Balancer, Application Gateway, Front Door and Traffic Manager

A company runs three systems. A web shop serves customers in many countries and needs protection from web attacks. A multiplayer game uses UDP servers in one region. An old reporting app speaks a custom TCP protocol and must fail over to a second region if the first one goes down. Azure has four main services that spread and route traffic, and two questions pick the right one for each system.

## The two questions

1. **Global or regional?** Does traffic need to be spread across regions, or across servers in one region?
2. **HTTP(S) or not?** Is it web traffic (layer 7), or any TCP and UDP traffic (layer 4)?

| | HTTP(S) | Any TCP or UDP |
|---|---|---|
| **Global** | Azure Front Door | Azure Traffic Manager (DNS), cross-region Load Balancer |
| **Regional** | Azure Application Gateway | Azure Load Balancer |

## Azure Load Balancer

- **Regional, layer 4:** spreads TCP and UDP flows across VMs or scale sets, with health probes.
- **Standard SKU** only (the Basic SKU retired), zone-redundant, with outbound rules and high availability ports.
- **Public** (internet-facing) or **internal** (private) front ends.
- The **cross-region load balancer** puts a global static anycast IP in front of regional Standard Load Balancers for layer-4 global failover.
- Very fast and protocol-agnostic, but no awareness of URLs, cookies or certificates.

## Azure Application Gateway

- **Regional, layer 7** web traffic load balancer.
- **Path-based** and **host-based** routing (for example `/images` to one pool, `/api` to another), **TLS termination** and end-to-end TLS, cookie-based session affinity, rewrites.
- **Web Application Firewall** built in (WAF v2) and **autoscaling** in the v2 SKU.
- **Application Gateway for Containers** is the newer option for traffic into **Azure Kubernetes Service**, using Kubernetes Gateway API.

## Azure Front Door

- **Global, layer 7:** an **anycast** edge network close to users, with **split TCP**, **caching**, **WAF** and bot protection.
- Routes to the healthiest, fastest origin across regions, and fails over when one goes down.
- **Standard** and **Premium** tiers; Premium adds **Private Link** origins (reach origins without public endpoints) and advanced WAF features.
- **Front Door (classic)** is retiring, so new designs use Standard or Premium.

## Azure Traffic Manager

- **Global, DNS-based:** answers DNS queries with the address of the best endpoint. Traffic then goes straight to that endpoint, not through Traffic Manager.
- Routing methods: **priority** (failover), **weighted**, **performance** (lowest latency), **geographic**, plus multivalue and subnet.
- Works for **any protocol**, because it only steers DNS.
- Failover speed depends on DNS time-to-live and client caching.

## Combining services

- **Front Door in front of regional Application Gateways:** global edge, caching and WAF, then regional path routing inside a VNet.
- **Traffic Manager in front of regional Load Balancers:** global DNS failover for a non-HTTP app.
- **Application Gateway in front of internal Load Balancers** for multi-tier apps.

## Worked example

| System | Global or regional | HTTP or not | Choice |
|---|---|---|---|
| Web shop, many countries, needs WAF and caching | Global | HTTP(S) | **Azure Front Door** (Premium for Private Link origins) |
| Multiplayer game, UDP, one region | Regional | UDP | **Azure Load Balancer** (Standard) |
| Reporting app, custom TCP, fail over between regions | Global | TCP | **Azure Traffic Manager** with priority routing in front of a Load Balancer in each region |

## Try it

1. In Cloud Shell: `az group create -n rg-lb-demo -l <region>`.
2. Create a Traffic Manager profile with priority routing: `az network traffic-manager profile create -g rg-lb-demo -n <unique> --routing-method Priority --unique-dns-name <unique>`.
3. Show it: `az network traffic-manager profile show -g rg-lb-demo -n <unique> -o table`.
4. Clean up: `az group delete -n rg-lb-demo --yes`.

## Tips

- "Global web app with WAF and caching" points to Front Door.
- "UDP or non-HTTP traffic in one region" points to Load Balancer.
- "Failover between regions for a non-HTTP app" points to Traffic Manager (or the cross-region load balancer).
- "Route `/api` and `/images` to different pools in one region" points to Application Gateway.

## Key terms

- **Layer 4:** load balancing by IP address, port and protocol.
- **Layer 7:** load balancing that understands HTTP, such as paths and headers.
- **Health probe:** a check that decides whether a back end receives traffic.
- **Anycast:** one address announced from many locations.
- **DNS-based routing:** steering clients by answering DNS queries.
