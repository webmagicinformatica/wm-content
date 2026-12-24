# Lab: Build an autoscaled managed instance group from an instance template

**Goal:** run a web tier as a regional managed instance group that autoheals, autoscales and rolls out a new template with Spot VMs.

**Where and cost:** your `ace-lab` project, in Cloud Shell. About 25 minutes. Two to four `e2-small` VMs with external IPs cost a few cents an hour; delete everything at the end.

**Before you start:** use the project and defaults from the first lab. Replace `us-central1` if you chose another region.

## Template, firewall and health check

1. Create a startup script and an instance template:

   ```bash
   cat > startup.sh <<'SCRIPT'
   #!/bin/bash
   apt-get update && apt-get install -y nginx
   echo "Hello from $(hostname)" > /var/www/html/index.html
   SCRIPT

   gcloud compute instance-templates create ace-web-tpl \
     --machine-type=e2-small --image-family=debian-12 \
     --image-project=debian-cloud --tags=http-server \
     --metadata-from-file=startup-script=startup.sh
   ```

2. Allow HTTP to the tag, including from Google's health checkers, and create a health check:

   ```bash
   gcloud compute firewall-rules create allow-http-web \
     --network=default --allow=tcp:80 --target-tags=http-server \
     --source-ranges=0.0.0.0/0

   gcloud compute health-checks create http ace-hc --port=80
   ```

   The open source range is for this short lab only; in production, limit it to your load balancer and the health check ranges.

## Create the group

3. Create a regional group with autohealing, then add autoscaling:

   ```bash
   gcloud compute instance-groups managed create ace-web-mig \
     --region=us-central1 --template=ace-web-tpl --size=2 \
     --health-check=ace-hc --initial-delay=120

   gcloud compute instance-groups managed set-autoscaling ace-web-mig \
     --region=us-central1 --min-num-replicas=2 --max-num-replicas=4 \
     --target-cpu-utilization=0.6
   ```

   In the console, the group is under **Compute Engine > Instance groups**, with **Autoscaling** and **Autohealing** on its details page.

## Test the group

4. List the VMs, then fetch a page through an external IP:

   ```bash
   gcloud compute instance-groups managed list-instances ace-web-mig --region=us-central1
   gcloud compute instances list --filter="name~ace-web-mig" \
     --format="table(name,zone.basename(),networkInterfaces[0].accessConfigs[0].natIP)"
   curl http://EXTERNAL_IP
   ```

   After the startup script finishes (a minute or two), curl prints `Hello from ace-web-mig-xxxx`.

## Watch autohealing

5. Delete one VM by hand (use the name and zone from the list):

   ```bash
   gcloud compute instances delete VM_NAME --zone=VM_ZONE --quiet
   gcloud compute instance-groups managed list-instances ace-web-mig --region=us-central1
   ```

   Within a minute or two, the group shows a new VM with the action `CREATING`, then `NONE` and status `RUNNING`.

## Roll out a Spot template

6. Create a second template with Spot VMs, and roll it out:

   ```bash
   gcloud compute instance-templates create ace-web-spot-tpl \
     --machine-type=e2-small --image-family=debian-12 \
     --image-project=debian-cloud --tags=http-server \
     --metadata-from-file=startup-script=startup.sh \
     --provisioning-model=SPOT --instance-termination-action=STOP

   gcloud compute instance-groups managed rolling-action start-update ace-web-mig \
     --region=us-central1 --version=template=ace-web-spot-tpl \
     --max-surge=3 --max-unavailable=0
   ```

   Regional groups need a surge of at least the number of zones they use, so `--max-surge=3` keeps the update within the rules. Watch the VMs being replaced with `list-instances`.

## Check your work

- The group keeps two healthy VMs and recreated the one you deleted.
- After the update, `gcloud compute instance-groups managed describe ace-web-mig --region=us-central1` shows `ace-web-spot-tpl` as the instance template.

## Clean up

Delete the group first, then everything it used:

```bash
gcloud compute instance-groups managed delete ace-web-mig --region=us-central1 --quiet
gcloud compute instance-templates delete ace-web-tpl ace-web-spot-tpl --quiet
gcloud compute health-checks delete ace-hc --quiet
gcloud compute firewall-rules delete allow-http-web --quiet
```

If you kept `ace-vm1`, its snapshot, the `ace-web` image and the `ace-daily` schedule from the previous lab, delete them now with the commands in that lab's clean-up.
