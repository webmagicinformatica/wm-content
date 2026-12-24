# One model, three clouds: VPC, VNet and Google Cloud VPC differences that bite

You know how to build a network on AWS, and now a project needs the same design on Azure or Google Cloud. Most of what you know carries over. A few details don't, and those are the ones that cause outages: a subnet that can't reach the internet, a firewall rule that is far wider than you thought, or a "gateway" that isn't what you expected.

Three car makers all sell cars with a steering wheel, pedals and lights, but the indicator stalk is on a different side in each, and that is the one you hit by mistake.

## The shared model

All three clouds give you the same building blocks:

- a **private address space** (a CIDR range such as `10.0.0.0/16`),
- **subnets** that divide it,
- **route tables** that decide where traffic goes,
- a **way out** to the internet,
- **firewall rules**,
- **private access** to the provider's own services,
- **connections** to other networks: peering, VPNs and dedicated links.

The names are **Amazon VPC**, **Azure Virtual Network** (VNet) and **Google Cloud VPC**.

## Scope: the first difference

| | Amazon VPC | Azure Virtual Network | Google Cloud VPC |
|---|---|---|---|
| Network | Regional | Regional | **Global** |
| Subnet | In **one Availability Zone** | Regional, **spans zones** | Regional, spans zones |

On AWS you need a subnet per zone for each tier, so a three-tier app across two zones has six subnets. On Azure one subnet per tier covers all zones. On Google Cloud one network can hold subnets in many regions, and machines in different regions talk over internal addresses with no peering.

## The way out

- **AWS**: a public subnet has a route `0.0.0.0/0` to an **internet gateway**. Private subnets send outbound traffic to a **NAT gateway**, which can be **zonal** (one per Availability Zone) or **regional**.
- **Azure**: virtual networks created after **31 March 2026** have **private subnets by default**: no default outbound access. A VM needs a **NAT Gateway** on its subnet (the recommended way), a load balancer **outbound rule**, or its own **public IP** to reach the internet.
- **Google Cloud**: a VM needs an **external IP** or **Cloud NAT** on its subnet's region. Routes to the internet exist by default; the address is what's missing.

## Default firewall stance

- **AWS**: a new **security group** denies all inbound traffic and allows all outbound.
- **Azure**: every **NSG** has default rules, including `AllowVnetInBound`, which allows traffic from anywhere in the virtual network (and peered networks), and `DenyAllInBound` at the end. Your rules sit above them by priority.
- **Google Cloud**: every network has **implied rules**: deny all ingress, allow all egress. The **default network**, created automatically in new projects, adds permissive rules such as allowing SSH, RDP and ICMP from anywhere and all internal traffic. Remove them, or don't use the default network.

## Reserved addresses and special addresses

Each subnet loses a few addresses to the provider: **5 on AWS, 5 on Azure, 4 on Google Cloud**. A `/28` subnet has 16 addresses, so only 11 or 12 are usable. Each cloud also has special addresses: the **metadata service** at `169.254.169.254` on all three, and the **provider DNS resolver** (on AWS the VPC range base plus two, on Azure `168.63.129.16`, on Google Cloud the metadata server). Don't block them in host firewalls.

## Naming traps

- **"Gateway"** means different things: an AWS internet gateway is the door to the internet; an Azure VPN gateway connects networks; Azure Application Gateway is a layer 7 load balancer.
- **Azure service endpoints** and **AWS gateway endpoints** keep traffic to a service on the provider's network, but the service is still reached at its public address. They don't give the service a **private IP** in your network; private endpoints do.
- **Peering is not transitive** in any of them: if A peers with B and B with C, A cannot reach C through B.

## Worked example: the same app subnet three times

```bash
aws ec2 create-subnet --vpc-id vpc-0a1b2c3d4e5f60718 \
  --cidr-block 10.0.1.0/24 --availability-zone eu-west-1a

az network vnet subnet create -g rg-demo --vnet-name vnet-demo \
  -n app --address-prefixes 10.0.1.0/24

gcloud compute networks subnets create app --network=demo \
  --region=europe-west1 --range=10.0.1.0/24
```

The AWS subnet names one Availability Zone, so you repeat it for a second zone. The Azure subnet names no zone: it spans them. The Google Cloud subnet names a region inside a global network. Then each needs its own way out: a NAT gateway route on AWS, a NAT Gateway on the Azure subnet, Cloud NAT for the Google Cloud region.

## Try it

1. In the Google Cloud console, open **VPC network > Firewall** in a new project and read the rules on the `default` network.
2. In the Azure portal, open any network security group and select **Inbound security rules**; find `AllowVnetInBound` and `DenyAllInBound`.
3. In the AWS console, open **VPC > Subnets** and note the Availability Zone column.

Nothing is created, so there is nothing to clean up.

## Common mistakes

- Expecting a new Azure VM to reach the internet without a NAT Gateway or public IP.
- Leaving the Google Cloud default network's open rules in place.
- Building one AWS subnet per tier and having no second zone.
- Forgetting reserved addresses when sizing small subnets.
- Assuming peering chains through a middle network.

## Key terms

- **Availability Zone**: an isolated location within a region.
- **NAT gateway**: lets private machines reach out without being reachable.
- **Implied rules**: Google Cloud's built-in deny-ingress and allow-egress rules.
- **Default outbound access**: Azure's old implicit internet access, off by default for new virtual networks.
- **Transitive**: passing through a middle network to a third one.
