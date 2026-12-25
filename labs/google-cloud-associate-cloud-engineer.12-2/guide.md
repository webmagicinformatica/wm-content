# Lab: Reach Google APIs from a private VM with Private Google Access, and name it with a Cloud DNS private zone

**Goal:** give VMs with no external address what they need without opening them to the internet. You show that a private VM can't reach Cloud Storage, turn on Private Google Access on its subnet so it can, then create a Cloud DNS private zone so other VMs find it by name.

**Where and cost:** your `ace-lab` project, in Cloud Shell. About 30 minutes. One `e2-micro` VM, an empty-ish bucket and a private DNS zone for under an hour cost a few cents. Delete everything at the end.

**Before you start:** watch the lesson "Private and outbound access: static IPs, Cloud NAT, Private Google Access and Cloud DNS". Continue in the project from the first lab, with the Compute Engine API enabled. This lab builds its own small network, separate from the custom VPC lab.

## Step 1: Build a private network and VM

```bash
export PROJECT_ID=$(gcloud config get-value project)
export REGION=us-central1
export ZONE=us-central1-a
gcloud services enable dns.googleapis.com
gcloud compute networks create pga-vpc --subnet-mode=custom
gcloud compute networks subnets create pga-sub --network=pga-vpc --region=$REGION \
  --range=10.30.0.0/24 --no-enable-private-ip-google-access
gcloud compute firewall-rules create pga-allow-iap-ssh --network=pga-vpc \
  --allow=tcp:22 --source-ranges=35.235.240.0/20
```

Create a service account for the VM that can read one bucket, and the bucket:

```bash
gcloud iam service-accounts create pga-vm --display-name="Private VM"
export VM_SA=pga-vm@${PROJECT_ID}.iam.gserviceaccount.com
export BUCKET=${PROJECT_ID}-pga
gcloud storage buckets create gs://$BUCKET --location=$REGION --uniform-bucket-level-access
echo "reached privately" > hello.txt && gcloud storage cp hello.txt gs://$BUCKET/
gcloud storage buckets add-iam-policy-binding gs://$BUCKET \
  --member="serviceAccount:${VM_SA}" --role=roles/storage.objectViewer
gcloud compute instances create app-1 --zone=$ZONE --machine-type=e2-micro \
  --subnet=pga-sub --no-address --image-family=debian-12 --image-project=debian-cloud \
  --service-account=$VM_SA --scopes=cloud-platform
```

The last command lists `app-1` with an internal IP in `10.30.0.0/24` and no external IP.

## Step 2: Show that the VM can't reach Cloud Storage

Wait a minute for the VM to boot, then:

```bash
gcloud compute ssh app-1 --zone=$ZONE --tunnel-through-iap \
  --command="timeout 20 gcloud storage cat gs://$BUCKET/hello.txt || echo 'NO ACCESS'"
```

Accept the SSH key prompt the first time. After about 20 seconds the command prints `NO ACCESS`. The VM has no external address, no Cloud NAT, and no Private Google Access, so it has no route to Google APIs at all. IAM isn't the problem: the network is.

## Step 3: Turn on Private Google Access

```bash
gcloud compute networks subnets update pga-sub --region=$REGION --enable-private-ip-google-access
gcloud compute networks subnets describe pga-sub --region=$REGION --format="value(privateIpGoogleAccess)"
```

The second command prints `True`. Try again:

```bash
gcloud compute ssh app-1 --zone=$ZONE --tunnel-through-iap \
  --command="timeout 20 gcloud storage cat gs://$BUCKET/hello.txt || echo 'NO ACCESS'"
```

It prints `reached privately`. Traffic to Google APIs now leaves the subnet over Google's network, while the VM still can't reach the rest of the internet. Check that:

```bash
gcloud compute ssh app-1 --zone=$ZONE --tunnel-through-iap \
  --command="timeout 10 curl -sI https://www.debian.org || echo 'NO INTERNET'"
```

It prints `NO INTERNET`. For general outbound access you would add Cloud NAT, as in the previous lab.

## Step 4: Name the VM with a private DNS zone

1. Create a private zone that only `pga-vpc` can see:

   ```bash
   gcloud dns managed-zones create corp-internal --dns-name="corp.internal." \
     --description="Private names for pga-vpc" --visibility=private --networks=pga-vpc
   ```

2. Add an A record for the VM:

   ```bash
   export APP_IP=$(gcloud compute instances describe app-1 --zone=$ZONE --format="value(networkInterfaces[0].networkIP)")
   gcloud dns record-sets create app.corp.internal. --zone=corp-internal --type=A --ttl=300 --rrdatas=$APP_IP
   gcloud dns record-sets list --zone=corp-internal
   ```

   The list shows the zone's `NS` and `SOA` records and your `A` record.

3. Resolve the name from inside the network:

   ```bash
   gcloud compute ssh app-1 --zone=$ZONE --tunnel-through-iap --command="getent hosts app.corp.internal"
   ```

   It prints the VM's internal address and `app.corp.internal`. From Cloud Shell, outside the network, the same name doesn't resolve: `getent hosts app.corp.internal` prints nothing.

Write down for your notes the difference between a private zone (names for your VPC networks), a public zone (names on the internet) and Compute Engine's automatic internal DNS (`app-1.us-central1-a.c.PROJECT_ID.internal`).

## Check your work

- Before Private Google Access, the VM printed `NO ACCESS`; after, it read the file.
- The VM still had no general internet access.
- `app.corp.internal` resolves from the VM to its internal address.

## Clean up

```bash
gcloud dns record-sets delete app.corp.internal. --zone=corp-internal --type=A
gcloud dns managed-zones delete corp-internal
gcloud compute instances delete app-1 --zone=$ZONE --quiet
gcloud storage rm -r gs://$BUCKET
gcloud iam service-accounts delete $VM_SA --quiet
gcloud compute firewall-rules delete pga-allow-iap-ssh --quiet
gcloud compute networks subnets delete pga-sub --region=$REGION --quiet
gcloud compute networks delete pga-vpc --quiet
rm -f hello.txt
```

A zone can only be deleted when it holds just its `NS` and `SOA` records, so delete the `A` record first.

## Troubleshooting

- **SSH fails with `failed to connect to backend`.** The VM is still booting, or the IAP firewall rule is missing. Wait a minute and check `gcloud compute firewall-rules list --filter=network:pga-vpc`.
- **`gcloud: command not found` on the VM.** Use a Google Debian image (`debian-12` from `debian-cloud`), which includes the Google Cloud CLI.
- **The read still fails after Private Google Access is on.** Wait a minute, and check that the VM's service account has **Storage Object Viewer** on the bucket.
