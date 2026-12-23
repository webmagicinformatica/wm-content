# Azure Network Watcher: connection troubleshoot, IP flow verify, next hop, flow logs and Connection Monitor

An app VM can't reach its database VM on port 1433. It could be a network security group rule, a route sending traffic to a firewall, the database not listening, or a DNS problem. Guessing wastes hours. **Network Watcher** has one tool for each question, and together they find the cause in minutes.

## Network Watcher basics

- A regional service, **enabled automatically** in each region when you create a virtual network there. Its resources live in a resource group named **NetworkWatcherRG**.
- Its tools work on resources in virtual networks: VMs, scale sets, gateways and more.

## The diagnostic tools

| Tool | Question it answers |
|---|---|
| **IP flow verify** | Is a packet with this source, destination, port and protocol **allowed or denied** to or from a VM, and **which NSG rule** decides? |
| **Next hop** | Where does a packet from this VM go next (internet, virtual appliance, virtual network gateway, none), and **which route table** sent it there? |
| **Connection troubleshoot** | Can this source reach that destination over **TCP** or **ICMP** right now? It tests from a **VM**, **scale set**, **Application Gateway** or **Bastion host**, and shows **hop-by-hop** results, latency and the reason for a failure. |
| **NSG diagnostics** | For a flow, which NSGs apply and what each one decides. |
| **Effective security rules** | The combined NSG rules on a VM's network interface and subnet. |
| **Topology** | A diagram of resources in a virtual network and how they connect. |
| **Packet capture** | The actual packets to and from a VM, saved to storage or the VM's disk. Needs the **Network Watcher agent** VM extension. |

## Flow logs and traffic analytics

- **Virtual network flow logs** record IP traffic through a virtual network: source, destination, port, protocol and whether it was allowed. They're enabled on a virtual network, subnet or network interface and written to a storage account.
- They replace **NSG flow logs**: no new NSG flow logs can be created since **30 June 2025**, and NSG flow logs retire on **30 September 2027**. Migrate existing ones to virtual network flow logs.
- **Traffic analytics** processes flow logs into a **Log Analytics workspace** and shows top talkers, blocked traffic, traffic from malicious IPs and flows between regions.

## Connection Monitor

Where the tools above are one-off checks, **Connection Monitor** runs **continuous** tests:

- **Sources**: Azure VMs and scale sets, and on-premises machines with the **Azure Monitor Agent** (through Azure Arc).
- **Destinations**: VMs, IP addresses, URLs or Microsoft 365 endpoints.
- **Test groups** combine sources, destinations and **test configurations** (protocol, port, frequency, success thresholds).
- It reports **checks failed (%)** and **round-trip time**, shows the path and problem hops, and can raise **alerts** through Azure Monitor.

## Worked example

For the app VM that can't reach port 1433:

1. **Connection troubleshoot** from the app VM to the database VM on TCP 1433: unreachable, with the hop where it fails.
2. **IP flow verify** on the database VM for inbound TCP 1433 from the app's IP: **denied** by the rule `DenyAppSubnet` at priority 200, which is evaluated before the allow rule at 300.
3. The team fixes the rule priority. **Next hop** confirms the traffic stays inside the virtual network rather than going to a firewall.
4. **Connection troubleshoot** again: reachable.
5. They add a **Connection Monitor** test from the app VMs to the database every 30 seconds, with an alert if checks fail.

## Try it

1. Create a resource group for the exercise: `az group create -n rg-nwatch-lab -l <region>`.
2. Create a lab VM whose NSG has no inbound rules: `az vm create -g rg-nwatch-lab -n vm-lab --image Ubuntu2204 --admin-username azureuser --generate-ssh-keys --nsg-rule NONE`, and note its private IP from `az vm list-ip-addresses -g rg-nwatch-lab -n vm-lab -o table`.
3. Run **IP flow verify** for inbound SSH: `az network watcher test-ip-flow -g rg-nwatch-lab --vm vm-lab --direction Inbound --protocol TCP --local <private-ip>:22 --remote 203.0.113.7:50000`. Note the result and the rule it names.
4. Run **Next hop** to a public address: `az network watcher show-next-hop -g rg-nwatch-lab --vm vm-lab --source-ip <private-ip> --dest-ip 8.8.8.8`, and read the next hop type and route table.
5. Clean up: delete the VM and everything created with it, `az group delete -n rg-nwatch-lab --yes`.

## Exam tips

- "Which NSG rule blocks this traffic?": **IP flow verify**. It checks only NSG rules, not whether the application is listening.
- "Where is this packet routed?": **next hop**.
- "Test the connection end to end with hops": **connection troubleshoot**.
- "Monitor latency and loss continuously, with alerts": **Connection Monitor**. Packet capture needs the **Network Watcher agent** extension.
- Flow logs today: **virtual network flow logs** (no new NSG flow logs), analysed with **traffic analytics**. Don't delete NetworkWatcherRG, or Network Watcher turns off in those regions.

## Key terms

- **IP flow verify**: checks whether NSG rules allow a packet.
- **Next hop**: shows the next hop type and route for a packet.
- **Connection troubleshoot**: a live, hop-by-hop connectivity test.
- **Virtual network flow logs**: records of IP flows through a virtual network.
- **Connection Monitor**: continuous connectivity monitoring with alerts.
