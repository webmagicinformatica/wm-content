# Lab: Serve static content through Cloud CDN and see the cache work

**Goal:** lower latency and load on the origin with a cache at Google's edge. You put a Cloud Storage bucket behind a global external Application Load Balancer, turn on Cloud CDN, and prove that repeat requests come from the cache. You also see how `Cache-Control` headers decide what gets cached.

**Where and cost:** your `pca-lab` project, in Cloud Shell and the console. About 30 minutes. The load balancer's forwarding rule costs about US$0.025 an hour, and the cache and storage for one small file cost a fraction of a cent. Delete the load balancer at the end; it keeps charging while it exists.

**Before you start:** watch the lesson "Scalability and performance: autoscaling, caching, content delivery and latency". Continue in the project from the first lab. This lab makes one bucket public. If your project sits in an organization that enforces public access prevention, the public step fails: use a personal project, or read the steps and skip the lab.

## Step 1: Create a bucket with a page and an image

1. In Cloud Shell, set your variables. The bucket name must be globally unique, so it includes your project id:

   ```bash
   export PROJECT_ID=$(gcloud config get-value project)
   export BUCKET=${PROJECT_ID}-cdn-demo
   ```

2. Create the bucket and two files. The page asks caches to keep it for an hour; the second file asks them not to store it at all:

   ```bash
   gcloud storage buckets create gs://$BUCKET --location=us-central1 \
     --uniform-bucket-level-access
   echo "<h1>Served from the edge</h1>" > index.html
   date -u > now.txt
   gcloud storage cp index.html gs://$BUCKET/ --cache-control="public, max-age=3600"
   gcloud storage cp now.txt gs://$BUCKET/ --cache-control="no-store"
   ```

3. Let anyone read the objects. This is what a public website bucket needs:

   ```bash
   gcloud storage buckets add-iam-policy-binding gs://$BUCKET \
     --member=allUsers --role=roles/storage.objectViewer
   ```

   The command prints the bucket's new IAM policy with `allUsers`.

## Step 2: Build the load balancer with Cloud CDN

1. Create a backend bucket with Cloud CDN turned on. `CACHE_ALL_STATIC` caches static content and respects headers such as `no-store`:

   ```bash
   gcloud compute backend-buckets create cdn-demo-backend \
     --gcs-bucket-name=$BUCKET --enable-cdn --cache-mode=CACHE_ALL_STATIC
   ```

2. Create the URL map, the HTTP proxy, a global IP address and the forwarding rule:

   ```bash
   gcloud compute url-maps create cdn-demo-map --default-backend-bucket=cdn-demo-backend
   gcloud compute target-http-proxies create cdn-demo-proxy --url-map=cdn-demo-map
   gcloud compute addresses create cdn-demo-ip --global
   gcloud compute forwarding-rules create cdn-demo-rule --global \
     --address=cdn-demo-ip --target-http-proxy=cdn-demo-proxy --ports=80
   export LB_IP=$(gcloud compute addresses describe cdn-demo-ip --global --format="value(address)")
   echo $LB_IP
   ```

   The last command prints the load balancer's IP address.

   **UI alternative:** **Network services > Load balancing** shows `cdn-demo-map` with one backend bucket, and **Network services > Cloud CDN** lists the backend with CDN on.

3. A new load balancer takes a few minutes to answer. Repeat this until it prints the page:

   ```bash
   curl -s http://$LB_IP/index.html
   ```

   You see `<h1>Served from the edge</h1>`. Until then you may see a 404 or a connection error.

## Step 3: Watch the cache

1. Request the page three times and show only the useful headers:

   ```bash
   for i in 1 2 3; do
     curl -s -o /dev/null -D - http://$LB_IP/index.html | grep -iE "^(HTTP|age|cache-control)"
     echo ---
     sleep 2
   done
   ```

   The first response comes from the bucket. Later ones carry an `Age:` header, the number of seconds the copy has been in the edge cache. An `Age` header means a cache hit.

2. Now request the `no-store` file:

   ```bash
   for i in 1 2; do curl -s -D - http://$LB_IP/now.txt | grep -iE "^(age|cache-control)|UTC"; echo ---; done
   ```

   No `Age` header appears, because Cloud CDN doesn't store content marked `no-store`. Each request goes back to the bucket.

3. Optional: look at the cache decisions in the load balancer's request logs. Log entries take a minute or two to arrive, so if the query returns nothing, wait and run it again:

   ```bash
   gcloud logging read 'resource.type="http_load_balancer" AND httpRequest.requestUrl:"index.html"' \
     --limit=5 --format="table(timestamp,httpRequest.cacheHit,httpRequest.cacheLookup)"
   ```

   Rows with `cacheHit` set to `True` were served from the edge. If no rows appear after five minutes, request logging is off for this backend in your project; the `Age` header is enough proof.

4. Write down one sentence on when Cloud CDN helps (many users reading the same content, far from the origin) and one on what it doesn't fix (personalised or `no-store` responses still reach the origin).

## Check your work

- `curl http://LB_IP/index.html` returns the page through the load balancer.
- Repeat requests for `index.html` show an `Age` header; requests for `now.txt` don't.
- `gcloud compute backend-buckets describe cdn-demo-backend --format="value(enableCdn)"` prints `True`.

## Clean up

Delete the load balancer parts in this order, then the bucket:

```bash
gcloud compute forwarding-rules delete cdn-demo-rule --global --quiet
gcloud compute addresses delete cdn-demo-ip --global --quiet
gcloud compute target-http-proxies delete cdn-demo-proxy --quiet
gcloud compute url-maps delete cdn-demo-map --quiet
gcloud compute backend-buckets delete cdn-demo-backend --quiet
gcloud storage rm -r gs://$BUCKET
rm -f index.html now.txt
```

## Troubleshooting

- **`One or more users named in the policy do not belong to a permitted customer` or `public access prevention` when you add `allUsers`.** An organization policy blocks public buckets in this project. Use a personal project without an organization.
- **The load balancer returns 404 for more than 10 minutes.** Check the object names with `gcloud storage ls gs://$BUCKET` and that the URL map points at `cdn-demo-backend`.
- **No `Age` header on `index.html`.** The first request fills the cache, and each edge location has its own cache. Run the loop again; requests from Cloud Shell usually reach the same edge.
- **`The resource ... is already being used by ...` on delete.** Delete in the order shown: the forwarding rule first, the backend bucket last.
