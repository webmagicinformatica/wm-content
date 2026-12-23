# Troubleshooting load balancing and network connectivity

At 9 a.m. the help desk reports that the company's site behind an Azure load balancer won't load. Guessing wastes time. A **checklist**, with one tool for each question, finds the cause quickly.

## Step 1: are the backends healthy?

Open the load balancer and check:

- **Health probe status** for each backend instance.
- **Load Balancer Insights** (under Monitoring), which draws the frontend, rules, probes and backends with their health.
- Metrics: **Data Path Availability** (can the frontend reach the backends at all?) and **Health Probe Status** (what share of probes succeed?).

If probes fail, ask three questions:

1. **Is the app listening** on the probe port and path? Check on the VM itself, for example with `ss -tlnp` or `netstat -an`.
2. **Do NSGs allow the probe?** Probes come from **168.63.129.16**, matched by the **AzureLoadBalancer** service tag. The default rule allows it, but a custom deny-all at a lower number can block it.
3. **Is the OS firewall** on the VM blocking the port?

## Step 2: does the NSG allow client traffic?

A **Standard** load balancer is **closed by default**. Even with healthy probes, client traffic is dropped unless an NSG on the backend subnet or NIC allows it, for example TCP 443 from Internet.

## Internal load balancer gotchas

- **No hairpin**: a backend VM calling the internal load balancer frontend it sits behind can fail, when the flow is sent back to itself. Call another tier, or the backend directly.
- Clients must be in the **same virtual network**, a **peered** network, or a network connected by **VPN** or **ExpressRoute**.

## Network Watcher tools

| Question | Tool |
|---|---|
| Can A reach B on this port, and where does it fail? | **Connection troubleshoot** |
| Which NSG rule allows or denies this packet? | **IP flow verify** |
| Where does traffic to this address go next? | **Next hop** |
| What rules really apply to this NIC? | **Effective security rules** |
| What routes really apply to this NIC? | **Effective routes** |

Connection troubleshoot tests a real connection from a VM to an address, port or resource and reports hops, latency and the blocking component.

## Common causes

- An **NSG deny** rule, often on the subnet nobody checked.
- A **user-defined route** sending traffic to a network virtual appliance that's **stopped** or doesn't forward.
- **Overlapping address spaces** between peered or connected networks.
- **DNS** resolving to a **public IP** instead of a **private endpoint**, because the privatelink zone isn't linked.
- The **OS firewall** on the VM.

## Recent changes and platform health

- **Resource health** shows whether Azure itself had a problem with the resource, and when.
- The **activity log** lists recent control-plane changes: who edited an NSG, a route table or the load balancer, and when.

## Worked example

The help desk's site fails. **Health probe status** shows all backends at 0%. On a VM, the app listens on 443, but the probe is set to HTTP port 80 on /health, which doesn't exist. That explains the probes, but the admin also checks the activity log: someone added an NSG rule at priority 150 denying all inbound traffic last night. **IP flow verify** confirms that rule denies TCP 443 from the internet. The admin fixes the probe to HTTPS 443 /health, moves the deny rule below an allow rule for 443, and Data Path Availability returns to 100%.

## Try it

1. Create a resource group for the exercise: `az group create -n rg-nw-lab -l <region>`.
2. Create a VM whose NSG has no inbound rules: `az vm create -g rg-nw-lab -n vm-lab --image Ubuntu2204 --admin-username azureuser --generate-ssh-keys --nsg-rule NONE`, and note its private IP from `az vm list-ip-addresses -g rg-nw-lab -n vm-lab -o table`.
3. Run **IP flow verify** for a closed port: `az network watcher test-ip-flow -g rg-nw-lab --vm vm-lab --direction Inbound --protocol TCP --local <private-ip>:22 --remote 203.0.113.7:50000`, and note which rule it names.
4. Run **next hop** to a public address: `az network watcher show-next-hop -g rg-nw-lab --vm vm-lab --source-ip <private-ip> --dest-ip 8.8.8.8`, and read the next hop type.
5. Clean up: `az group delete -n rg-nw-lab --yes`.

## Working in order

The order matters because each step rules out a layer. Healthy probes prove the app, the VM's firewall and the probe path all work. A clean IP flow verify proves the NSGs. A correct next hop proves the routing. Only then is DNS or the client worth chasing. Write down what you checked and what you found, so the next person doesn't repeat it.

## Exam tips

- Which NSG rule blocks it: **IP flow verify**. Check the subnet NSG as well as the NIC NSG.
- Which route is used: **next hop** or **effective routes**.
- End-to-end reachability: **connection troubleshoot**. Change one thing at a time, so you know what fixed it.
- Probes need the **AzureLoadBalancer** tag allowed, and an internal load balancer can't be tested from one of its own backends (no hairpin).

## Key terms

- **Data Path Availability**: frontend-to-backend reachability metric.
- **Hairpin**: a backend calling its own load balancer's frontend.
- **Next hop**: where Azure sends a packet next.
