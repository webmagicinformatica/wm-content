# Azure regions, region pairs and sovereign regions

A shop in Pune wants to move its website to Azure. Its customers are in India, its finance team says customer records must stay in the country, and the owner asks one simple question: if a whole city has a disaster, does the website survive? Every one of those answers starts with the same choice: **which Azure region** to use.

## What a region is

An **Azure region** is a geographical area on the planet that contains one or more datacenters, networked together with a low-latency network. When you create most Azure resources, such as a virtual machine, a storage account or a database, you pick the region it runs in. Azure has more than 60 regions around the world, so there is usually one close to your users.

A few services are **global** and don't ask for a region at all, for example Microsoft Entra ID, Azure Front Door and Azure DNS. Everything else lives in the region you choose.

## Why the choice of region matters

The region decides more than the location on a map:

| Factor | What changes by region |
|---|---|
| **Latency** | The closer the region is to your users, the faster the response. |
| **Data residency and compliance** | Some laws and contracts require data to stay in a country or area. |
| **Service availability** | New services and VM sizes don't reach every region at the same time. |
| **Price** | The same resource can cost a different amount in different regions. |

Regions are grouped into **geographies**, for example India, Europe or the United States. A geography is a market that usually keeps data inside its borders, which helps with data residency rules.

## Region pairs

Many Azure regions are **paired** with another region in the same geography, usually at least 300 miles (about 480 kilometres) apart where possible. Central India, for example, is paired with South India, and West Europe with North Europe. The distance means a large regional disaster, such as a flood or a long power cut, is unlikely to hit both regions.

Region pairs give you three benefits:

- **Updates one at a time.** Planned Azure platform updates roll out to one region of a pair at a time, so a problem with an update doesn't affect both.
- **Recovery priority.** In a broad outage that affects many regions, Microsoft prioritises restoring one region of each pair.
- **Replication target.** Some services replicate to the paired region automatically. Geo-redundant storage (GRS), for example, keeps copies of your data in the paired region.

Most pairs are two-way, but a few are one-way, and **not every region has a pair**. Some newer regions have no pair and rely on **availability zones** inside the region for resilience instead. When you design for disaster recovery, check the current list of region pairs in the Azure documentation.

## Sovereign regions

Most customers use Azure's public regions. **Sovereign regions** are separate instances of Azure, physically and logically isolated from the public cloud, for compliance or legal reasons:

- **Azure Government** is for US government agencies and their partners. It runs in datacenters in the United States, operated by screened US personnel, and meets US government compliance requirements.
- **Azure operated by 21Vianet** serves customers in China. Microsoft doesn't operate it directly: 21Vianet, a Chinese company, runs it, to meet Chinese law.

A sovereign region has its own portal address and its own accounts. Resources there are not visible from the public Azure cloud.

## A worked example

Back to the shop in Pune. Its choices look like this:

1. **Primary region: Central India.** It is close to customers, so pages load fast, and data stays in India for the finance team.
2. **Disaster recovery: South India**, the paired region. Backups and geo-redundant storage go there, far enough away to survive a disaster in one city, and still inside India.
3. **Check before building.** The team confirms that every service and VM size it needs is available in both regions, and compares prices with the pricing calculator.

A US federal agency would make a different first choice: Azure Government, because its rules require it.

## Try it

1. In the Azure portal, start creating a storage account (don't create it).
2. Open the **Region** list and find the regions in your geography.
3. Search the Azure documentation for "Azure region pairs" and find the pair for the region closest to you.
4. Cancel the creation: nothing was created, so there is nothing to clean up.

## Exam tips

- A **region** is a geographical area with one or more datacenters; most resources are deployed to a region.
- A **region pair** is two regions in the same geography, usually 300 miles or more apart, with one-at-a-time updates and recovery priority.
- Not every region has a pair; newer regions may rely on availability zones.
- "US government agency" points to **Azure Government**; "China" points to **Azure operated by 21Vianet**.
- "Data must stay in the country" is a **data residency** requirement: choose a region (and pair) inside that country or geography.

## Key terms

- **Region**: a set of datacenters in one geographical area, connected by a low-latency network.
- **Geography**: a market of one or more regions that respects data residency boundaries.
- **Region pair**: two regions in the same geography that back each other up.
- **Sovereign region**: an isolated instance of Azure for compliance or legal needs.
