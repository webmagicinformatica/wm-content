# Service APIs and quotas: enabling services, reading quotas and requesting increases

The night before a launch, your team runs the script that scales the service to 40 VMs. Twelve start, and the rest fail with `Quota 'CPUS' exceeded`. The code was fine; the project simply wasn't allowed that many CPUs in that region. Enabling the right APIs, checking where products are available and reading quotas early are small tasks that save launches.

## Every product is an API

Each Google Cloud product is a service API, and a project can only use the ones that are **enabled** in it.

```bash
gcloud services list --enabled
gcloud services enable compute.googleapis.com container.googleapis.com
gcloud services disable translate.googleapis.com
```

Enabling an API doesn't cost anything by itself; you pay for what you then create or call. Some APIs depend on others and enable them too. Disabling an API is refused if other enabled services depend on it or it was used recently; `--force` overrides that and disables the dependent services too, so check before you switch one off. When a command fails because an API is off, the error usually names the exact service to enable.

## Is the product available where you need it?

Products, machine types and accelerators are not in every region or zone. Check before you plan:

```bash
gcloud compute regions list
gcloud compute machine-types list --filter="zone:asia-south1-a AND name~^c3"
gcloud compute accelerator-types list --filter="zone:us-central1-a"
```

Each product's documentation also has a **locations** page listing where it runs.

## Quotas and system limits

Two different ceilings apply:

| | Quotas | System limits |
|---|---|---|
| What | How much of a resource a project may use | Fixed technical maximums of a product |
| Can you raise it? | Yes, by request | No |
| Example | CPUs per region, in-use external IP addresses | Maximum size of one object or one disk |

Quotas come in two kinds:

- **Allocation quotas** count things you hold: CPUs, GPUs, IP addresses, disks. They are usually counted per project and per region (sometimes per zone or global).
- **Rate quotas** count requests over time, such as API calls per minute. Exceeding one returns HTTP 429 with `RESOURCE_EXHAUSTED`, and the client should retry with backoff.

## Reading quotas

- Console: **IAM & Admin > Quotas & system limits**. Filter by service, metric and location, and sort by usage percentage.
- `gcloud compute project-info describe` shows global Compute Engine quotas; `gcloud compute regions describe REGION` shows regional ones with their usage.
- The **Cloud Quotas API** (the `gcloud quotas` commands) lists quota information for any service and lets you file requests in code, for example `gcloud quotas info list --service=compute.googleapis.com --project=my-project`.
- Cloud Monitoring has quota metrics, so you can create an alerting policy that fires when usage passes, for example, 80% of a quota.

## Requesting an increase

From the Quotas page, select the quota, choose **Edit**, enter the new value and a short reason. With the Cloud Quotas API, you create a **quota preference** that states the value you want. Small increases are often approved quickly; large ones can take longer and may need a justification or billing history, so request them well before a launch. The **quota adjuster** can watch usage and request increases automatically when you are close to a limit.

## Worked example: getting ready for 40 VMs

You need 40 `e2-standard-4` VMs (160 vCPUs) in `us-central1`.

```bash
gcloud services enable compute.googleapis.com
gcloud compute regions describe us-central1 \
  --flatten="quotas[]" \
  --format="table(quotas.metric,quotas.limit,quotas.usage)" \
  | grep -E "METRIC|^CPUS |E2_CPUS|IN_USE_ADDRESSES"
```

If the CPU limit is below 160, file an increase for the regional CPU quota a week ahead and set an alert at 80% usage. If the VMs need external IPs, check the in-use address quota too.

## Try it

1. Run `gcloud services list --enabled` in your lab project.
2. List the zones in one region and the machine types in one zone with the commands above.
3. Open **IAM & Admin > Quotas & system limits**, filter on the Compute Engine API and find the CPU quota for your region.
4. Open the edit form for that quota to see the request fields, then cancel without submitting.
5. Nothing to clean up: these steps only read settings.

## Exam tips

- "A command fails because the service is not used in the project" means enable the API with `gcloud services enable`.
- Quotas can be raised by request; system limits can't. Plan requests ahead of launches.
- Regional CPU and IP address quotas are a common cause of scaling failures in a single region.
- Check product and machine availability per region and zone before choosing a location.

## Key terms

- **Service API**: the API of one Google Cloud product, enabled per project.
- **Allocation quota**: a cap on resources held, such as CPUs or IP addresses.
- **Rate quota**: a cap on requests over time, such as calls per minute.
- **System limit**: a fixed maximum that can't be raised.
- **Quota preference**: a request for a quota value made through the Cloud Quotas API.
