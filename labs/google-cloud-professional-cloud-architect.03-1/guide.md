# Lab: A regional managed instance group with autohealing and autoscaling

**Goal:** build a web tier that survives a zone failure: an instance template, a health check, and a regional managed instance group across three zones with autohealing and autoscaling.

**Where and cost:** your `pca-lab` project, in Cloud Shell. About 35 minutes. Two e2-small VMs cost a few cents an hour; finish the clean-up step the same day.

**Before you start:** use the project and region (`us-central1`) from the first lab. Compute Engine API is enabled.

## Create the template and firewall rule

1. In Cloud Shell, create an instance template. The startup script installs nginx and writes the VM's name and zone to the home page:

   ```bash
   gcloud compute instance-templates create web-tmpl \
     --machine-type=e2-small \
     --image-family=debian-12 --image-project=debian-cloud \
     --tags=web \
     --metadata=startup-script='#! /bin/bash
   apt-get update && apt-get install -y nginx
   NAME=$(curl -s -H "Metadata-Flavor: Google" http://metadata.google.internal/computeMetadata/v1/instance/name)
   ZONE=$(curl -s -H "Metadata-Flavor: Google" http://metadata.google.internal/computeMetadata/v1/instance/zone | cut -d/ -f4)
   echo "Hello from $NAME in $ZONE" > /var/www/html/index.html'
   ```

2. Allow Google's health checkers to reach port 80 on VMs tagged `web`:

   ```bash
   gcloud compute firewall-rules create allow-health-checks \
     --network=default --direction=INGRESS --action=ALLOW \
     --rules=tcp:80 --source-ranges=35.191.0.0/16,130.211.0.0/22 \
     --target-tags=web
   ```

## Create the health check and the group

3. Create an HTTP health check:

   ```bash
   gcloud compute health-checks create http web-hc \
     --port=80 --request-path=/ --check-interval=10s \
     --healthy-threshold=2 --unhealthy-threshold=3
   ```

4. Create a regional managed instance group across three zones, using the health check for autohealing:

   ```bash
   gcloud compute instance-groups managed create web-mig \
     --region=us-central1 \
     --zones=us-central1-a,us-central1-b,us-central1-c \
     --template=web-tmpl --size=2 \
     --health-check=web-hc --initial-delay=120
   ```

5. Turn on autoscaling at 60% CPU, between 2 and 4 VMs:

   ```bash
   gcloud compute instance-groups managed set-autoscaling web-mig \
     --region=us-central1 \
     --min-num-replicas=2 --max-num-replicas=4 \
     --target-cpu-utilization=0.6
   ```

   In the console, **Compute Engine > Instance groups > web-mig** shows the same settings on the **Details** tab.

## Watch it work

6. List the instances and note their zones:

   ```bash
   gcloud compute instance-groups managed list-instances web-mig --region=us-central1
   ```

   After a minute or two you'll see two VMs with status `RUNNING`, in different zones.
7. Delete one VM by hand (use a name from the list):

   ```bash
   gcloud compute instances delete VM_NAME --zone=VM_ZONE --quiet
   ```

   Run the `list-instances` command again every 30 seconds. The group notices it's below its target size and creates a replacement VM.
8. In the Google Cloud pricing calculator, add a Compute Engine instance with e2-small in `us-central1`, then switch **Provisioning model** to **Spot**. Note how much cheaper it is, and why it suits only fault-tolerant work: Spot VMs can be stopped at any time.

## Check your work

- `list-instances` shows two `RUNNING` VMs in different zones.
- A VM you deleted was recreated automatically.

## Clean up

Delete everything you created, in this order:

```bash
gcloud compute instance-groups managed delete web-mig --region=us-central1 --quiet
gcloud compute instance-templates delete web-tmpl --quiet
gcloud compute health-checks delete web-hc --quiet
gcloud compute firewall-rules delete allow-health-checks --quiet
```

Run `gcloud compute instances list` to confirm no VMs remain.
