# Instance templates and managed instance groups: autoscaling, autohealing and rolling updates

Your web app runs on three hand-built VMs. Traffic doubles on sale days, one VM hangs every few weeks and needs a restart at night, and every release means logging in to each VM in turn. A managed instance group fixes all three: it scales, heals and updates a group of identical VMs for you.

## Instance templates

An **instance template** is a saved blueprint for a VM: machine type, boot image, disks, network and tags, service account, labels and metadata such as a startup script. Templates are **immutable**: to change one, you create a new template (for example `web-tpl-v2`) and point the group at it. That is what makes rollouts and rollbacks clean.

Templates are global by default, or regional if you want them tied to one region.

```bash
gcloud compute instance-templates create web-tpl-v1 \
  --machine-type=e2-micro \
  --image-family=debian-12 --image-project=debian-cloud \
  --tags=web --no-address \
  --metadata-from-file=startup-script=startup.sh
```

## Managed instance groups

A **managed instance group (MIG)** creates and looks after identical VMs from a template.

- A **zonal MIG** keeps its VMs in one zone.
- A **regional MIG** spreads them across the zones of a region, so a zone outage leaves the others running. This is the usual choice for production.

A MIG can sit behind a load balancer as its backend, so users reach the group through one address.

## Autoscaling

The **autoscaler** adds and removes VMs between a minimum and a maximum you set, based on:

- **CPU utilization** (the most common), for example keep average CPU near 60%;
- **load balancing serving capacity**, such as requests per second per VM;
- **Cloud Monitoring metrics**, such as messages waiting in a queue;
- **schedules**, for known peaks such as office hours or a sale.

The **initialization period** tells the autoscaler how long a new VM needs to boot and warm up before its metrics count. **Predictive autoscaling** uses past daily and weekly patterns to add capacity before a regular peak arrives.

## Autohealing

Autoscaling handles load; **autohealing** handles broken VMs. You attach a **health check** to the group, for example an HTTP check on `/` port 80. If a VM fails it for long enough, the MIG deletes and recreates it from the template. Set an **initial delay** so new VMs aren't judged before their startup script has finished.

Health checks come from Google's probe ranges **`130.211.0.0/22`** and **`35.191.0.0/16`**. A firewall rule must allow them to reach the port, or every VM looks unhealthy and the group keeps recreating them.

## Updating a group

To release a new version, create a new template and start an update:

- **Rolling update**: replace VMs gradually. `maxSurge` is how many extra VMs may be created during the update; `maxUnavailable` is how many may be out of service at once. `maxUnavailable` of 0 keeps full capacity throughout.
- **Canary update**: run the new template on only a few VMs (a target size such as 1 VM or 10%), watch them, then roll out fully or back.
- **Rollback**: start an update back to the previous template.

For regional MIGs, fixed `maxSurge` and `maxUnavailable` values must be 0 or at least the number of zones the group uses.

## Stateful and unmanaged groups

- A **stateful MIG** keeps named disks, IP addresses or metadata for each VM across recreation, for workloads such as databases that need their own data.
- An **unmanaged instance group** simply groups VMs you created separately, for load balancing. It gives no autoscaling, autohealing or updates.

## Worked example: a self-healing, autoscaling web tier

```bash
# Health check and the firewall rule for its probes
gcloud compute health-checks create http web-hc --port=80 --request-path=/
gcloud compute firewall-rules create allow-health-checks --network=default \
  --direction=INGRESS --action=ALLOW --rules=tcp:80 \
  --source-ranges=130.211.0.0/22,35.191.0.0/16 --target-tags=web

# A regional MIG of 2 VMs with autohealing
gcloud compute instance-groups managed create web-mig --region=us-central1 \
  --template=web-tpl-v1 --size=2 --health-check=web-hc --initial-delay=120

# Autoscale on 60% CPU, 2 to 4 VMs
gcloud compute instance-groups managed set-autoscaling web-mig --region=us-central1 \
  --min-num-replicas=2 --max-num-replicas=4 --target-cpu-utilization=0.6

# Roll out version 2 with no loss of capacity
gcloud compute instance-groups managed rolling-action start-update web-mig \
  --region=us-central1 --version=template=web-tpl-v2 --max-surge=3 --max-unavailable=0
```

## Try it

1. Create a startup script that installs nginx, and an instance template from it.
2. Create the health check, the firewall rule for probe ranges and a regional MIG of 2 VMs.
3. Delete one VM by hand with `gcloud compute instances delete` and watch the MIG recreate it (`gcloud compute instance-groups managed list-instances web-mig --region=us-central1`).
4. Clean up: delete the MIG, the template, the health check and the firewall rule.

## Exam tips

- Survive a zone failure with VMs: a regional managed instance group.
- VMs that keep being recreated as unhealthy: check the firewall rule for `130.211.0.0/22` and `35.191.0.0/16`, and the initial delay.
- To change a MIG's VMs, create a new template and run a rolling or canary update; templates can't be edited.
- Scale on queue length or another custom signal with a Cloud Monitoring metric; for known peaks, use scaling schedules.

## Key terms

- **Instance template**: an immutable VM blueprint.
- **Managed instance group (MIG)**: a group of identical VMs that scales, heals and updates.
- **Autoscaler**: adds and removes VMs based on a signal and limits.
- **Autohealing**: recreating VMs that fail a health check.
- **Rolling and canary updates**: gradual replacement with a new template, all at once or on a few VMs first.
- **maxSurge / maxUnavailable**: extra VMs allowed and VMs allowed out of service during an update.
