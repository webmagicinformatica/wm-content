# Azure Monitor Insights: VM insights, Storage insights and Network insights

Users say the reporting app is slow. Is it the VM running out of memory, the storage account throttling requests, or a network problem between them? You could write queries for each, but Azure Monitor already has **Insights**: ready-made views for each service that answer the common questions in a few clicks.

## What Insights are

- **Curated monitoring experiences** for a service, built on **metrics** and **logs**.
- Mostly built from **workbooks**, so you can open, copy and customise them.
- Found under **Azure Monitor > Insights**, and on each resource's **Insights** or **Monitoring** pages.

## VM insights

**Enabling:** VM insights uses the **Azure Monitor Agent** and a **data collection rule (DCR)** that sends performance data to a **Log Analytics workspace**. You can enable it per VM, or at scale with **Azure Policy** for every VM and scale set in a subscription.

**Performance** shows CPU, available memory, logical disk space and IOPS, and network bytes, for one VM or the top VMs across subscriptions. It reads **guest** counters, so it sees **memory**, which platform metrics alone don't show for most VMs.

**Map** shows **processes** on each VM and their **connections** to other machines and services, with latency and failed connections. Map needs the **dependency agent** in addition to the Azure Monitor Agent, and the option to collect processes and dependencies in the DCR.

## Storage insights

A view across **all your storage accounts**, from platform metrics, with no setup:

- **Availability**: drops point to errors or throttling.
- **Transactions**: volume, split by API and **response type** (success, throttling, authorization errors, network errors).
- **Latency**: **end-to-end** (from the client's point of view) and **server** (time inside Azure Storage).
- **Capacity**: used space per account and service.

How to read latency: if **end-to-end latency is high but server latency is low**, the time is spent **outside** storage: a slow client, a busy VM, or a network path. If **both are high**, look at the storage account itself, for example throttling or the request pattern.

## Network insights

- **Health and metrics** of network resources across subscriptions: load balancers, VPN and ExpressRoute gateways, Application Gateways, firewalls, NAT gateways and more, with alerts that have fired.
- **Topology**: a diagram of virtual networks, subnets and resources and how they connect.
- **Connectivity**: results from **Connection Monitor** tests.
- **Traffic**: flow logs and **traffic analytics**.

## Workbooks and dashboards

- **Workbooks** combine text, KQL queries, metrics and parameters into interactive reports. Copy an Insights workbook to change it, or build your own.
- **Azure Monitor dashboards** (and shared portal dashboards) pin charts for at-a-glance views.

## Worked example

For the slow reporting app, the admin opens **VM insights**: CPU is fine, but **available memory** dips near zero every evening when reports run. **Map** shows the VM talking to a storage account and a SQL server, with no failed connections. **Storage insights** shows end-to-end latency rising with server latency flat, which fits a busy client rather than a slow account. Resizing the VM to one with more memory fixes the problem.

## Try it

1. Create a resource group and a workspace: `az group create -n rg-vmi-lab -l <region>`, then `az monitor log-analytics workspace create -g rg-vmi-lab -n law-vmi`.
2. Create a small VM: `az vm create -g rg-vmi-lab -n vm-lab --image Ubuntu2204 --size Standard_B1s --admin-username azureuser --generate-ssh-keys --nsg-rule NONE`.
3. In the portal, open the VM's **Insights** page, choose **Enable**, pick **law-vmi**, and turn on processes and dependencies (Map), so the dependency agent is installed too.
4. After 15 to 20 minutes, open the **Performance** tab and read CPU and available memory.
5. Open the **Map** tab, select the VM, and read its processes and their connections.
6. Clean up: `az group delete -n rg-vmi-lab --yes`, and delete any data collection rule the wizard created in another resource group (**Monitor > Data Collection Rules**).

## Exam tips

- VM insights needs the **Azure Monitor Agent**, a **data collection rule** and a **Log Analytics workspace**; Map also needs the **dependency agent**, and stays empty without it.
- Enable VM insights at scale with **Azure Policy**.
- VM memory comes from VM insights' guest counters, not from platform metrics.
- Storage latency: end-to-end high, server low means a **client or network** issue, not slow storage.
- Network topology and health in one view: **Network insights**. Customise Insights through **workbooks** before building dashboards from scratch.

## Key terms

- **Insights**: curated monitoring views per service.
- **Data collection rule**: tells the Azure Monitor Agent what to collect and where to send it.
- **Dependency agent**: collects process and connection data for Map.
- **End-to-end latency**: total time seen by the client.
- **Workbook**: an interactive report of text, queries and charts.
