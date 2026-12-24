# Google Cloud's global infrastructure: regions, zones and choosing a location

Imagine you run an online shop for customers in India and Europe. You create your first virtual machine and the console asks: which region, which zone? Pick badly and pages feel slow, your data sits in the wrong country, or a single outage takes the whole shop down. This page explains what those choices mean and how to make them.

## Regions and zones

Google Cloud runs in data centres around the world, grouped into **regions** and **zones**.

- A **region** is a geographic area, such as `us-central1` (Iowa), `europe-west2` (London) or `asia-south1` (Mumbai). Regions are far enough apart that a disaster in one is very unlikely to affect another.
- A **zone** is a deployment area inside a region, such as `us-central1-a`. A region usually has three zones (some have more). Each zone has its own power, cooling and networking, so a failure in one zone should not take down the others.
- Zones in the same region are connected by fast, low-latency links, so spreading an app across zones costs little in speed.

Names follow a pattern: the region name, then a letter for the zone. Zone letters are not in a fixed order and are not the same in every region, so always list them instead of guessing.

## Where resources live: the four scopes

Every resource has a scope, and the scope decides what a failure can affect.

| Scope | Examples | What it means |
|---|---|---|
| Zonal | Compute Engine VMs, zonal persistent disks | Lives in one zone; if that zone fails, so does the resource |
| Regional | Subnets, regional managed instance groups, Cloud Run services, Cloud SQL instances | Lives in one region, often spread across its zones |
| Multi-regional | Cloud Storage buckets in `US` or `EU`, BigQuery datasets in a multi-region | Data is stored in more than one region of a large area |
| Global | VPC networks, global load balancers, images, IAM policies | Not tied to a location; usable from every region |

Knowing the scope explains many design choices. A single VM is zonal, so a zone outage stops it. A regional managed instance group or a Cloud Run service keeps running if one zone fails.

## The network and the edge

Google connects its regions with its own private global network. Traffic between your resources in different regions travels on that network rather than the public internet. Google also has many **points of presence** at the network edge, close to users. Services such as Cloud CDN and the front ends of global load balancers use these edge locations, so a user's request enters Google's network near them and is cached or routed from there.

## Choosing a location

Ask these questions, roughly in this order:

1. **Where are your users?** Put the workload close to them for lower latency.
2. **Where must the data stay?** Laws, contracts or company policy may require data to stay in a country or area (data residency).
3. **Is everything you need available there?** Not every product, machine type or GPU is in every region or zone. Check before you design.
4. **What does it cost?** Prices differ between regions, and moving data between regions or to the internet costs money.
5. **How green is it?** Google publishes carbon information for its regions, and the console marks some as lower-carbon.

Then design for failure. Spread instances across **zones** for high availability (surviving a zone outage). Keep a copy in another **region** for disaster recovery (surviving a regional outage).

The two goals are often mixed up. **High availability** keeps you running through a zone failure, using several zones in one region, with almost no data loss. **Disaster recovery** brings you back after a whole region fails, from a copy in a second region, usually after a short recovery time.

## Worked example: checking a location with gcloud

You want an `e2-medium` VM close to users in India. In Cloud Shell:

```bash
# All regions, with their status
gcloud compute regions list

# The zones in one region
gcloud compute zones list --filter="region:asia-south1"

# Is the machine type you want offered in a zone?
gcloud compute machine-types list --zones=asia-south1-a --filter="name=e2-medium"

# Which GPUs are offered in that zone?
gcloud compute accelerator-types list --filter="zone:asia-south1-a"
```

If the machine type list comes back empty, that zone doesn't offer it: try another zone or region. Newer machine series and GPUs are often offered in only some zones, so check before you design around one. For products other than Compute Engine, the documentation has a "locations" page for each product, and Google Cloud's product availability page lists products by region.

## Try it

1. Open Cloud Shell and run `gcloud compute regions list`. Find the region closest to you.
2. List the zones of that region with `gcloud compute zones list --filter="region:REGION"`.
3. Check whether `e2-micro` is offered in one of those zones.
4. Look up the locations page for Cloud Run and see whether it runs in your chosen region.
5. Nothing was created, so there is nothing to clean up.

## Exam tips

- Know each resource's scope: VMs and zonal disks are zonal; subnets are regional; VPC networks, images and global load balancers are global.
- "Survive a zone failure" means spread across zones in one region (regional resources or a regional managed instance group). "Survive a region failure" means a second region.
- Data residency requirements decide the region first; latency and price come after.
- Not every machine type, GPU or product is in every zone: a scenario where creation fails in one zone may be fixed by choosing another zone.

## Key terms

- **Region**: a geographic area with several zones, such as `europe-west2`.
- **Zone**: an isolated deployment area within a region, such as `europe-west2-b`.
- **Multi-region**: a large area, such as `US` or `EU`, where some services store data in more than one region.
- **Resource scope**: whether a resource is zonal, regional, multi-regional or global.
- **Point of presence**: an edge location where traffic enters Google's network close to users.
- **Data residency**: a requirement that data stays in a particular country or area.
