# Migrating workloads to IaaS and PaaS: servers, web apps and containers

The assessment is done: 250 servers will be rehosted, 40 ASP.NET sites should move to a platform service, and one team runs everything on VMware tools it doesn't want to give up. Now the servers actually have to move, with as little downtime as possible and a way back if something goes wrong.

## Server migration with Azure Migrate

**Azure Migrate server migration** (the Migration and modernization tool) replicates servers to Azure and creates Azure VMs from them.

- **Agentless replication** for **VMware** and **Hyper-V** VMs: the appliance replicates disks without installing anything in the guest.
- **Agent-based replication** for **physical servers**, VMs in **other clouds**, and VMware cases agentless can't cover: a replication appliance and the Mobility service agent on each server.
- Replication is continuous after the first full copy, so the delta at cut-over is small.
- **Test migration** creates the VM in an isolated, non-production VNet so you can test the application without touching the source or production network.
- **Migrate** (cut-over) does a final sync, optionally shuts down the source, and starts the Azure VM.

## Azure VMware Solution

**Azure VMware Solution** runs VMware vSphere, vSAN and NSX on dedicated bare-metal hosts in Azure. Workloads move with **VMware HCX** without being converted, and the team keeps its VMware tools and skills. It fits when speed and staying on VMware matter more than moving to native Azure VMs; workloads can later be modernised to Azure services.

## Web apps to Azure App Service

Azure Migrate discovers ASP.NET apps on IIS and Java apps on Tomcat and can migrate them to **Azure App Service** at scale. Compatibility checks show what would block a move. The **App Service migration assistant** handles individual sites. For apps that should run as containers, Azure Migrate can also help containerise them for **Azure Kubernetes Service**; **Azure Container Apps** is another target for containerised apps.

## Planning the cut-over

- Replicate early; keep replication running until the cut-over window.
- Run **test migrations** for every application, with its owners testing.
- Lower **DNS TTLs** in advance so name changes take effect quickly.
- Agree a **maintenance window** and a **rollback plan**: the source stays intact until the workload is accepted, so rolling back means pointing users back at it.
- Migrate an application and its dependencies in the same wave.

## After the move

- **Right-size** with Azure Advisor and monitoring data.
- Enable **Azure Backup**, **Azure Monitor** and **Azure Update Manager**.
- Apply **Azure Hybrid Benefit** where you have licences.
- **Decommission** the source servers once the business accepts the workload.

## Worked example

1. The 250 VMware VMs are replicated **agentless** with Azure Migrate, in waves of 20 to 40 grouped by dependency analysis.
2. Each wave gets a **test migration** into an isolated VNet; application owners sign off.
3. Cut-over happens in a weekend window, after DNS TTLs were lowered a week earlier; the source VMs are kept powered off for two weeks as the rollback path.
4. The 40 ASP.NET sites move to **App Service** with Azure Migrate's web app migration.
5. The VMware-dependent team moves to **Azure VMware Solution** with HCX to keep its tools, with a plan to modernise later.

## Try it

1. In the portal open **Azure Migrate > Servers, databases and web apps** and look at the **Migration tools** tile.
2. Open the documentation page "Migrate VMware VMs to Azure (agentless)" and list the steps between replication and cut-over.
3. Nothing is created, so there is nothing to clean up.

## Exam tips

- "Test the migrated server without affecting production" points to a test migration.
- "VMware estate, no changes, keep vSphere tools" points to Azure VMware Solution.
- "Many ASP.NET sites onto PaaS" points to Azure Migrate web app migration to App Service.
- "Physical servers or another cloud" points to agent-based replication.

## Key terms

- **Agentless replication:** replicating VM disks through the hypervisor without software in the guest.
- **Test migration:** a trial Azure VM in an isolated network.
- **Cut-over:** the final switch from the source to Azure.
- **Azure VMware Solution:** VMware's stack on dedicated Azure hosts.
- **Rollback plan:** how you return to the source if the migration fails.
