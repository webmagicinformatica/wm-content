# Choosing compute resources: custom machine types, Spot VMs, sole-tenant nodes and reservations

Three teams ask for virtual machines in the same week. The analytics team runs a nightly batch job that can restart if interrupted. The database team runs a licensed database 24 hours a day, licensed per physical core. The research team needs dozens of GPUs for a two-week training run. Giving all three the same general-purpose, on-demand VM would waste money for two of them and fail the third. Choosing compute is matching each workload to the right machine and the right way of paying for it.

## Machine families

| Family | Good for | Examples |
|---|---|---|
| **General-purpose** | Web servers, app servers, small databases, development | E2 (cost-optimised), N2/N4, C4 and C4A on Arm (Axion), Tau T2A |
| **Compute-optimised** | High-performance computing, gaming, single-thread-heavy work | C2, C2D, H-series |
| **Memory-optimised** | Large in-memory databases such as SAP HANA | M-series |
| **Accelerator-optimised** | AI training and inference, graphics | A-series (NVIDIA GPUs), G-series |
| **Storage-optimised** | High local storage throughput | Z3 |

Series names change as new generations launch, so check the machine families page for what's current in your region.

## Predefined and custom machine types

- **Predefined** types come in fixed shapes (for example, standard, highmem and highcpu ratios).
- **Custom machine types** let you choose the number of vCPUs and the amount of memory, within the limits of the series. Use them when a workload needs an unusual ratio, so you don't pay for capacity you don't use. **Extended memory** goes beyond the usual memory-per-vCPU limit.
- **Right-sizing recommendations** from Compute Engine (part of Active Assist) suggest smaller or larger types based on real usage.

## Volatility: standard or Spot

- **Standard VMs** run until you stop them (apart from rare host events, which live migration usually hides).
- **Spot VMs** use spare capacity at a large discount (Google quotes up to 91% off; check current pricing). Compute Engine can **preempt** them at any time with a short warning, and there's no minimum or maximum runtime. Use them for fault-tolerant, stateless or batch work that can checkpoint and restart: rendering, CI runners, data processing. Don't use them for a single database or anything that must not stop.
- Managed instance groups and GKE node pools can use Spot VMs and recreate them when capacity returns.

## Sole-tenant nodes

A **sole-tenant node** is a physical server dedicated to your project. Use it when:

- licences are tied to physical cores or sockets (bring your own licence), or
- compliance requires that your VMs don't share hardware with other customers.

## Paying for steady use and securing capacity

- **Sustained use discounts** apply automatically to some machine series when a VM runs for a large part of the month.
- **Committed use discounts (CUDs)** lower the price in return for a one- or three-year commitment. **Resource-based** commitments cover specific vCPU and memory amounts in a region; **spend-based** (flexible) commitments cover an hourly spend across eligible services.
- **Reservations** guarantee capacity in a zone (on-demand reservations now, or **future reservations** for a date ahead). A reservation is about capacity; a commitment is about price. You can combine them.
- **Dynamic Workload Scheduler** helps you get scarce GPUs and TPUs: **flex-start** starts the job when capacity is available, and **calendar mode** books capacity for a fixed period.

## Worked example: three teams, three answers

- **Nightly batch job that can restart:** a managed instance group of Spot VMs, with checkpoints to Cloud Storage. Large savings, and interruptions only delay the job.
- **Licensed database, 24/7, per-core licence:** sole-tenant nodes for the licence, with a three-year committed use discount for the steady load.
- **Two-week GPU training run:** accelerator-optimised VMs with capacity booked through Dynamic Workload Scheduler calendar mode (or a future reservation), checkpointing often.

## Try it

1. In Cloud Shell, list machine types in a zone: `gcloud compute machine-types list --filter="zone:us-central1-a AND name~^e2" --limit=10`
2. Create a small Spot VM: `gcloud compute instances create spot-demo --zone=us-central1-a --machine-type=e2-small --provisioning-model=SPOT --instance-termination-action=DELETE`
3. Check it with `gcloud compute instances describe spot-demo --zone=us-central1-a --format="value(scheduling.provisioningModel)"`.
4. Compare its price with a standard VM in the pricing calculator.
5. Clean up: `gcloud compute instances delete spot-demo --zone=us-central1-a --quiet`.

## Exam tips

- Interruptible, fault-tolerant or batch work points to Spot VMs; a workload that must not stop never does.
- A per-core or per-socket licence, or "no shared hardware", points to sole-tenant nodes.
- Steady, predictable use points to committed use discounts; "make sure capacity exists" points to reservations.
- An unusual CPU-to-memory ratio points to a custom machine type.

## Key terms

- **Custom machine type:** a VM shape with the vCPUs and memory you choose.
- **Spot VM:** a deeply discounted VM that can be preempted at any time.
- **Sole-tenant node:** a physical server dedicated to your VMs.
- **Committed use discount:** a lower price for a one- or three-year commitment.
- **Reservation:** guaranteed capacity in a zone.
