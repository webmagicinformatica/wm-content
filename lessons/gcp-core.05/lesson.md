# How Google Cloud pricing works: free tier, discounts, the pricing calculator, quotas and limits

Two teams build the same small web app. One pays almost nothing; the other gets a surprise bill for a load balancer left running, data sent between regions and a static IP nobody used. A week later the second team's launch fails anyway, because they hit a CPU quota. Knowing how pricing and quotas work avoids both.

## Pay for what you use

Google Cloud charges by use: per second of a running VM (with a one-minute minimum), per GB of data stored per month, per request, or per amount of data a query scans. Prices differ by region, so the same VM can cost a little more or less elsewhere. Every product has a pricing page; check it rather than relying on old numbers.

Two kinds of free use help you learn:

- **Free Trial**: new customers usually get promotional credits for a limited time. Check the current free trial page for the amount and duration.
- **Free tier**: some products include a small amount of use every month at no charge, for example one small `e2-micro` VM in some US regions, a few GB of Cloud Storage, a number of Cloud Run requests and some BigQuery queries. The limits change, so check the free tier page before you rely on them.

## Discounts for Compute Engine

| Discount | How you get it | Good for |
|---|---|---|
| Sustained use discounts | Automatic, the longer a VM runs in a month, on some older machine series such as N1 and N2 | Steady VMs on those series |
| Committed use discounts (CUDs) | You commit for 1 or 3 years: to an amount of vCPUs and memory in a region (resource-based), or to an hourly spend across services (spend-based, also called flexible) | Predictable, long-running workloads |
| Spot VMs | Choose the Spot provisioning model | Batch and fault-tolerant work that can be stopped at any time |

Newer machine series such as E2, N4 and C4 don't receive sustained use discounts, so committed use discounts are the main way to save on them. Spot VMs are much cheaper but Google can reclaim them at any moment.

## Costs people forget

- **Network egress**: data leaving a region, going to another region or to the internet costs money. Data coming in is usually free.
- **Idle resources**: a reserved static external IP address that is not in use, stopped VMs' disks, old snapshots and images.
- **Always-on services**: load balancer forwarding rules, Cloud NAT gateways, GKE cluster fees and database instances charge while they exist, even with no traffic.
- **Logs and metrics**: high log volumes beyond the free allotment.

## The Pricing Calculator

The **Google Cloud Pricing Calculator** builds an estimate from the products you plan to use. Add a Compute Engine VM, choose region, machine type, hours and discount, add a Cloud Run service or a Cloud SQL instance, and the calculator totals the monthly cost. You can share the estimate as a link or export it. Use it to compare regions, machine types and discount options before you build.

## Quotas and system limits

A **quota** is a cap on how much of a resource a project can use. Quotas protect you from runaway costs and mistakes, and protect other customers from one project using too much.

- **Allocation quotas** limit how much you can have, for example the number of CPUs in a region or of external IP addresses.
- **Rate quotas** limit how often you can call an API, for example requests per minute.
- **System limits** are fixed by the design of a product and can't be raised.

When you hit a quota, a create request fails with an error such as `QUOTA_EXCEEDED`, or an API call returns HTTP 429. View quotas in the console at **IAM & Admin > Quotas & system limits**, filter by service and region, select a quota and click **Edit quota** to request an increase. Increases are reviewed, so request them before a launch, not during it.

## Worked example: checking regional CPU quota

```bash
gcloud compute regions describe us-central1 \
  --flatten="quotas[]" \
  --format="table(quotas.metric,quotas.limit,quotas.usage)"
```

Find the `CPUS` row in the table. It shows the CPU quota for the region, its limit and how much you use. If a planned managed instance group of 20 VMs with 4 vCPUs each needs 80 CPUs and the limit is lower, request an increase first.

## Try it

1. Open the Pricing Calculator and estimate one `e2-medium` VM running all month in `us-central1`.
2. Change it to a Spot VM, then to a 1-year committed use discount, and compare the three totals.
3. In Cloud Shell, run the `gcloud compute regions describe` command above for your region.
4. Open **IAM & Admin > Quotas & system limits** and find the same CPU quota.
5. Nothing was created, so there is nothing to clean up.

## Exam tips

- Steady, predictable usage: committed use discounts. Interruptible batch work: Spot VMs. Sustained use discounts are automatic and only on some machine series.
- A failed create with a quota error means request a quota increase (or use another region), not a different role.
- Egress between regions and to the internet is charged; ingress is usually free.
- Use the Pricing Calculator to estimate and compare before building.

## Key terms

- **Free tier**: a monthly amount of some products at no charge.
- **Sustained use discount**: an automatic discount for VMs that run much of the month, on some series.
- **Committed use discount**: a discount for committing to resources or spend for 1 or 3 years.
- **Spot VM**: a much cheaper VM that Google can stop at any time.
- **Quota**: a per-project cap on resource amounts or API rates, which you can ask to raise.
- **System limit**: a fixed limit that can't be raised.
