# Azure Load Balancer: public and internal, health probes, rules and outbound rules

A shop runs its website on three VMs. One crashes on a busy afternoon, and a third of customers get errors, because traffic still goes to it. **Azure Load Balancer** spreads traffic across VMs and, with a **health probe**, stops sending new connections to one that fails.

## What it is

Azure Load Balancer works at **layer 4**: it balances **TCP** and **UDP** flows by IP address and port. It doesn't read HTTP paths or terminate TLS.

- **Standard SKU** is the one to use. The **Basic** SKU **retired on 30 September 2025**.
- Standard is **secure by default**: inbound traffic is blocked unless an **NSG** on the backend subnet or NIC allows it.
- Standard frontends can be **zone-redundant**, surviving a zone failure.
- The **Gateway** SKU chains third-party network virtual appliances, such as firewalls, transparently into the traffic path.

## Public or internal

| Type | Frontend | Typical use |
|---|---|---|
| **Public** | A Standard **public IP** | Internet-facing websites and APIs |
| **Internal** | A **private IP** in a subnet | App and database tiers, reached from the network, peered networks or on premises |

## Backend pools

A **backend pool** lists the targets: VMs or **Virtual Machine Scale Set** instances in the **same virtual network**. You add members **by NIC** or **by IP address**.

## Health probes

A probe checks each backend on a schedule.

- **TCP**: does the port accept a connection?
- **HTTP** or **HTTPS**: does a path, such as /health, return **200**?
- **Interval** (for example 5 seconds) and **threshold** (consecutive failures before marking unhealthy).

An unhealthy instance gets **no new flows**. Existing flows continue until they end. Probes come from **168.63.129.16**, which the **AzureLoadBalancer** service tag covers.

## Load-balancing rules

A rule maps a **frontend IP and port** to a **backend pool and port**, with a probe. Options:

- **Distribution mode**: the default is a **five-tuple hash** (source IP, source port, destination IP, destination port, protocol). **Session persistence** by **client IP** (two-tuple) or **client IP and protocol** (three-tuple) keeps a client on one backend.
- **Floating IP**: the backend receives the frontend IP itself, used for SQL Server Always On listeners.
- **HA ports**: on an **internal** load balancer, one rule for **all ports and protocols**, typically in front of network virtual appliances.

## NAT and outbound

- An **inbound NAT rule** forwards a frontend port to **one** VM's port, for example frontend 50001 to VM1 port 22. A newer form maps a **range of frontend ports** across a whole backend pool, one port per instance, which suits scale sets. Better still, use Azure Bastion for admin access.
- **Outbound rules** set **SNAT** for backends of a public load balancer: which public IPs they use and how many ports each instance gets. For general outbound access, a **NAT gateway** on the subnet is now the recommended choice.

## When to pick something else

| Need | Service |
|---|---|
| HTTP routing by path or host, TLS offload, WAF | **Application Gateway** |
| Global HTTP entry with caching and WAF | **Azure Front Door** |
| DNS-based routing between regions, any protocol | **Traffic Manager** |

## Worked example

The admin creates a **Standard public** load balancer with frontend IP 203.0.113.20, a backend pool of three VMs by NIC, an **HTTP probe** on /health every **5 seconds**, and a rule from frontend port **80** to backend port **80**. The NSG on the web subnet allows TCP 80 from Internet. VM2's web service crashes; the probe fails twice and VM2 gets no new connections until it recovers.

## Try it

1. Create a resource group and a network: `az group create -n rg-lb-lab -l <region>`, then `az network vnet create -g rg-lb-lab -n vnet-lab --address-prefixes 10.0.0.0/16 --subnet-name snet-web --subnet-prefixes 10.0.1.0/24`.
2. Create the load balancer, probe and rule: `az network lb create -g rg-lb-lab -n lb-lab --sku Standard --public-ip-address pip-lb --frontend-ip-name fe --backend-pool-name pool`, `az network lb probe create -g rg-lb-lab --lb-name lb-lab -n http-probe --protocol Http --port 80 --path /`, and `az network lb rule create -g rg-lb-lab --lb-name lb-lab -n http --protocol Tcp --frontend-port 80 --backend-port 80 --frontend-ip-name fe --backend-pool-name pool --probe-name http-probe`.
3. Allow web traffic: `az network nsg create -g rg-lb-lab -n nsg-web`, then `az network nsg rule create -g rg-lb-lab --nsg-name nsg-web -n allow-http --priority 100 --access Allow --protocol Tcp --source-address-prefixes Internet --destination-port-ranges 80`.
4. Create two web VMs and add them to the pool: `for i in 1 2; do az vm create -g rg-lb-lab -n vm$i --image Ubuntu2204 --vnet-name vnet-lab --subnet snet-web --nsg nsg-web --nsg-rule NONE --admin-username azureuser --generate-ssh-keys; az vm run-command invoke -g rg-lb-lab -n vm$i --command-id RunShellScript --scripts "sudo apt-get update && sudo apt-get install -y nginx"; az network nic ip-config address-pool add -g rg-lb-lab --nic-name vm${i}VMNic --ip-config-name ipconfigvm$i --lb-name lb-lab --address-pool pool; done`.
5. Browse to the frontend address from `az network public-ip show -g rg-lb-lab -n pip-lb --query ipAddress -o tsv`.
6. Stop the web service on one VM, `az vm run-command invoke -g rg-lb-lab -n vm1 --command-id RunShellScript --scripts "sudo systemctl stop nginx"`, then open the load balancer's **Metrics**, choose **Health Probe Status**, and watch it drop while the site still loads from vm2.
7. Clean up: `az group delete -n rg-lb-lab --yes`.

## Exam tips

- Layer 4, Standard only, closed by default: an **NSG** must allow client traffic. Layer 7 path routing: **Application Gateway**.
- Probe a port the app really listens on. Backends must share one virtual network, and a Standard load balancer needs a Standard public IP.
- Same client to same VM: **session persistence**.
- Reach one VM's port through the frontend: **inbound NAT rule**.
- All ports on an internal load balancer: **HA ports**.

## Key terms

- **Frontend**: the IP clients connect to.
- **Backend pool**: the targets that receive traffic.
- **SNAT**: translating private source addresses to a public IP for outbound traffic.
