# Compute savings: committed-use and sustained-use discounts, Spot VMs and network tiers

You run the same four VMs all day, every day, and a nightly batch job that could restart without harm. Both are billed at the on-demand price. That is the most expensive way to pay for either of them. Google Cloud gives you several ways to pay less for the same compute, and each fits a different kind of workload.

## The price ladder

For one VM, the options run roughly from most to least expensive:

1. **On-demand**: no commitment, pay per second while it runs.
2. **Sustained-use discounts**: automatic, for some machine families, when a VM runs for a large part of the month.
3. **Committed-use discounts** for 1 year, then for 3 years: a bigger discount in exchange for a commitment.
4. **Spot VMs**: the deepest discount, but Compute Engine can stop them at any time.

The actual percentages depend on machine type and region and change over time. Check the current pricing page rather than memorising numbers.

## Sustained-use discounts

**Sustained-use discounts (SUDs)** apply automatically. The longer a VM runs in a billing month, the lower its effective price. You sign nothing and change nothing.

They apply only to certain machine families, for example N1 and N2. Others, such as E2, don't receive them, because their base price is already lower. Check the documentation for the current list.

## Committed-use discounts

**Committed-use discounts (CUDs)** trade flexibility for price. You commit for 1 or 3 years, and you pay for the commitment every month whether you use it or not. There are two kinds:

| | Resource-based | Spend-based (flexible) |
|---|---|---|
| You commit to | An amount of vCPU, memory, GPUs or local SSD | A minimum amount of spend per hour |
| Scope | One region and one machine series | Wider: can span machine families, regions and some services such as GKE and Cloud Run |
| Best for | A stable, predictable fleet | Usage that moves between families, regions or services |

Usage covered by a resource-based commitment does not also get sustained-use discounts. Commit to your **baseline**, the usage you are sure of, never to your peak. Autoscaled bursts above the baseline are billed on demand.

## Spot VMs

**Spot VMs** use spare Compute Engine capacity at a deep discount. In exchange, Compute Engine can **preempt** (stop) them at any time when it needs the capacity back, with about 30 seconds' notice. They have no maximum run time, but they have no availability guarantee and don't receive sustained-use or committed-use discounts.

Good fits are fault-tolerant, restartable work:

- batch and data processing jobs that checkpoint their progress
- CI/CD build runners
- stateless web or worker instances in a managed instance group, alongside regular VMs

Poor fits are single databases, long jobs that can't resume, and anything stateful with only one copy.

```bash
gcloud compute instances create batch-worker \
  --zone=us-central1-a --machine-type=e2-standard-4 \
  --provisioning-model=SPOT \
  --instance-termination-action=DELETE
```

On GKE, add `--spot` when you create a node pool, and let only tolerant workloads schedule there.

## Network service tiers and egress

Network traffic is often a large, hidden part of the bill. You pay for data leaving Google Cloud to the internet and for data moving between regions. Incoming data is free.

- **Premium Tier** (the default): traffic travels on Google's own global network and enters or leaves it close to the user. It gives the best performance and is needed for global load balancing.
- **Standard Tier**: traffic travels over the public internet and enters or leaves near your region. Egress costs less, performance is lower, and it works only with regional resources.

Choose Standard for regional services where cost matters more than latency, such as a batch job sending results to one office. Keep Premium for users around the world. To cut egress further, keep chatty services in the same region and put a CDN in front of static content.

## Planning infrastructure cost

1. **Forecast** from billing data and monitoring: the steady baseline, the daily pattern and planned events.
2. **Commit** to the baseline with CUDs, and grow commitments as the baseline grows.
3. **Reserve** capacity in a zone when you must be sure it is there, for example for a launch. A **reservation** is billed whether you use it or not, so combine it with a commitment for the discount.
4. **Review** commitment use regularly, for example in the FinOps hub, so unused commitments are noticed.

## Worked comparison

| | Steady web service | Nightly batch job |
|---|---|---|
| Pattern | Four VMs, all day, for years | Three hours a night, can restart |
| Pricing | 3-year CUD for the baseline; on demand for bursts | Spot VMs that checkpoint progress |
| Network | Premium Tier for users worldwide | Standard Tier, results go to one region |
| Risk to manage | Over-committing if traffic falls | Preemption: retry and resume |

## Try it

Open **Billing > Reports** for your lab project, set **Group by** to **SKU**, and look for any lines with "Commitment", "Sustained use" or "Spot" in their names. A small lab project probably shows none. Nothing is created, so there is nothing to clean up.

## Exam tips

- "Steady, predictable usage for years" points to **committed-use discounts**; "no commitment, automatic" points to **sustained-use discounts**.
- "Fault-tolerant, can be interrupted, lowest cost" points to **Spot VMs**. A database or a job that can't resume is the wrong fit.
- "Lower egress cost for a regional workload, latency less important" points to **Standard Tier**.
- Commit to the baseline, not the peak. Reservations guarantee capacity; they don't discount it by themselves.

## Key terms

- **Sustained-use discount**: an automatic discount for VMs that run most of the month, on some machine families.
- **Committed-use discount**: a discount for committing to resources or spend for 1 or 3 years.
- **Spot VM**: a discounted VM that Compute Engine can preempt at any time.
- **Preemption**: Compute Engine stopping a Spot VM to reclaim capacity.
- **Network service tier**: Premium (Google's global network) or Standard (public internet, regional).
- **Reservation**: zonal capacity held for you and billed whether used or not.
