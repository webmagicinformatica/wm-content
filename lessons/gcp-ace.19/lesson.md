# Network operations: expanding subnets, reserving IP addresses and adding custom routes

On a Monday morning, three tickets arrive. The web subnet has run out of addresses for new VMs. A partner wants to allowlist a fixed IP address for your API. And traffic to an on-premises range must pass through a firewall appliance VM. All three are everyday VPC changes, and each is one or two commands.

## Expanding a subnet's primary range

A subnet's primary IPv4 range can grow in place, without downtime for the VMs already in it:

```bash
gcloud compute networks subnets expand-ip-range web-subnet \
  --region=us-central1 --prefix-length=22
```

A smaller prefix length means a bigger range: going from `/24` to `/22` takes the subnet from 256 to 1,024 addresses. The rules:

- Ranges can only **grow**. You can't shrink a subnet, so expand in sensible steps.
- The new range must not **overlap** another subnet, a peered network or a route you rely on, so leave room when you plan.
- The expansion can't be undone.
- **Secondary ranges**, such as the Pod and Service ranges GKE uses, aren't expanded this way. Plan them generously up front; for GKE Pods you can add further Pod ranges later.

## Reserving IP addresses

By default a VM gets an **ephemeral** external address that can change when it stops. Reserve a **static** address when something outside must rely on it.

```bash
# Regional static external address (global: --global, for global load balancers)
gcloud compute addresses create web-ip --region=us-central1

# Promote the ephemeral address a VM already has
gcloud compute addresses create web-ip --region=us-central1 \
  --addresses=203.0.113.10

# Static internal address in a subnet
gcloud compute addresses create db-ip --region=us-central1 \
  --subnet=web-subnet --addresses=10.0.1.50
```

- **Regional** external addresses attach to VMs and regional load balancers; **global** ones attach to global external load balancers.
- Internal static addresses keep a VM or internal load balancer at a known private address.
- **Static and in-use external IPv4 addresses are charged; check the current pricing page.** Reserved addresses that nothing uses still cost money, so list them and release the ones you don't need:

```bash
gcloud compute addresses list --filter="status=RESERVED"
gcloud compute addresses delete old-ip --region=us-central1
```

## Routes

Every VPC has **system-generated routes**: one per subnet range, so subnets can reach each other, and a **default route** to the internet gateway. You add **custom static routes** to send traffic for a range somewhere else.

```bash
gcloud compute routes create to-onprem-via-fw \
  --network=prod-vpc --destination-range=10.50.0.0/16 \
  --next-hop-instance=fw-1 --next-hop-instance-zone=us-central1-a \
  --priority=800 --tags=app
```

- The next hop can be an instance (`--next-hop-instance`), an internal passthrough Network Load Balancer (`--next-hop-ilb`), a Classic VPN tunnel (`--next-hop-vpn-tunnel`) or the internet gateway (`--next-hop-gateway=default-internet-gateway`).
- An appliance VM used as a next hop must be created with **IP forwarding** turned on.
- The most specific destination wins; among equal ranges, the lowest **priority** number wins.
- `--tags` limits the route to VMs with those network tags.

## Dynamic routes

**Cloud Router** learns routes over **BGP** from Cloud VPN (HA VPN) or Cloud Interconnect and adds them as dynamic routes. The VPC's **dynamic routing mode** decides their reach: **regional** applies them only in the Cloud Router's region, **global** applies them in every region.

```bash
gcloud compute networks update prod-vpc --bgp-routing-mode=global
```

## Checking reachability

**Connectivity Tests** in Network Intelligence Center simulate a packet from a source to a destination and reports each hop, the firewall rules and routes it matched, and where it would be dropped. Run one before and after a change.

## Worked example

You expand `web-subnet` from `/24` to `/22`, reserve `web-ip` for the partner allowlist and assign it to the web VM, then create a custom route sending `10.50.0.0/16` to the appliance VM `fw-1` for VMs tagged `app`. A Connectivity Test from a web VM to `10.50.1.10` confirms the route.

## Try it

1. Create a custom-mode VPC with one subnet of `10.10.0.0/24`.
2. Expand it with `expand-ip-range --prefix-length=23` and check with `gcloud compute networks subnets describe`.
3. Reserve a regional static external address, then list addresses.
4. Create a custom route to `192.168.50.0/24` with `--next-hop-gateway=default-internet-gateway` and view it in **VPC network > Routes**.
5. Clean up: delete the route, release the address, then delete the subnet and the VPC.

## Exam tips

- "Subnet is out of addresses" points to `gcloud compute networks subnets expand-ip-range`, not recreating the subnet.
- Ranges grow but never shrink, and must not overlap.
- A fixed public address for allowlisting is a reserved static external address; unused ones cost money.
- Sending a range through an appliance VM needs a custom static route with `--next-hop-instance` and IP forwarding on the VM.
- Global dynamic routing mode makes routes learned by one Cloud Router usable in all regions.

## Key terms

- **Prefix length**: the `/n` in a range; smaller means more addresses.
- **Ephemeral address**: an external IP that can change when a VM stops.
- **Static address**: a reserved IP that stays until you release it.
- **Next hop**: where a route sends matching traffic.
- **Dynamic routing mode**: whether learned routes apply in one region or all.
