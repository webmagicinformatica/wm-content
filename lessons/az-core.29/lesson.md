# Azure Arc: managing servers and Kubernetes outside Azure

A manufacturer runs servers in its own datacenter, virtual machines in Amazon Web Services, a Kubernetes cluster in a factory and workloads in Azure. Four places, four sets of tools, four inventories, and no single way to apply a security rule everywhere. **Azure Arc** brings all of them into one place: Azure.

## What Azure Arc is

**Azure Arc** **extends Azure management and governance** to resources **outside Azure**: in your **own datacenter**, at the **edge** (such as factories and stores) and in **other clouds** (such as AWS and Google Cloud).

Arc **projects** those resources into **Azure Resource Manager**. Each one appears in the Azure portal as an Azure resource, so you can use the same tools on it as on native Azure resources:

- Put it in a **resource group** and add **tags**.
- Control access with **Azure RBAC**.
- Apply rules with **Azure Policy**.
- Monitor it with **Azure Monitor**.
- Protect it with **Microsoft Defender for Cloud**.

The resource keeps running where it is. Only the **management** comes from Azure.

## What Arc can manage

| Resource type | Examples |
|---|---|
| **Servers** | Physical or virtual **Windows and Linux** servers anywhere |
| **Kubernetes clusters** | Clusters on-premises or in other clouds |
| **Azure data services** | **SQL Managed Instance** and **PostgreSQL** running on your own Kubernetes |
| **SQL Server** | SQL Server instances outside Azure |
| **Virtualisation platforms** | **VMware vSphere** and **System Center Virtual Machine Manager** environments |

## How it connects

For servers, you install the **Azure Connected Machine agent** on each machine. The agent connects outbound to Azure over HTTPS and registers the server as an **Azure Arc-enabled server** resource. Kubernetes clusters are connected with an agent deployed into the cluster.

## Why use Arc

- **One inventory**: see every server and cluster, wherever it runs, in one place.
- **One set of rules**: assign the same Azure Policy definitions to on-premises and other-cloud resources.
- **Security everywhere**: Defender for Cloud assesses and protects non-Azure servers.
- **Consistent access**: the same RBAC roles control who can manage them.
- **GitOps for Kubernetes**: deploy configuration to many clusters from a Git repository.

## Arc and the exam's hybrid scenarios

AZ-900 questions often describe a company that **can't move** some servers yet, because of regulation, latency to factory machines, or hardware it has just bought. The answer for **managing** those servers with Azure tools is Azure Arc. Related services you might see in the same question:

- **Azure Migrate**: discover, assess and **move** servers to Azure.
- **Azure ExpressRoute** or a **VPN gateway**: **connect** an on-premises network to Azure privately.
- **Azure Local** (formerly Azure Stack HCI): run Azure services on **hardware in your own datacenter**, managed through Arc.

Arc doesn't replace any of these: it's the management layer across them.

## Arc versus migration

Arc **doesn't move** anything. If you want a server to **become** an Azure VM, that's a job for **Azure Migrate**. If you want to keep it where it is but **manage** it from Azure, that's Arc.

## A worked example

1. The manufacturer installs the Connected Machine agent on 40 on-premises servers and 20 AWS VMs.
2. They connect the factory's Kubernetes cluster.
3. All of them appear in the Azure portal, in resource groups, with **tags** for site and owner.
4. A single **Azure Policy** assignment checks that every server has the security baseline.
5. **Defender for Cloud** raises an alert on one AWS VM, and the team sees it in the same dashboard as their Azure VMs.

## Exam tips

- Clue words for **Azure Arc**: **"manage on-premises and multicloud resources from Azure"**, **"apply Azure Policy outside Azure"**, **"hybrid management"**.
- Arc **manages** resources where they are; **Azure Migrate** **moves** them to Azure.
- Arc-enabled resources get Azure features such as **tags, RBAC, Policy and Monitor**.

## Key terms

- **Hybrid**: a mix of on-premises and cloud.
- **Multicloud**: using more than one cloud provider.
- **Connected Machine agent**: the software that connects a server to Azure Arc.
