# Lab: Load test a Cloud Run service and find its limits before users do

**Goal:** validate a design under load instead of trusting it. You run a load test against a Cloud Run service, read latency percentiles and error rates, then change one setting that limits capacity and test again. You end with a capacity statement you could put in a design document.

**Where and cost:** your `pca-lab` project, in Cloud Shell and the console. About 30 minutes. A few thousand requests to a small service fall within Cloud Run's free tier. Delete the service at the end.

**Before you start:** watch the lesson "Testing and validating software and infrastructure: load, integration and policy tests". Continue in the project from the first lab, with the Cloud Run API enabled. Only load test services you own: testing someone else's endpoint without permission breaks Google Cloud's acceptable use policy.

## Step 1: Install a load testing tool

`hey` is a small open-source HTTP load generator. Install it with Go, which Cloud Shell includes:

```bash
go install github.com/rakyll/hey@latest
export PATH=$PATH:$(go env GOPATH)/bin
hey 2>&1 | head -3
```

The last command prints the start of `hey`'s usage text.

## Step 2: Deploy the service under test

Deploy the sample container with a fixed, small capacity so the limits are easy to reach: at most 2 instances, each handling at most 4 requests at once.

```bash
export REGION=us-central1
gcloud run deploy load-demo \
  --image=us-docker.pkg.dev/cloudrun/container/hello \
  --region=$REGION --allow-unauthenticated \
  --max-instances=2 --concurrency=4 --cpu=1 --memory=512Mi
export URL=$(gcloud run services describe load-demo --region=$REGION --format="value(status.url)")
curl -s -o /dev/null -w "%{http_code}\n" $URL
```

The last command prints `200`.

## Step 3: Run a baseline test within capacity

Send 400 requests from 4 concurrent workers. Total capacity is 2 instances × 4 requests = 8 at once, so this load fits.

```bash
hey -n 400 -c 4 $URL | sed -n '/Summary/,/Latency distribution/p;/Status code/,$p'
```

Read the output:

- **Summary:** `Requests/sec` and the average time.
- **Latency distribution:** `50%`, `90%` and `99%` lines, usually tens of milliseconds from Cloud Shell. The first requests are slower if an instance has to start (a cold start).
- **Status code distribution:** all `[200]`.

Write down the requests per second and the 99th percentile latency.

## Step 4: Push past the limit

Now send 40 concurrent workers, five times the capacity:

```bash
hey -n 2000 -c 40 $URL | sed -n '/Summary/,/Latency distribution/p;/Status code/,$p'
```

Compare with the baseline:

- The 90% and 99% latencies rise, because requests wait for a free slot.
- **Status code distribution** may now include `[429]` or `[500]` responses. Cloud Run returns these when no instance is available within its request queue time, because `--max-instances=2` stops it adding more.

Look at the same test from the platform's side. In the console, open **Cloud Run > load-demo > Metrics**. The **Container instance count** chart shows at most 2 instances, and **Request count** shows the non-200 responses by response code class. **Request latencies** shows the 99th percentile climbing during the second test.

## Step 5: Change the design and test again

Raise the instance limit, as you would after deciding the cost is acceptable:

```bash
gcloud run services update load-demo --region=$REGION --max-instances=10
hey -n 2000 -c 40 $URL | sed -n '/Summary/,/Latency distribution/p;/Status code/,$p'
```

The status codes are back to all, or nearly all, `[200]`, and the 99th percentile drops. The **Container instance count** chart shows more instances during this run.

Write a capacity statement for your notes, for example: "With 10 instances of 1 vCPU at concurrency 4, the service handled 40 concurrent clients at N requests a second with a 99th percentile of M ms and no errors." Add which test you would also run before go-live: a soak test (steady load for hours, to find memory leaks) and a peak test at the expected busiest hour times a safety margin.

## Check your work

- The baseline test returned only `200` responses.
- The test above capacity showed higher latency and, usually, some `429` or `500` responses with 2 instances.
- After raising `--max-instances`, the same test had (nearly) no errors.
- You wrote a capacity statement with numbers.

## Clean up

```bash
gcloud run services delete load-demo --region=$REGION --quiet
```

You can keep `hey`; it lives in your Cloud Shell home folder and costs nothing.

## Troubleshooting

- **`hey: command not found`.** Run the `export PATH=...` line again; each new Cloud Shell tab needs it.
- **No `429` or `500` in step 4.** Cloud Run queues requests for a while before it refuses them, and the sample answers fast. The latency increase is the signal. To see errors, run `hey -n 4000 -c 80 $URL`.
- **Very slow first requests in every test.** Instances scale to zero between tests. Add `--min-instances=1` if cold starts matter for your service, and include that cost in the design.
