# Regions, availability zones and edge locations on AWS, Azure and Google Cloud

A shop in Chennai puts its website in a data centre on another continent. Every page takes a little longer to load, and a new data law says customer records must stay in the country. Both problems come down to one early choice: where the resources live. Cloud providers organise their infrastructure into **regions**, **availability zones** and **edge locations**, and knowing the difference helps you choose well.

## Regions

A **region** is a geographic area, such as a city or part of a country, where a provider runs one or more data centres. Each of the big providers has dozens of regions around the world and adds more every year, so always check the provider's live map rather than a number in a book or video.

You choose a region when you create most resources. Resources in different regions are largely independent, which protects you from a problem in one area.

## Availability zones

Inside a region, providers build **availability zones**: separate data-centre locations, each with its own power, cooling and networking. They are far enough apart that a fire, flood or power cut in one is unlikely to affect another, but close enough for fast, low-latency links between them.

If you run copies of your application in two or three zones, the failure of one data centre does not take your application down.

| | AWS | Microsoft Azure | Google Cloud |
|---|---|---|---|
| Name | Availability Zones | Availability zones | Zones |
| Coverage | Every region has several | Many regions, but **not every region** has them | Every region has several |

Think of a region as a city, its zones as separate neighbourhoods with their own power stations, and edge locations as corner shops near your house.

## A few naming differences

- **Azure region pairs**: many Azure regions are paired with another region in the same geography, for disaster recovery and staged platform updates. Some newer regions are not paired.
- **Google Cloud's global network**: a Google Cloud VPC network is global, so one network can have subnets in many regions. Some Google Cloud services also offer **multi-region** locations.
- **AWS Local Zones and Wavelength Zones**: Local Zones place some AWS services in large cities closer to users; Wavelength Zones sit inside telecom networks for very low latency to mobile devices.
- **Azure Extended Zones** and **Google Distributed Cloud**: Azure places a small set of services in some cities, and Google Cloud offers hardware and services that run at your own sites when that is needed.

## Edge locations

**Edge locations** are smaller sites placed close to users. They do not run your whole application. They cache content and answer DNS queries so that users get responses quickly. There are many more edge locations than regions.

Content delivery networks (CDNs) use them:

- **Amazon CloudFront**
- **Azure Front Door**
- **Cloud CDN** on Google Cloud

## Zonal, regional and global services

Services differ in how far they reach:

- **Zonal**: a virtual machine and its disk live in one zone. If that zone fails, that machine is affected.
- **Regional**: some storage and managed databases keep copies across the zones of a region.
- **Multi-region**: some storage keeps copies in more than one region.
- **Global**: DNS and identity services are not tied to one region.

Knowing which kind a service is tells you what you must do yourself for resilience.

## How to choose a region

1. **Closeness to users**: nearer means lower latency, so pages and APIs respond faster.
2. **Data residency and law**: some data must stay in a certain country or area.
3. **Services and machine types**: not every service or size is offered in every region.
4. **Price**: the same resource can cost different amounts in different regions. Check the pricing page for each.
5. **Sustainability**: providers publish information about the energy used in their regions, and some regions have a lower carbon footprint.

## A worked example

A learning platform has most of its users in India and must keep student records in the country.

- It picks a region in India that offers the services it needs, and compares the price with a second Indian region.
- It runs its web servers in at least two availability zones of that region, behind a load balancer.
- It stores videos in regional object storage and serves them through a CDN, so learners in other countries still get fast playback from a nearby edge location.

## Try it

1. Open the global infrastructure or locations page of AWS, Azure and Google Cloud.
2. Find the region closest to you on each map.
3. Check whether that region has availability zones, and whether it is paired (Azure).
4. Nothing was created, so there is nothing to clean up.

## Common mistakes

- Running everything in one zone and calling it highly available.
- Assuming every Azure region has availability zones.
- Picking a region far from users because it was the default in the console.
- Forgetting that data residency rules apply to backups and copies too.
- Expecting every service and machine size to exist in every region.

## Key terms

- **Region**: a geographic area with one or more data centres.
- **Availability zone**: a separate data-centre location inside a region with its own power, cooling and network.
- **Region pair**: two Azure regions in the same geography linked for disaster recovery.
- **Edge location**: a small site near users used for caching content and DNS.
- **CDN**: content delivery network, which serves content from edge locations.
- **Latency**: the delay for data to travel between two points.
- **Data residency**: rules about where data is stored.
