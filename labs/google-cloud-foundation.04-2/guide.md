# Lab: Create an instance template and an autoscaling, self-healing managed instance group

**Goal**: turn the web server into a template, run it as a regional managed instance group (MIG) that heals itself and scales on CPU, break it on purpose to watch it recover, and roll out a new version with no downtime.

**Where and cost**: your lab project, in Cloud Shell and the console. About 30 minutes. Two to four e2-micro VMs cost a few cents an hour together. If you go straight on to the load balancer lab, keep the group but finish within a day; otherwise delete it at the end.

**Before you start**

- Continue in Cloud Shell from the previous lab. You need the `allow-iap-ssh` firewall rule and the `default-nat` Cloud NAT it created: `gcloud compute routers nats list --router=default-router --region=$REGION` should list `default-nat`.
- Reuse `startup.sh` from the previous lab (`cat startup.sh`). If it's gone, recreate it as shown there.

## Create the instance template

A template holds everything about a VM except its name, so a group can create identical copies.

```bash
gcloud compute instance-templates create web-v1 --machine-type=e2-micro \
  --image-family=debian-12 --image-project=debian-cloud --no-address \
  --tags=web,iap-ssh --service-account=app-sa@$PROJECT_ID.iam.gserviceaccount.com \
  --scopes=cloud-platform --metadata-from-file=startup-script=startup.sh
```

The output lists `web-v1` with machine type `e2-micro`. In the console it's under **Compute Engine > Instance templates**. Templates can't be edited; you create a new one for each change.

## Allow health checks and create one

1. Health check probes come from two Google ranges. Allow them to reach port 80 on the `web` tag:

   ```bash
   gcloud compute firewall-rules create allow-health-checks --network=default \
     --direction=INGRESS --action=ALLOW --rules=tcp:80 \
     --source-ranges=130.211.0.0/22,35.191.0.0/16 --target-tags=web
   ```

2. Create an HTTP health check on `/`:

   ```bash
   gcloud compute health-checks create http web-hc --port=80 --request-path=/ \
     --check-interval=10s --timeout=5s --unhealthy-threshold=3 --healthy-threshold=2
   ```

## Create the regional managed instance group

1. Create a group of 2 VMs spread across zones in `us-central1`, with autohealing. The initial delay gives the startup script time to install nginx:

   ```bash
   gcloud compute instance-groups managed create web --region=$REGION \
     --template=web-v1 --size=2 --health-check=web-hc --initial-delay=180
   gcloud compute instance-groups managed set-named-ports web --region=$REGION \
     --named-ports=http:80
   ```

2. Turn on autoscaling at 60% CPU, from 2 to 4 VMs:

   ```bash
   gcloud compute instance-groups managed set-autoscaling web --region=$REGION \
     --min-num-replicas=2 --max-num-replicas=4 --target-cpu-utilization=0.6 \
     --cool-down-period=90
   ```

3. List the VMs:

   ```bash
   gcloud compute instance-groups managed list-instances web --region=$REGION
   ```

   Two VMs named `web-xxxx` appear in different zones, with `STATUS` `RUNNING` and, after about three minutes, `HEALTH_STATE` `HEALTHY`. The console shows the same under **Compute Engine > Instance groups > web**.

## Test self-healing

1. Delete one VM by hand. Use a name and zone from the list:

   ```bash
   gcloud compute instances delete web-abcd --zone=us-central1-b --quiet
   ```

2. Run `list-instances` again every 30 seconds. The group notices the VM is missing and recreates it, usually with the same name: its `STATUS` goes from `PROVISIONING` back to `RUNNING`, and the group is back to 2 within a couple of minutes.
3. Now break the app without stopping the VM. Connect to the other VM and stop nginx:

   ```bash
   gcloud compute ssh web-efgh --zone=us-central1-c --tunnel-through-iap \
     --command="sudo systemctl stop nginx"
   ```

4. Watch `list-instances`. After about 30 seconds the VM shows `UNHEALTHY`, and the group recreates it (`CURRENT_ACTION` shows `RECREATING`). When it's back, it's `HEALTHY` again: autohealing replaced a VM that was running but not serving.

## Roll out version 2

1. Make a second script and template:

   ```bash
   sed 's/Hello from/Version 2 from/' startup.sh > startup-v2.sh
   gcloud compute instance-templates create web-v2 --machine-type=e2-micro \
     --image-family=debian-12 --image-project=debian-cloud --no-address \
     --tags=web,iap-ssh --service-account=app-sa@$PROJECT_ID.iam.gserviceaccount.com \
     --scopes=cloud-platform --metadata-from-file=startup-script=startup-v2.sh
   ```

2. Start a rolling update that never takes a VM away before its replacement is ready. A regional group needs a surge of at least the number of zones it uses:

   ```bash
   gcloud compute instance-groups managed rolling-action start-update web --region=$REGION \
     --version=template=web-v2 --max-unavailable=0 --max-surge=3
   ```

3. Watch progress:

   ```bash
   gcloud compute instance-groups managed list-instances web --region=$REGION \
     --format="table(name,zone.basename(),status,healthState[0].healthState,version.instanceTemplate.basename())"
   ```

   New VMs appear on `web-v2`, then the old ones are deleted. After a few minutes, every row shows `web-v2` and `HEALTHY`.

## Check your work

- After each test, `list-instances` showed the group back at 2 running VMs.
- Every VM in the group runs the `web-v2` template.

## Clean up

If you're going straight on to the load balancer lab, keep the `web` group, the `web-hc` health check, both templates and the firewall rules, and finish that lab within a day.

Otherwise, delete them now:

```bash
gcloud compute instance-groups managed delete web --region=$REGION --quiet
gcloud compute instance-templates delete web-v1 web-v2 --quiet
gcloud compute health-checks delete web-hc --quiet
gcloud compute firewall-rules delete allow-health-checks --quiet
```

Keep `allow-iap-ssh`, `default-router` and `default-nat` either way. Keep the lab project for the next lab; the last lab deletes it.
