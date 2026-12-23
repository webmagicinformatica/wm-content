# Capacity planning: quotas, limits, reservations and Dynamic Workload Scheduler

A shop plans a big sale for next month. Marketing expects five times the usual traffic. On the day, the autoscaler tries to add virtual machines (VMs) and gets an error: the project has reached its CPU quota for the region. The code was fine and the autoscaler did its job. Nobody planned the capacity.

Capacity planning means making sure the resources you will need are allowed, available and tested before the demand arrives.

## Quotas and system limits

Google Cloud caps what a project can use in two different ways.

| | Quota | System limit |
|---|---|---|
| What it is | A cap on how much of a resource a project (or region) can use, or how fast it can call an API | A fixed maximum built into the service |
| Can it change? | Yes: you can request an increase | No: you design around it |
| Examples | CPUs per region, GPUs per region, API requests per minute | Maximum size of an object or a request |

Quotas come in two kinds: **allocation quotas** (how much you can hold, such as CPUs) and **rate quotas** (how often you can call, such as requests per minute).

To work with quotas:

- **View** them in the console under **IAM & Admin > Quotas & System Limits**.
- **Request an increase** from the same page: select the quota, choose to edit it, enter the new value and a short reason, and submit. Increases are reviewed and can take time, so ask well before you need them.
- **Alert** on them: quota usage is available as metrics in Cloud Monitoring, so you can create an alert policy that fires, for example, at 80% of a quota. Check the current documentation for the exact metric names.

## Forecasting

A forecast combines two inputs:

- **Organic growth** from your metrics: requests per second, CPU and memory over the last months, with the trend extended forward.
- **Planned events**: launches, sales, marketing campaigns and migrations that the metrics cannot predict.

Then add **headroom** for spikes and for losing a zone (often called N+1). Compare the result with your quotas and your autoscaling maximums, and fix the gaps now.

## Reservations

Quotas say what you are *allowed* to use. They do not guarantee that the hardware is *available* in a zone at the moment you ask. A **Compute Engine reservation** does: it holds capacity for a machine type (and GPUs, if you add them) in a specific zone, for as long as the reservation exists.

```bash
gcloud compute reservations create sale-reservation \
  --zone us-central1-a \
  --vm-count 10 \
  --machine-type n2-standard-4
```

Matching VMs then use the reserved capacity. You pay for reserved resources whether VMs use them or not, so delete a reservation when the event is over.

A **future reservation** asks for capacity starting at a future date and time, for example the week of a launch. Check the current documentation for how far ahead you can ask and for which machine types.

### Reservations and committed-use discounts

The two are often confused:

- A **reservation** guarantees **capacity**. It does not lower the price.
- A **committed-use discount (CUD)** lowers the **price** in exchange for a one- or three-year commitment. It does not guarantee capacity on its own.

You often use both: a commitment for the steady base load, with a reservation so the capacity is there. Committed-use discounts apply to reserved resources in the same way as to running VMs.

## Dynamic Workload Scheduler for GPUs and TPUs

**Dynamic Workload Scheduler** helps you obtain scarce GPUs and TPUs for jobs that need many at once. It has two modes:

- **Flex-start**: you ask for the accelerators a job needs, and the job starts as soon as all of them are available, then runs for a limited time. It suits training runs, batch inference and experiments that can wait a little.
- **Calendar mode**: you book accelerators for a fixed start time and duration, like booking a meeting room. It suits planned training runs and events with a known date.

You use it through GKE, Compute Engine and Vertex AI. Maximum durations, prices and supported accelerators change, so check the current documentation.

## Load testing before launch

A forecast is a guess until you test it. Before a launch:

1. Run a **load test** at the forecast peak plus headroom, with a tool such as Locust, k6 or JMeter, against a production-like environment.
2. Watch latency, errors and saturation, and find the **first thing that breaks**: often a quota, a maximum instance setting, a database connection limit or a slow dependency.
3. Fix it and test again.

## Worked example

For the five-times sale, the team:

1. Forecasts 5,000 requests per second at peak from last year's sale and this year's growth.
2. Load-tests 6,000 requests per second, finds that the managed instance group needs 40 VMs, and that the regional CPU quota allows only 24 of that size.
3. Requests a quota increase three weeks ahead, and creates a future reservation for the sale week in two zones.
4. Sets a quota alert at 80% and raises the autoscaler maximum to 48.
5. Deletes the reservation after the sale.

## Try it

1. Open **IAM & Admin > Quotas & System Limits** in your project.
2. Filter for **Compute Engine API** and the `us-central1` region. Find the CPUs quota and note its value and current usage.
3. Open the quota and look at the option to request an increase, but do not submit it.
4. Find one entry marked as a system limit and note why it cannot be changed.
5. Nothing was created, so there is nothing to clean up.

## Exam tips

- "Need guaranteed capacity in a zone for an event" points to a **reservation** (or a future reservation), not a committed-use discount.
- "Lower the price of steady usage" points to a **committed-use discount**, which does not reserve capacity.
- "GPUs for a training job that can wait to start" points to **Dynamic Workload Scheduler flex-start**; a fixed date points to **calendar mode**.
- A **quota** can be raised by request; a **system limit** cannot. Request increases well before launches.
- Load test before launch to find the first bottleneck.

## Key terms

- **Quota**: an adjustable cap on how much of a resource a project can use or how fast it can call an API.
- **System limit**: a fixed maximum of a service that cannot be raised.
- **Reservation**: capacity held for you in a zone, billed whether you use it or not.
- **Future reservation**: a request for capacity that starts at a later date.
- **Dynamic Workload Scheduler**: a way to obtain GPUs and TPUs in flex-start or calendar mode.
- **Headroom**: spare capacity above the forecast peak.
