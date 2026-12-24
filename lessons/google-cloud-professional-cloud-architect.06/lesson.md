# Case study: KnightMotives Automotive

KnightMotives makes battery electric, hybrid and combustion cars, and wants to move from manufacturing cars to creating a complete "automotive experience" within five years. Its battery electric vehicles (BEVs) have a modern in-vehicle experience; its hybrid and combustion (ICE) vehicles don't, and their sales and customer satisfaction are falling. Most of its IT is on-premises, with a mainframe and an outdated ERP, and it has suffered data breaches. This is the most hybrid of the four case studies, and it tests edge and connectivity, large-scale AI training, data platforms, security, EU data protection, modern dealer apps and people.

## The situation in brief

- **Vehicles:** inconsistent experience across models; multiple code bases; poor connectivity in rural areas.
- **IT:** mostly on-premises, some apps on major cloud platforms; supply chain on an outdated **mainframe**; outdated **ERP** makes promotions and dealer discounts hard.
- **Dealers:** an unreliable online build-to-order system; **no budget for new equipment**.
- **Data:** siloed; current AI infrastructure obsolete; wants to **monetise data** to fund new technology.
- **Security:** past breaches; **EU data protection** is critical.
- **People:** upskilling, hiring talent, and better communication between business and technical teams.

## Requirements to designs

| Requirement | Design |
|---|---|
| Real-time AI features with poor rural connectivity | **Edge processing** in the vehicle with on-device models; data buffered and **synced when connected**; **Pub/Sub** ingestion at scale |
| Consistent experience across models | One cloud backend and API layer for all models; over-the-air updates through a CI/CD pipeline |
| Autonomous driving development | Large-scale training on **TPUs or GPUs** (Agent Platform or GKE), sensor data in **Cloud Storage**, results in **BigQuery**, a scalable **simulation** environment on GKE with Spot VMs where possible |
| Data monetisation with privacy | A governed data platform: **BigQuery**, **Dataplex** for catalogue, quality and lineage, **Analytics Hub** (BigQuery sharing) to share datasets with partners, **Sensitive Data Protection** to de-identify |
| Security after breaches | **Security Command Center**, organisation policies, least-privilege IAM, **VPC Service Controls** around data, an **incident response plan** and security awareness training |
| EU data protection | **Resource location** organisation policy, **Assured Workloads** for EU data boundary controls, **CMEK** with keys in EU regions, access transparency |
| Plant and headquarters connectivity | **Dedicated or Partner Interconnect**, Cloud WAN-style designs with Network Connectivity Center hubs |
| Hybrid strategy, legacy mainframe and ERP | Keep them for now; expose them through **APIs with Apigee**; modernise gradually; mainframe data replicated to BigQuery for analytics |
| Build-to-order and dealer tools without new equipment | **Web apps on Cloud Run** used from existing browsers and devices; reliable, autoscaling ordering APIs |
| CRM and personalisation | A managed CRM integrated through APIs, with customer data in BigQuery |
| Upskilling and communication | Training and certification plans, a cloud centre of excellence, shared goals between business and IT |

## A data flow

1. A car processes sensor data locally and keeps working offline.
2. When connected, it sends events to **Pub/Sub**.
3. **Dataflow** cleans and routes them: personal data for EU drivers stays in EU regions.
4. Raw sensor data goes to **Cloud Storage** for training; events go to **BigQuery** for insights.
5. Training jobs on TPUs or GPUs produce new models; approved models go back to cars over the air.
6. Dealer apps on Cloud Run use APIs that reach the ERP through Apigee.

## Practice questions

**1. Personal data from EU drivers must stay in the EU. What's the most reliable control?**

An organisation policy for **resource locations** limited to EU regions (with Assured Workloads EU controls for the folder), plus CMEK with EU keys. A note in a wiki isn't a control.

**2. Dealers need a reliable build-to-order tool, but have no budget for new hardware. What fits?**

A web app on Cloud Run with autoscaling, used from the dealers' existing browsers.

**3. The ERP can't be replaced this year, but new apps need its pricing data. What should you recommend?**

Put **Apigee** in front of the ERP to expose secure, managed APIs, with caching and quotas to protect it.

## Exam tips

- "Rural connectivity" points to edge processing with sync, not a design that needs constant connectivity.
- EU data protection answers use location policies and keys, not just region choices by habit.
- Legacy systems that stay are wrapped with APIs and modernised gradually.
- People requirements (upskilling, communication) are part of the answer for change questions.

## Key terms

- **Edge processing:** computing in the vehicle or on site, close to where data is produced.
- **Over-the-air update:** software delivered to a vehicle through its network connection.
- **ERP:** enterprise resource planning, the system for orders, finance and supply chain.
- **Data monetisation:** earning revenue from data, for example by sharing it with partners.
