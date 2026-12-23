# Virtual machine options: Azure Virtual Machines, Virtual Machine Scale Sets, availability sets and Azure Virtual Desktop

An online shop runs its website on one virtual machine. During a festival sale, traffic triples and the site slows down. Next month a hardware fault in the datacenter restarts the machine, and the site is down for ten minutes. And the shop's new remote staff need Windows desktops they can reach from home. Azure has a different virtual machine option for each problem.

## Azure Virtual Machines

**Azure Virtual Machines** are infrastructure-as-a-service servers running Windows or Linux. You choose:

- the **size** (number of vCPUs, memory and other features),
- the **image** (for example Windows Server or Ubuntu Server, or your own custom image),
- the **disks** and the **network** it connects to.

You pay per second while the VM runs. A single VM is perfect for a test server, a custom application or a lift-and-shift migration, but on its own it is a single point of failure and has a fixed capacity.

## Virtual Machine Scale Sets

**Azure Virtual Machine Scale Sets** let you create and manage a group of identical, load-balanced VMs.

- **Autoscale:** the number of VMs grows or shrinks automatically based on demand (for example CPU usage) or a schedule.
- **High availability:** instances can be spread across **availability zones** and fault domains.
- **Central management:** configure, update and monitor all instances together.

Scale sets suit large workloads such as web front ends, compute-heavy jobs and big data. There is no extra charge for the scale set itself: you pay for the VMs, disks and networking it uses.

## Availability sets

An **availability set** is a way to keep VMs running when hardware fails or Azure performs planned maintenance, inside one datacenter. It spreads VMs across:

- **Fault domains:** groups of hardware that share power and network switches, like separate server racks. Up to three. If one rack fails, VMs in the other fault domains keep running.
- **Update domains:** groups of VMs that are rebooted together during planned maintenance. Up to twenty. Only one update domain is rebooted at a time.

Availability sets cost nothing extra. For new workloads, Microsoft recommends **availability zones** or **Virtual Machine Scale Sets** (flexible orchestration) instead, because they protect against a whole datacenter failure, not just a rack.

## Azure Virtual Desktop

**Azure Virtual Desktop** is a desktop and application virtualisation service that runs in Azure. Users connect to a full Windows desktop, or to individual apps, from almost any device: a Windows or Mac computer, a tablet, a phone or a web browser.

- **Windows 11 and Windows 10 multi-session:** several users share one VM, which lowers cost.
- **Central management and security:** company data stays in Azure, not on the user's device; Microsoft Entra ID and multifactor authentication protect sign-in.
- Suits remote and hybrid workers, contractors, and staff who need specialised software.

## Choosing

| Need | Option |
|---|---|
| One custom server | Azure Virtual Machines |
| Many identical VMs that grow with demand | Virtual Machine Scale Sets |
| Survive a rack failure or maintenance reboot in one datacenter | Availability set |
| Windows desktops for remote users | Azure Virtual Desktop |

## A worked example

The shop moves its website from one VM to a **scale set** across three availability zones, with an autoscale rule: add a VM when average CPU stays above 70%, remove one below 30%. During the sale, the set grows to eight VMs, then shrinks back overnight. A hardware fault now takes out one instance, and the load balancer sends traffic to the others. Remote staff sign in to **Azure Virtual Desktop** from their own laptops, while company data stays in Azure.

## Exam tips

- "Automatically add or remove identical VMs" points to **Virtual Machine Scale Sets**.
- **Fault domains** protect against hardware failure (up to 3); **update domains** against maintenance reboots (up to 20).
- Availability sets protect within **one datacenter**; availability zones protect across datacenters.
- "Remote desktops for employees on any device" points to **Azure Virtual Desktop**, with **multi-session** Windows.

## Key terms

- **Scale set**: a group of identical VMs managed and scaled together.
- **Fault domain**: VMs that share a power source and network switch.
- **Update domain**: VMs that are rebooted together during planned maintenance.
- **Multi-session**: several users sharing one Windows VM in Azure Virtual Desktop.
