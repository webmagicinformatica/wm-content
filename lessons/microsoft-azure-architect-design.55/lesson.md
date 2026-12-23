# Optimizing network performance: accelerated networking, proximity placement and global routing

An engineering firm runs a simulation on a cluster of VMs that exchange messages constantly, and every extra millisecond between them slows the whole job. The same firm has a design portal used by engineers on three continents, and the ones furthest away complain that pages crawl. And its head office copies large models to Azure over ExpressRoute each night. Three performance problems, each solved in a different place.

## Measure first

Before changing anything, find where the time goes:

- **Network Watcher Connection monitor** tracks latency, packet loss and reachability between VMs, on-premises hosts and endpoints over time.
- The **Azure network round-trip latency statistics** published by Microsoft show typical latency between regions.
- **Application Insights** shows where a request spends its time: network, server or database.

## Inside Azure

- **Accelerated networking** uses SR-IOV so network traffic bypasses the host's virtual switch: lower latency, less jitter and lower CPU use. It is supported on most VM sizes; enable it on every supported VM.
- **Proximity placement groups** place VMs physically close together in one datacentre for the lowest latency between them. They trade some availability flexibility for latency, so combine them with care.
- **VM size** sets the network bandwidth a VM can use; check each size's expected bandwidth.
- **Keep chatty tiers local:** put an app and its database in the same region, and the same zone when latency matters more than zone-redundancy; use **private endpoints** in the same region as the client.

## Between networks

- **VNet peering** carries traffic over the Microsoft backbone, with no gateway in the path; it is faster than a VPN between VNets.
- **ExpressRoute FastPath** sends data traffic straight from the on-premises network to the VMs, bypassing the ExpressRoute gateway, for the highest throughput and lowest latency.
- Choose an ExpressRoute **peering location** close to your sites.

## For global users

- **Azure Front Door** has an **anycast** edge: users connect to the nearest point of presence, and **split TCP** finishes the TCP and TLS handshakes there, so the long trip to the origin is over Microsoft's network on a warm connection.
- **Caching** at the Front Door edge serves static content without going back to the origin at all.
- **Azure Traffic Manager** **performance routing** sends each user's DNS query to the endpoint with the lowest latency, for any protocol.
- Deploy to more than one region when users are spread across the world.

These tools work together: Front Door gets users onto Microsoft's network quickly, while accelerated networking and placement make the servers behind it respond quickly.

## Worked example

1. **Simulation cluster:** the VMs go in a **proximity placement group** with **accelerated networking**, on an HPC VM size with high network bandwidth. Connection monitor confirms the latency drop.
2. **Design portal:** **Azure Front Door** serves it through the nearest edge with **caching** for static assets and split TCP for dynamic pages; a second region is added for the furthest users, with Front Door routing between them.
3. **Nightly model copies:** **ExpressRoute FastPath** is enabled so data bypasses the gateway, and the copy finishes sooner.

## Try it

1. In Cloud Shell, check whether a VM size supports accelerated networking: `az vm list-skus -l <region> --size Standard_D4s --query "[].{name:name, accel:capabilities[?name=='AcceleratedNetworkingEnabled'].value | [0]}" -o table`.
2. Create a proximity placement group: `az group create -n rg-az305-perf -l <region>` and `az ppg create -n ppg1 -g rg-az305-perf -t Standard`.
3. Clean up: `az group delete -n rg-az305-perf --yes`.

## Exam tips

- "Lowest latency between VMs in a cluster" points to a proximity placement group with accelerated networking.
- "Users worldwide see slow pages" points to Azure Front Door (edge, split TCP, caching).
- "Bypass the ExpressRoute gateway for throughput" points to FastPath.
- "Route users to the closest region for a non-HTTP app" points to Traffic Manager performance routing.

## Key terms

- **Accelerated networking:** SR-IOV networking that bypasses the host's virtual switch.
- **Proximity placement group:** a grouping that keeps VMs physically close.
- **Split TCP:** ending the user's TCP connection at the edge and reusing a connection to the origin.
- **Anycast:** one address announced from many locations, so users reach the nearest.
- **FastPath:** an ExpressRoute feature that bypasses the gateway for data traffic.
