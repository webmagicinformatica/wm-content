# Planning address space for cloud networks: no overlaps, reserved addresses and room to grow

Two teams built their cloud networks a year apart. Both picked `10.0.0.0/16`, because it was the default in a tutorial. Now the company wants the two networks connected, and they can't be: a router can't tell which `10.0.1.5` you mean. Fixing it means rebuilding one of the networks. Ten minutes of planning at the start would have avoided it.

Planning addresses is like planning a city's street numbers before the city grows. Renumbering later means every letter goes to the wrong house for a while.

## The expensive mistake: overlaps

Two networks whose ranges **overlap** can't be peered or routed together. Cloud peering refuses overlapping ranges, VPNs and transit gateways can't route them, and the workarounds (NAT between networks, private links for single services) add cost and confusion. Overlaps also appear with networks you don't own: offices, partners, and the home networks of people on a VPN.

## A simple, workable plan

Most companies use one large private block and carve it top-down:

1. **Company**: one block, for example `10.0.0.0/8`, written down and owned by someone.
2. **Region**: a slice per region, for example `10.16.0.0/12` for one region and `10.32.0.0/12` for the next.
3. **Environment**: a `/16` per environment and region, for example `10.16.0.0/16` for production and `10.17.0.0/16` for staging.
4. **Subnets**: per tier and zone inside the `/16`, for example public, application and data subnets in each of three zones.

The exact sizes matter less than the habit: every network gets its range from the plan, and the plan lives in version control next to the infrastructure code.

## Leave room

Networks grow in ways you don't predict on day one:

- **Autoscaling** adds machines in busy hours.
- **Load balancers, private endpoints and managed services** take addresses from your subnets too.
- **Kubernetes** can use many addresses. On Amazon EKS with the default VPC CNI, every Pod gets an address from the subnet. Azure CNI can do the same, while overlay options such as Azure CNI Overlay and kubenet give Pods a separate range. GKE gives Pods and Services their own secondary ranges in the subnet.
- **New regions and new environments** need their own unused slices.

Size subnets generously, keep spare `/16`s for regions you don't use yet, and remember that clouds reserve 4 or 5 addresses in every subnet.

## Ranges to avoid

| Range | Why it clashes |
|---|---|
| `192.168.0.0/24`, `192.168.1.0/24` | Most home routers; VPN users can't reach your network |
| `172.17.0.0/16` | Docker's default bridge on every Docker host |
| `10.96.0.0/12` | A common Kubernetes Service range default (kubeadm) |
| Your offices' and partners' ranges | You may need to connect them later |
| `100.64.0.0/10` | Used by some providers and cluster setups as extra space |

## Tools that help

- **Amazon VPC IPAM** plans, allocates and monitors IP ranges across accounts and Regions, and can refuse a VPC whose range isn't from a pool.
- **Azure Virtual Network Manager** has IP address pools (IPAM) to allocate non-overlapping ranges to virtual networks.
- In Google Cloud, a **Shared VPC** keeps many projects on one centrally managed network, which keeps ranges in one place.
- For smaller teams, a simple table in the infrastructure repository, reviewed like code, works well.

## Worked example

A company plans two regions, three environments and one office:

| Purpose | Range |
|---|---|
| Company block | `10.0.0.0/8` |
| Office | `10.0.0.0/16` |
| Region 1: production, staging, development | `10.16.0.0/16`, `10.17.0.0/16`, `10.18.0.0/16` |
| Region 1: Kubernetes Pods (overlay) | `10.20.0.0/14` |
| Region 2: production, staging | `10.32.0.0/16`, `10.33.0.0/16` |
| Spare | everything else in `10.0.0.0/8` |

Nothing overlaps, every range comes from one documented block, and each region has room for new environments.

## Try it

1. Write your current networks' ranges into a file, one per line.
2. Check them for overlaps with Python: `ipaddress.ip_network(a).overlaps(ipaddress.ip_network(b))` for each pair.
3. Add your home network's range and Docker's `172.17.0.0/16` to the list and check again.

Nothing is created in the cloud, so there is nothing to clean up.

## Common mistakes

- Taking the tutorial default `10.0.0.0/16` for every network.
- Sizing subnets for today's machines and forgetting Pods, endpoints and load balancers.
- Choosing ranges that clash with home routers or Docker, then debugging "random" VPN failures.
- Keeping the plan in someone's head instead of in the repository.

## Key terms

- **Overlap**: two ranges that share at least one address; they can't be routed together.
- **Address plan**: the documented split of a company block into regions, environments and subnets.
- **IPAM**: IP address management; a tool or process that allocates ranges without clashes.
- **Secondary range**: an extra range in a subnet, used for example for Kubernetes Pods.
