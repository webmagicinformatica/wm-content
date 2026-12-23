# Lab: Write a one-page design doc with a diagram

**Goal:** Write a one-page system design for a URL shortener in your `career-kit` repository. It follows the five steps of a design round: requirements, estimates, high-level design with a Mermaid diagram that GitHub renders, trade-offs, and a disaster recovery choice with its RTO and RPO.

**Where and cost:** Your private `career-kit` repository on github.com, in the browser. Allow about 15 to 20 minutes. It costs nothing.

## Before you start

- Sign in to github.com and open your `career-kit` repository.
- Keep the notes on the design round and on disaster recovery open beside you.

## Step 1: Create the file with the design-round headings

1. In `career-kit`, click **Add file > Create new file**.
2. In the **Name your file...** box, type `designs/url-shortener.md`. When you type the `/`, GitHub turns `designs` into a folder.
3. Paste these headings into the editor:

   ```markdown
   # Design: URL shortener

   ## 1. Requirements

   ## 2. Estimates

   ## 3. High-level design

   ## 4. Deep dive

   ## 5. Trade-offs and risks

   ## Disaster recovery
   ```

4. Click **Commit changes...**. In the dialog, set **Commit message:** `Add URL shortener design outline`, keep **Commit directly to the `main` branch** selected, and click **Commit changes**.

GitHub shows the rendered file with the title and six section headings.

## Step 2: Write the requirements and estimates

1. On the file page, click the pencil icon (**Edit this file**).
2. Under `## 1. Requirements`, add your requirements. Use these or your own:

   ```markdown
   **Functional**
   - A user submits a long URL and gets a short link.
   - Visiting the short link redirects to the long URL.
   - Links can expire after a date the user chooses.

   **Non-functional**
   - Availability: 99.9% for redirects (about 8.76 hours of downtime a year).
   - Latency: redirects feel instant for users across India.
   - Scale: read-heavy, with spikes when a link goes viral.
   - Cost: low when traffic is quiet.
   - Operability: deployed by a pipeline, monitored with alerts.
   ```

3. Under `## 2. Estimates`, write rounded numbers and label every assumption:

   ```markdown
   Assumptions: 10 million new links a month, 100 redirects per link,
   peak traffic 5 times the average, 500 bytes per link.

   - Writes: 10,000,000 / ~2,600,000 seconds a month = about 4 per second
   - Reads: about 400 per second on average, about 2,000 per second at peak
   - Storage: about 120 million links a year x 500 bytes = about 60 GB a year,
     about 300 GB over five years

   So: reads are about 100 times writes (cache them), and the data fits in
   one managed database.
   ```

4. Click **Commit changes...**, set **Commit message:** `Add requirements and estimates`, and click **Commit changes**.

## Step 3: Draw the high-level design as a Mermaid flowchart

GitHub renders a fenced code block marked `mermaid` as a diagram.

1. Click the pencil icon again.
2. Under `## 3. High-level design`, paste this block, including the three backticks and the word `mermaid`:

   ````text
   ```mermaid
   flowchart LR
       U[Users] --> CDN[CDN]
       CDN --> LB[Load balancer]
       LB --> APP1[App server zone A]
       LB --> APP2[App server zone B]
       APP1 --> CACHE[(Cache)]
       APP2 --> CACHE
       APP1 --> DB[(Database primary)]
       APP2 --> DB
       DB -. replication .-> STBY[(Database standby zone B)]
   ```
   ````

   Copy from ```` ```mermaid ```` to the closing ```` ``` ```` only.

3. Under the diagram, add two sentences explaining the flow, for example: "The CDN caches popular redirects. Stateless app servers in two zones check the cache, then the database, which has a standby in a second zone."
4. Click the **Preview** tab at the top of the editor. You should see boxes and arrows, with the cache and databases drawn as cylinders. If you see an error box instead, check that the first line inside the block is `flowchart LR`, that each arrow is written `-->`, and that the fence starts with exactly ```` ```mermaid ````.
5. Under `## 4. Deep dive`, write three lines on one part, such as how short codes stay unique.
6. Commit with **Commit message:** `Add high-level design diagram`.

## Step 4: Write three trade-offs and a disaster recovery choice

1. Edit the file again. Under `## 5. Trade-offs and risks`, write three trade-offs. Each one says what you chose, what it gains and what it costs. For example:

   ```markdown
   - **Cache in front of the database**: much lower database load and faster
     redirects, but a deleted link can still redirect until its TTL runs out.
   - **Managed relational database instead of self-run**: patching, backups and
     failover are handled for us, at a higher monthly price.
   - **Two zones in one region instead of two regions**: meets 99.9% at a
     lower cost, but a regional outage needs the DR plan below.
   ```

2. Under `## Disaster recovery`, pick one strategy and give its RTO and RPO with a reason:

   ```markdown
   - Strategy: pilot light. The database is replicated continuously to a
     second region; app servers there are off until needed.
   - RTO: 1 hour. Promote the replica, start app servers from the same
     container image, switch DNS.
   - RPO: 5 minutes, set by replication lag.
   - Why: cheaper than warm standby, and a one-hour outage is acceptable
     for this service. We test the failover twice a year.
   ```

   If you choose backup and restore instead, expect an RTO of hours, and an RPO that matches how often backups run.

3. Click **Preview**, read the whole page top to bottom, then commit with **Commit message:** `Add trade-offs and DR plan`.

**Command-line fallback:** to edit locally or in a Codespace instead:

```bash
git clone https://github.com/<your-username>/career-kit.git
cd career-kit
mkdir -p designs
# create and edit designs/url-shortener.md in your editor
git add designs/url-shortener.md
git commit -m "Add URL shortener design doc"
git push
```

The push ends with a line showing `main -> main`.

## Check your work

Open `designs/url-shortener.md` on github.com and confirm that it has:

- functional and non-functional requirements
- estimates with stated assumptions
- a rendered Mermaid diagram showing users, CDN, load balancer, app, cache and database
- three trade-offs, each with a gain and a cost
- a disaster recovery choice with an RTO and an RPO

Then explain the page out loud in five minutes.

## Clean up

Nothing to clean up. Keep `designs/url-shortener.md` in `career-kit` as part of your job-search kit.
