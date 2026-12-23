# Azure Bastion: SKUs and secure RDP and SSH without public IPs

A security review finds that every VM in a subscription has a public IP with port 3389 or 22 open to the internet, so admins can connect. Scanners hit those ports within minutes of a VM starting. The fix is **Azure Bastion**: a managed jump service that lets admins reach VMs with no public IP at all.

## How Bastion works

The admin opens the Azure portal and chooses **Connect, Bastion** on a VM. The browser talks to Bastion over **TLS on port 443**. Bastion then opens an **RDP** or **SSH** session to the VM's **private IP** inside the virtual network.

- VMs need **no public IP**.
- Ports **3389** and **22** are never open to the internet.
- There's no jump-box VM to patch: Microsoft runs and hardens the service.

## SKUs

| SKU | Key features |
|---|---|
| **Developer** | Free, runs on shared infrastructure, **one connection at a time**, portal only, VMs in the **same virtual network** only |
| **Basic** | Dedicated hosts, reaches VMs in **peered** networks, portal connections |
| **Standard** | Everything in Basic plus the **native client** (your own RDP or SSH app), **host scaling**, **IP-based connection** (for example to on-premises servers), **shareable links** and custom ports |
| **Premium** | Everything in Standard plus **session recording** and **private-only deployment** (no public IP on Bastion itself) |

You can **upgrade** a SKU (Developer to Basic, Basic to Standard, Standard to Premium), but you **can't downgrade**. To go down a tier, delete Bastion and deploy it again.

## Deployment

- A subnet named exactly **AzureBastionSubnet**, sized **/26 or larger**.
- A **Standard** public IP for Bastion. The Developer SKU and Premium private-only deployments don't need one. Basic public IPs retired in September 2025, so Standard is the only choice anyway.
- Usually deployed once in a **hub** network, reaching VMs in **peered spokes** (Basic and above).

## Native client

With the **Standard** or **Premium** SKU and native client support turned on, admins connect from their own machine using the Azure CLI:

- `az network bastion ssh` opens SSH, with a key or Microsoft Entra ID sign-in.
- `az network bastion rdp` opens the Windows Remote Desktop client.

## NSGs

You don't have to put an NSG on AzureBastionSubnet. If you do, it needs specific rules, including:

- Inbound **443** from **Internet** and from the **GatewayManager** service tag, and from **AzureLoadBalancer**.
- Inbound and outbound **8080** and **5701** within **VirtualNetwork** for the Bastion data plane.
- Outbound **3389** and **22** to **VirtualNetwork**, and **443** to **AzureCloud**.

The **target VMs'** NSG must allow RDP or SSH from the Bastion subnet's address range.

## Cost and clean-up

The **Developer** SKU is free. **Basic**, **Standard** and **Premium** bill **per hour** for as long as Bastion is deployed, whether anyone is connected or not, plus outbound data. Each extra scale unit on Standard or Premium adds to the hourly cost. In a lab, delete Bastion when you finish, and remember that its Standard public IP also has a small hourly charge.

## Worked example

A company has a hub network with two spokes. The admin creates **AzureBastionSubnet** as a /26 in the hub and deploys **Bastion Standard** with a Standard public IP and native client support. They remove every public IP from the VMs and update the spoke NSGs to allow 3389 and 22 only from the Bastion subnet's range. A Linux admin now runs `az network bastion ssh` from a laptop, and a Windows admin uses `az network bastion rdp`. Later, auditors ask for recordings of admin sessions, so the admin upgrades to **Premium**.

## Try it

Deploy a VM with no public IP, then connect with the **Developer** SKU from the VM's Connect page. Note that only one session at a time is allowed.

## Common mistakes

- Naming the subnet anything other than **AzureBastionSubnet**, or making it smaller than /26.
- Expecting the native client on Basic.
- Expecting the Developer SKU to reach peered networks.
- Adding an NSG to the Bastion subnet without the required rules.
- Leaving target VM NSGs closed to the Bastion subnet.
- Planning to downgrade later.

## Exam tips

- Subnet name and size: **AzureBastionSubnet**, **/26** or larger.
- Native client, shareable links, IP-based connection, host scaling: **Standard** or higher.
- Session recording and private-only: **Premium**.
- Upgrade yes, downgrade no.

## Key terms

- **Jump service**: a controlled entry point for admin sessions into private machines.
- **Native client**: your own RDP or SSH app, through Bastion.
- **Host scaling**: adding Bastion instances for more concurrent sessions.
- **Private-only deployment**: Bastion with no public IP, reached over private connectivity.
