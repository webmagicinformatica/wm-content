# Scenario review: compute, networking and monitoring

Same method as before: find the **deciding requirement**, cross out options that break it, and only then choose. These scenarios cover compute, networking, monitoring and backup.

## Scenario 1: the size isn't in the list

**Requirement:** resize a running VM to a size that **isn't offered** in its current list.
**Answer:** **stop (deallocate)** the VM, then resize. The list shows only sizes available on the VM's current hardware cluster; deallocating lets Azure place it on any cluster in the region. Resizing causes a restart either way, so plan downtime.

## Scenario 2: survive a datacenter failure

**Requirement:** two web VMs must stay available if **one datacenter** in the region fails.
**Options:** an availability set; **availability zones** (one VM in each of two zones); a larger VM; a proximity placement group.
**Answer:** **availability zones.** An availability set spreads VMs across fault domains **within one datacenter**, so it protects against rack failures, not a whole datacenter.

## Scenario 3: zero-downtime release on App Service

**Requirement:** deploy a new version with **no downtime**, keep the **production database connection string** in production, and be able to roll back fast.
**Answer:** deploy to a **staging slot**, mark the connection string as a **deployment slot setting** (sticky), warm it up, then **swap**. To roll back, swap again. Slots need **Standard** tier or higher.

## Scenario 4: spokes that can't reach each other

**Requirement:** Spoke A and Spoke B are both peered with the hub but can't talk to each other.
**Why:** peering is **not transitive**. Fix it by **peering the spokes directly**, or by routing through a hub **firewall or NVA** with **user-defined routes** and **allow forwarded traffic** on the peerings, or with Azure Virtual Network Manager connectivity.

## Scenario 5: the VM that can't be reached

**Requirement:** RDP to a VM fails, although an inbound rule **allows TCP 3389 at priority 300**.
**Why:** a **deny rule with a lower number** (for example priority 200) is evaluated first, and the first match wins. Check **effective security rules** or **IP flow verify**; also check the **subnet** NSG as well as the network interface NSG. Better still, use **Azure Bastion** instead of opening RDP.

## Scenario 6: alerts muted during maintenance

**Requirement:** no notifications on **Sunday 01:00-05:00**, but alert rules must stay unchanged.
**Answer:** an **alert processing rule** that **suppresses** actions on a schedule. Disabling rules would need editing each one and could be forgotten.

## Backup and Site Recovery

- **Which vault?** VMs, SQL in VMs, Azure Files: **Recovery Services vault**. Blobs, disks, PostgreSQL, AKS: **Backup vault**.
- **Prove DR works without affecting production:** **test failover** into an isolated network.
- **Restore a VM in the paired region at any time:** **cross region restore** on a **GRS** vault.

## Traps to remember

- **Deallocation**: needed for some resizes and disk changes; a stopped-but-allocated VM still costs compute.
- **Incremental vs complete**: complete deletes resources not in the template.
- **Peering is non-transitive**.
- **Standard Load Balancer is closed by default**: allow traffic with an NSG, and add a health probe.
- **Service endpoint vs private endpoint**: a service endpoint keeps the public IP of the service; a private endpoint gives a private IP.
- **Recovery Services vault vs Backup vault**.

## Checklist: compute

- ARM and Bicep: read, modify, deploy, export, decompile.
- VMs: sizes, disks, encryption at host, zones and sets, scale sets, moving.
- Containers: ACR, ACI, Container Apps; App Service plans, slots, TLS, backup, networking.

## Checklist: networking

- Virtual networks, subnets, IPs, peering, UDRs, NAT gateway.
- NSGs and ASGs, Bastion, service and private endpoints.
- DNS zones, load balancers, troubleshooting.

## Checklist: monitor and maintain

- Metrics, logs, diagnostic settings, KQL, alerts and action groups, Insights, Network Watcher.
- Vaults, policies, restore options, Site Recovery.

## Try it

1. Close the notes and re-answer the six scenarios and the backup questions from memory. For each, write down the deciding requirement and your answer.
2. Compare with the answers above, and mark any you missed or got right for the wrong reason.
3. For each miss, revisit the lesson on that topic (VM sizes, availability, App Service slots, peering, NSGs, alerts, backup or Site Recovery) and redo its lab or Try it steps.
4. Go through the three checklists and explain each item aloud in one sentence. Anything you can't explain goes on your review list before the practice exams.

## Exam tips

- "Datacenter failure" means **zones**; "rack or update failure" means **sets**.
- "Without changing the rules" in monitoring means **processing rules**.
- Read every NSG question for **priority numbers** and **both** NSGs.
