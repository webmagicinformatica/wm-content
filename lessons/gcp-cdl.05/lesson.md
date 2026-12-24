# Private cloud, hybrid cloud and multicloud: which fits which business

A hospital group wants modern apps for patients, but its regulator says some patient records must stay in its own
data centre. A media company already runs most of its systems on one cloud provider, but wants Google's AI for a new
product. A start-up has no data centre at all. These three organisations need different cloud **architectures**, the
overall shape of where their systems run. This lesson explains public, private, hybrid and multicloud, and which fits
which business.

## Public cloud

The **public cloud** is infrastructure owned and run by a provider such as Google Cloud and shared by many customers,
each kept separate from the others. You rent resources on demand over the internet and pay for use.

- **Fits:** new projects, variable demand, organisations that want speed and no hardware to run.
- **Trade-off:** you depend on the provider and must design for its shared responsibility model.

## Private cloud

A **private cloud** is cloud-style infrastructure (self-service, automation, pooled resources) used by **one
organisation only**, usually in its own data centre or a dedicated hosted environment.

- **Fits:** strict control requirements, special hardware, or workloads that must stay on premises.
- **Trade-off:** you buy and run the hardware, so you keep the up-front cost and the work of operating it, and you
  can't scale beyond what you own.

## Hybrid cloud

A **hybrid cloud** connects on-premises or private cloud infrastructure with a public cloud, so that they work as one
environment.

- **Fits:** the hospital, which keeps regulated records on premises and runs patient apps and analytics in the cloud;
  a manufacturer with systems in its factories; a company moving to the cloud step by step.
- **Bursting:** running normally on premises and using public cloud capacity for peaks.
- **Trade-off:** two environments to connect, secure and operate.

## Multicloud

**Multicloud** means using services from **more than one public cloud provider**.

- **Fits:** the media company that keeps its existing provider and adds Google Cloud for AI; organisations that want
  the best service for each job, need to meet a regulation, or want to reduce dependence on one vendor.
- **Trade-off:** more skills to learn, more tools and more places to secure and monitor.

Hybrid and multicloud often appear together: an organisation may run on premises *and* on two public clouds.

## Making many environments manageable

The cost of hybrid and multicloud is complexity. Open technologies help: **Kubernetes**, for example, runs the same
way on premises and on different clouds, so teams can use one set of skills and tools. Google Cloud offers products
designed for this, such as GKE Enterprise for managing clusters across environments and BigQuery Omni for analysing
data stored in other clouds.

## A worked example

| Organisation | Need | Architecture |
|---|---|---|
| Start-up | Speed, no hardware | Public cloud |
| Defence supplier | Everything under its own control | Private cloud |
| Hospital group | Regulated records stay on premises; modern apps in the cloud | Hybrid cloud |
| Media company | Keep its main provider; use Google's AI for one product | Multicloud |

## Try it

1. Think of an organisation you know and list where its systems run today.
2. Write which architecture it has now: public, private, hybrid or multicloud.
3. Name one business reason it might move toward a different one, and the extra work that would create.

## Exam tips

- **Hybrid** = on premises (or private cloud) **plus** public cloud. **Multicloud** = **more than one public cloud**.
  Don't mix them up.
- Data that must stay on premises for regulation points to **hybrid**.
- Avoiding lock-in or using the best service from each provider points to **multicloud**.
- Open technologies such as Kubernetes reduce the complexity of hybrid and multicloud.

## Key terms

- **Public cloud**: provider-owned infrastructure shared by many customers and rented on demand.
- **Private cloud**: cloud-style infrastructure for one organisation only.
- **Hybrid cloud**: on-premises or private infrastructure connected to a public cloud.
- **Multicloud**: using more than one public cloud provider.
- **Bursting**: using public cloud capacity for demand peaks.
