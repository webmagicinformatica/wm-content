# Lab: Launch a VM with OS Login, connect through IAP and snapshot its disk

**Goal:** create a private VM that you reach through Identity-Aware Proxy with OS Login, protect its disk with a snapshot schedule, and build a custom image.

**Where and cost:** your `ace-lab` project, in Cloud Shell and the console. About 25 minutes. An `e2-small` VM, a 10 GB disk, one snapshot and one image cost a few cents an hour while they exist; free trial credit covers this.

**Before you start:** use the project and defaults from the first lab (region `us-central1`, zone `us-central1-a`). Your account has the Owner role, which includes the IAP and OS Login permissions.

## Allow SSH from IAP only

1. Create a firewall rule for IAP's address range:

   ```bash
   gcloud compute firewall-rules create allow-iap-ssh \
     --network=default --direction=INGRESS --action=ALLOW \
     --rules=tcp:22 --source-ranges=35.235.240.0/20 --target-tags=iap-ssh
   ```

   In the console you'll find it under **VPC network > Firewall**.

## Create the VM

2. Create a VM with no external IP and OS Login turned on:

   ```bash
   gcloud compute instances create ace-vm1 \
     --zone=us-central1-a --machine-type=e2-small \
     --image-family=debian-12 --image-project=debian-cloud \
     --boot-disk-size=10GB --boot-disk-type=pd-balanced \
     --no-address --tags=iap-ssh --metadata=enable-oslogin=TRUE
   ```

   In the console, the same settings are under **Compute Engine > VM instances > Create instance**: **Networking > External IPv4 address: None**, **Network tags: iap-ssh**, and **Advanced > Metadata** with key `enable-oslogin`, value `TRUE`.

## Connect through IAP

3. Connect:

   ```bash
   gcloud compute ssh ace-vm1 --zone=us-central1-a --tunnel-through-iap
   ```

   Accept the key generation if asked. Once connected, run `whoami`. The user name is your OS Login name, based on your email address (for example `ana_example_com`). Type `exit` to leave.

## Snapshots

4. Create a daily snapshot schedule that keeps snapshots for 3 days, and attach it to the boot disk (the disk has the VM's name):

   ```bash
   gcloud compute resource-policies create snapshot-schedule ace-daily \
     --region=us-central1 --daily-schedule --start-time=02:00 \
     --max-retention-days=3 --on-source-disk-delete=apply-retention-policy

   gcloud compute disks add-resource-policies ace-vm1 \
     --zone=us-central1-a --resource-policies=ace-daily
   ```

5. Take a manual snapshot now:

   ```bash
   gcloud compute snapshots create ace-vm1-snap1 \
     --source-disk=ace-vm1 --source-disk-zone=us-central1-a
   ```

## Build a custom image

6. Stop the VM so the disk is consistent, create an image in the family `ace-web`, then start it again:

   ```bash
   gcloud compute instances stop ace-vm1 --zone=us-central1-a
   gcloud compute images create ace-web-v1 --family=ace-web \
     --source-disk=ace-vm1 --source-disk-zone=us-central1-a
   gcloud compute instances start ace-vm1 --zone=us-central1-a
   ```

## List what you made

7. Run:

   ```bash
   gcloud compute instances list
   gcloud compute snapshots list
   gcloud compute images list --no-standard-images
   ```

   You should see `ace-vm1` with no external IP, `ace-vm1-snap1`, and `ace-web-v1` in family `ace-web`.

## Check your work

- SSH through IAP works although the VM has no external IP.
- `gcloud compute disks describe ace-vm1 --zone=us-central1-a` lists `ace-daily` under `resourcePolicies`.
- One snapshot and one image in the family `ace-web` are listed.

## Clean up

If you continue with the next section soon, stop `ace-vm1` and keep the rest until then:

```bash
gcloud compute instances stop ace-vm1 --zone=us-central1-a
```

Otherwise delete everything now; detach the schedule before deleting it:

```bash
gcloud compute instances delete ace-vm1 --zone=us-central1-a --quiet
gcloud compute snapshots delete ace-vm1-snap1 --quiet
gcloud compute snapshots list --filter="sourceDisk~ace-vm1"
gcloud compute images delete ace-web-v1 --quiet
gcloud compute resource-policies delete ace-daily --region=us-central1 --quiet
gcloud compute firewall-rules delete allow-iap-ssh --quiet
```

If the list shows snapshots that the schedule made (`ace-vm1-...`), delete each with `gcloud compute snapshots delete NAME --quiet`; they would otherwise keep costing a little until their retention ends.

Deleting the VM also deletes its boot disk, which removes the schedule attachment. Keep `allow-iap-ssh` if you plan more IAP labs on the default network.
