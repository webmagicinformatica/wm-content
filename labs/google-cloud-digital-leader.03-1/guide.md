# Lab: Explore Google Cloud regions and measure latency

**Goal:** see Google Cloud's regions and zones for yourself, measure the latency from your browser to several regions, and use what you find to make availability choices for a made-up business.

**Where and cost:** your browser, signed in with a personal Google account. No Google Cloud project is used, so nothing costs money. About 20 minutes.

**Before you start**

- Open a document or a note to record your findings. A simple table works well.
- Decide on a made-up business to use, for example a food delivery app in your city.

## Find regions and zones

1. Open **cloud.google.com/about/locations**.
2. Find the map or list of **regions**. Choose **three regions near you** and **one far away** (for example, on another continent).
3. For each region, note:
   - its **name** (for example `asia-south1` and its city),
   - the **number of zones** it has (shown on the page, often as three).
4. Record them in a table:

   | Region | City | Zones | Latency (ms) |
   |---|---|---|---|
   | | | | |

## Measure latency with GCPing

1. Open **gcping.com**. The page measures the time a small request takes from your browser to each Google Cloud region.
2. Let the test run for a few seconds. The list sorts regions from fastest to slowest.
3. Find your four regions and copy their **median latency** into your table.
4. Compare the near and far regions. You should see that nearby regions answer in far fewer milliseconds than the distant one. That is **latency**: the delay caused mainly by distance.

## Choose regions for the made-up business

1. Choose a **primary region** for your business: usually the region closest to most of its users.
2. Choose a **disaster-recovery (DR) region**: a second region, far enough away that one event is unlikely to affect both, and allowed by any data residency rules.
3. Write one sentence for each choice, for example:
   - "Primary: the nearest region, because most customers are in this city and it has the lowest latency."
   - "DR: another region in the same country, because data must stay in the country."

## Look up a DNS name

1. Open **dns.google** (Google Public DNS's web tool).
2. Type the domain of a website you use, for example `example.com`, and select **Resolve**.
3. In the answer, find the **A** record (and **AAAA** if present). Note the **IP address** it returns.
4. This is what DNS does every time you visit a site: it translates the name into an IP address your browser can connect to.

## Decide on availability

Write three lines in your notes:

1. What latency users near each of your chosen regions should expect, based on your measurements.
2. Whether the app should run in **one zone**, **several zones** in one region, or **several regions**, and why. For most customer-facing apps, several zones protect against the failure of one zone; several regions add protection against a whole-region problem at a higher cost.
3. Which piece of the app could benefit from **edge locations** and **Cloud CDN**, such as images and menus that are the same for everyone.

## Check your work

Your notes list four regions with zone counts and measured latencies, a primary and a DR region with reasons, one DNS lookup and a one-paragraph availability choice.

## Clean up

Nothing to delete; no Google Cloud project is used. Keep your notes: the made-up business is a useful example for later sections.
