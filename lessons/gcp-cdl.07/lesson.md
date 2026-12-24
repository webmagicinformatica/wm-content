# Google's global network: regions, zones and edge locations

A payments company in Singapore wants its app to keep working even if a data centre loses power, to answer quickly for
customers across Asia, and to keep customer data in the country. All three goals depend on one decision: **where** in
Google Cloud its systems run. This lesson explains the building blocks: **regions**, **zones** and **edge locations**,
and the private network that connects them.

## Regions

A **region** is a specific geographic area where Google Cloud runs data centres, such as `asia-southeast1` in Singapore,
`europe-west2` in London or `us-central1` in Iowa. Google Cloud has dozens of regions around the world, and adds more
over time (check the locations page for the current list).

When you create a resource, you usually choose its region. You base that choice on:

- **Closeness to users**: nearer means lower latency.
- **Data residency**: some laws and policies require data to be stored in a particular country or area.
- **Service availability**: not every service or machine type is offered in every region.
- **Price**: prices differ a little between regions.

## Zones

Each region contains several **zones** (usually three), named like `asia-southeast1-a`, `-b` and `-c`. A zone is a
deployment area inside a region with its own independent power, cooling and networking. A problem in one zone, such as
a power failure, should not affect the others.

That gives you two levels of protection:

- **Across zones** in one region: if one zone fails, the others keep serving. This is the usual way to get **high
  availability** with low latency between copies.
- **Across regions**: if a whole region has a problem, another region far away can take over. This is **disaster
  recovery**, and it also lets you serve users on different continents.

## Zonal, regional and global resources

Resources come in three scopes, and the scope decides what a failure takes down:

| Scope | Example | What it means |
|---|---|---|
| Zonal | A single virtual machine | Lives in one zone; fails if that zone fails |
| Regional | A regional Cloud Storage bucket, a regional managed database | Copies spread across zones in one region |
| Global | A global load balancer, a Cloud DNS zone | Available worldwide, not tied to one region |

## Edge locations and the network

**Edge locations**, also called **points of presence**, are places where Google's network connects to the internet
and to other networks, close to users in many cities. There are many more of them than regions.

- **Cloud CDN** (content delivery network) caches content such as images and videos at the edge, so it reaches users
  quickly without travelling all the way to the region each time.
- Google's **private global network** carries traffic between regions and edge locations on its own fibre, including
  subsea cables. A user's request can enter Google's network at a nearby edge location and travel the rest of the way on
  Google's network instead of the public internet.

## A worked example

The Singapore payments company:

| Goal | Choice |
|---|---|
| Keep data in the country | Run in the Singapore region |
| Survive a power failure in one data centre | Spread the app and database across three zones |
| Survive a regional disaster | Keep a recovery copy in another region, as its regulations allow |
| Fast app for customers across Asia | Static content cached at the edge with Cloud CDN; traffic on Google's network |

## Try it

1. Open the Google Cloud locations page (cloud.google.com/about/locations) and find the region nearest to you and how
   many zones it has.
2. Open gcping.com and compare the latency from your browser to your nearest region and to one on another continent.
3. Write one sentence on which region you would choose for a business in your city, and why.

## Exam tips

- A **region** contains **zones**; zones are independent failure domains inside a region.
- **Multi-zone** = high availability within a region. **Multi-region** = disaster recovery and global reach.
- **Data residency** requirements are met by choosing the region (and controlling where data can be stored).
- **Edge locations** and **Cloud CDN** bring content close to users; they are not where you run your database.

## Key terms

- **Region**: a geographic area with several zones.
- **Zone**: an isolated deployment area inside a region.
- **Edge location (point of presence)**: where Google's network meets other networks near users.
- **Cloud CDN**: Google Cloud's content delivery network, which caches content at the edge.
- **Data residency**: keeping data in a specific geographic location.
