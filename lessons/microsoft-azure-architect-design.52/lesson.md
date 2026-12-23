# Connecting Azure resources to the internet: public IPs, NAT Gateway and explicit outbound access

A software company runs a web app on virtual machines. Customers reach it from the internet. The VMs also call a partner's payment API, and the partner only accepts calls from addresses it has allow-listed. The security team adds one more rule: no VM may have its own public IP address, and administrators must still be able to sign in. Every part of that is a design decision about inbound and outbound internet traffic.

## Inbound: public IPs on the front, not on every VM

- Put **Standard public IP addresses** on a shared entry point: **Azure Load Balancer**, **Azure Application Gateway**, **Azure Front Door** or **Azure Firewall**.
- The **Basic** public IP SKU and Basic Load Balancer retired on **30 September 2025**: designs use **Standard** only.
- Standard public IPs are secure by default (closed until a network security group allows traffic) and can be zone-redundant.
- A VM with its own public IP is a direct target; avoid it unless there is a clear reason.

## Outbound: default outbound access is retired

In the past, a VM with no public IP still reached the internet through a hidden, Microsoft-owned address (**default outbound access**). That address could change, couldn't be allow-listed and wasn't secure by design.

- Since **31 March 2026**, new virtual networks created with API version 2025-07-01 or later get **private subnets** by default (`defaultOutboundAccess = false`): VMs in them have no internet access unless you design it.
- So design **explicit outbound**:
  - **Azure NAT Gateway**, the recommended option;
  - **load balancer outbound rules** on a Standard Load Balancer;
  - **Azure Firewall**, when outbound traffic must be inspected and filtered;
  - a public IP on the VM, rarely.

## Azure NAT Gateway

- Attach it to a subnet; all outbound traffic from that subnet uses its **static public IPs** or a **public IP prefix**.
- Provides many **SNAT ports**, so busy apps don't run out of outbound connections.
- Available as **zone-redundant** (StandardV2) or **zonal**; check the current documentation for each SKU's features.
- Outbound only: it never accepts unsolicited inbound connections.

## Public IP prefixes

A **public IP prefix** is a reserved, contiguous range of public addresses. Partners can allow-list the whole range once, and you can add NAT gateway or load balancer addresses from it later without asking them to change anything.

## Administrator access without public IPs

- **Azure Bastion** gives RDP and SSH to VMs through the Azure portal or native clients, over TLS, with no public IP on the VM.
- **Just-in-time VM access** in **Microsoft Defender for Cloud** opens management ports only on request, for a limited time, from approved addresses.

## Worked example

The software company:

1. Customers reach the app through **Azure Front Door** (with WAF) and a **Standard Load Balancer**; the VMs have no public IPs.
2. The VM subnet is a private subnet; a **NAT Gateway** with a static IP from a **public IP prefix** handles outbound calls.
3. The partner allow-lists the prefix; future addresses come from the same range.
4. Administrators use **Azure Bastion**; management ports are closed to the internet.
5. A network security group on the subnet allows inbound traffic only from the `AzureFrontDoor.Backend` service tag (plus `AzureLoadBalancer` for health probes), and the app checks the `X-Azure-FDID` header so only this Front Door profile gets through.

## Try it

1. In Cloud Shell: `az group create -n rg-az305-nat -l <region>`.
2. Create a public IP: `az network public-ip create -g rg-az305-nat -n pip-nat --sku Standard`.
3. Create the NAT gateway: `az network nat gateway create -g rg-az305-nat -n natgw --public-ip-addresses pip-nat`.
4. Create a VNet and attach it: `az network vnet create -g rg-az305-nat -n vnet1 --address-prefixes 10.0.0.0/16 --subnet-name app --subnet-prefixes 10.0.1.0/24`, then `az network vnet subnet update -g rg-az305-nat --vnet-name vnet1 -n app --nat-gateway natgw`.
5. Clean up: `az group delete -n rg-az305-nat --yes`.

## Exam tips

- "Partners must allow-list one outbound IP" points to NAT Gateway with a static public IP or prefix.
- "No VM may have a public IP, admins need RDP or SSH" points to Azure Bastion.
- "New VNet, VMs can't reach the internet" reminds you that private subnets are now the default: add explicit outbound.
- "Inspect and filter outbound traffic by domain" points to Azure Firewall.

## Key terms

- **Default outbound access:** the retired implicit internet access for VMs without public IPs.
- **Private subnet:** a subnet with no default outbound access.
- **NAT Gateway:** a managed service for outbound internet access with static IPs.
- **SNAT port:** a port used to translate private outbound connections to a public IP.
- **Public IP prefix:** a reserved, contiguous range of public IP addresses.
