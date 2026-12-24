# Lab: Build a web server VM with a startup script, connect through IAP and take a snapshot

**Goal**: build a private web server that configures itself at boot, connect to it through Identity-Aware Proxy (IAP) without any external IP, add and mount a data disk, and back that disk up with a snapshot you restore from.

**Where and cost**: your lab project, in Cloud Shell and the console. About 30 minutes. The e2-micro VM, three small disks and a snapshot cost a few cents for the time the lab takes. Cloud NAT, which lets the private VM download nginx, has a small hourly charge; you keep it for the next labs and the networking lab tells you when to delete it.

**Before you start**

- Continue in Cloud Shell with your lab project, and check `echo $PROJECT_ID $REGION $ZONE`.
- You need `app-sa` from the previous lab: `gcloud iam service-accounts list` should show it.
- Enable the APIs this lab uses:

  ```bash
  gcloud services enable compute.googleapis.com iap.googleapis.com
  ```

## Open SSH to IAP only

1. Create a firewall rule that lets only IAP's address range reach port 22, and only on VMs tagged `iap-ssh`:

   ```bash
   gcloud compute firewall-rules create allow-iap-ssh --network=default \
     --direction=INGRESS --action=ALLOW --rules=tcp:22 \
     --source-ranges=35.235.240.0/20 --target-tags=iap-ssh
   ```

2. In the console, **VPC network > Firewall** lists `allow-iap-ssh` with the filter `IP ranges: 35.235.240.0/20` and the target tag.

## Give private VMs a way out

A VM with no external IP can't reach the internet to install packages. Cloud NAT gives it outbound access only; you'll learn it in detail in the networking section.

```bash
gcloud compute routers create default-router --network=default --region=$REGION
gcloud compute routers nats create default-nat --router=default-router --region=$REGION \
  --auto-allocate-nat-external-ips --nat-all-subnet-ip-ranges
```

Each command ends with `Created`. The NAT takes a minute to be ready.

## Create the web server VM

1. Write the startup script:

   ```bash
   cat > startup.sh <<'SCRIPT'
   apt-get update
   apt-get install -y nginx
   echo "<h1>Hello from $(hostname)</h1>" > /var/www/html/index.html
   SCRIPT
   ```

2. Create the VM with no external IP, the `iap-ssh` tag, `app-sa` as its identity and the script as metadata:

   ```bash
   gcloud compute instances create web-vm --zone=$ZONE --machine-type=e2-micro \
     --image-family=debian-12 --image-project=debian-cloud --no-address \
     --tags=iap-ssh --service-account=app-sa@$PROJECT_ID.iam.gserviceaccount.com \
     --scopes=cloud-platform --metadata-from-file=startup-script=startup.sh
   ```

   The output shows `web-vm` with an internal IP and an empty `EXTERNAL_IP` column.
3. In the console, **Compute Engine > VM instances** shows `web-vm`. Its **SSH** button also works, because the console uses IAP when a VM has no external IP.

## Connect through IAP and check the server

1. Wait about a minute for the startup script, then connect:

   ```bash
   gcloud compute ssh web-vm --zone=$ZONE --tunnel-through-iap
   ```

   gcloud opens the connection through IAP. You land in a shell on `web-vm`.
2. Read the startup script's output:

   ```bash
   sudo journalctl -u google-startup-scripts.service --no-pager | tail -20
   ```

   You'll see apt installing nginx and a final line saying the script finished with exit status 0.
3. Test the page:

   ```bash
   curl localhost
   ```

   It prints `<h1>Hello from web-vm</h1>`. Stay connected.

## Add a data disk

1. In a second Cloud Shell tab (the **+** at the top of Cloud Shell), create a 10 GB balanced disk and attach it:

   ```bash
   gcloud compute disks create data-disk --size=10GB --type=pd-balanced --zone=$ZONE
   gcloud compute instances attach-disk web-vm --disk=data-disk --device-name=data --zone=$ZONE
   ```

2. Back on the VM, format it, mount it and write a file:

   ```bash
   sudo mkfs.ext4 -m 0 -E lazy_itable_init=0,lazy_journal_init=0,discard /dev/disk/by-id/google-data
   sudo mkdir -p /mnt/data
   sudo mount -o discard,defaults /dev/disk/by-id/google-data /mnt/data
   echo "Saved before the snapshot" | sudo tee /mnt/data/note.txt
   sync
   ```

   `df -h /mnt/data` shows a disk of about 10 GB.

## Snapshot the disk and restore from it

1. In the second tab, take the snapshot:

   ```bash
   gcloud compute snapshots create data-snap --source-disk=data-disk --source-disk-zone=$ZONE
   gcloud compute snapshots list
   ```

   `data-snap` is listed with status `READY` after a minute. Snapshots are stored across regions by default, so they survive a zone outage.
2. Create a new disk from it and attach it read-only:

   ```bash
   gcloud compute disks create data-copy --source-snapshot=data-snap --zone=$ZONE
   gcloud compute instances attach-disk web-vm --disk=data-copy --device-name=copy --mode=ro --zone=$ZONE
   ```

3. On the VM, mount the copy and read the file:

   ```bash
   sudo mkdir -p /mnt/copy
   sudo mount -o ro,noload /dev/disk/by-id/google-copy /mnt/copy
   cat /mnt/copy/note.txt
   ```

   It prints `Saved before the snapshot`. Type `exit` to leave the VM.

## Check your work

- `curl localhost` on the VM returned the page with the VM's name.
- The IAP SSH session worked with no external IP on the VM.
- `gcloud compute snapshots list` lists `data-snap`.

## Clean up

Delete the VM, both data disks and the snapshot:

```bash
gcloud compute instances delete web-vm --zone=$ZONE --quiet
gcloud compute disks delete data-disk data-copy --zone=$ZONE --quiet
gcloud compute snapshots delete data-snap --quiet
```

Keep the `allow-iap-ssh` firewall rule, the `default-router` and `default-nat` for the next lab. Keep the lab project for the next lab; the last lab deletes it.
