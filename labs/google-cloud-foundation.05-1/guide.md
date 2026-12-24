# Lab: Build a custom VPC with private VMs, Cloud NAT and firewall rules

**Goal**: build a custom-mode VPC with subnets in two regions, connect private VMs across regions over internal IPs, control traffic with firewall rules, give one VM outbound internet through Cloud NAT, and expand a subnet.

**Where and cost**: your lab project, in Cloud Shell and the console. About 30 minutes. Two e2-micro VMs and a Cloud NAT gateway cost a few cents for the lab, plus a tiny amount for traffic between regions. Everything is deleted at the end.

**Before you start**

- Continue in Cloud Shell with your lab project and check `echo $PROJECT_ID`.
- This lab builds a new network, `lab-vpc`, next to the `default` network. Nothing from the earlier labs is needed.

## Create the network and subnets

1. Create a custom-mode network, so you choose every range:

   ```bash
   gcloud compute networks create lab-vpc --subnet-mode=custom
   ```

2. Add a subnet in each region, with Private Google Access on:

   ```bash
   gcloud compute networks subnets create web-subnet --network=lab-vpc \
     --region=us-central1 --range=10.10.1.0/24 --enable-private-ip-google-access
   gcloud compute networks subnets create app-subnet --network=lab-vpc \
     --region=europe-west1 --range=10.20.1.0/24 --enable-private-ip-google-access
   ```

3. In the console, **VPC network > VPC networks > lab-vpc** shows **Subnet creation mode: Custom** and both subnets on the **Subnets** tab. The **Routes** tab lists a subnet route for each range and a default route to the internet gateway.

## Add firewall rules

A new network allows nothing in until you add rules.

```bash
gcloud compute firewall-rules create lab-allow-iap-ssh --network=lab-vpc \
  --direction=INGRESS --action=ALLOW --rules=tcp:22 \
  --source-ranges=35.235.240.0/20 --target-tags=iap-ssh

gcloud compute firewall-rules create lab-allow-app-8080 --network=lab-vpc \
  --direction=INGRESS --action=ALLOW --rules=tcp:8080 \
  --source-ranges=10.10.1.0/24 --target-tags=app

gcloud compute firewall-rules create lab-allow-icmp --network=lab-vpc \
  --direction=INGRESS --action=ALLOW --rules=icmp --source-ranges=10.0.0.0/8
```

The second rule means only machines in `web-subnet` can reach port 8080, and only on VMs tagged `app`.

## Create the two private VMs

1. The app VM runs a tiny web server on port 8080, using Python, which Debian already includes, so it needs no downloads:

   ```bash
   gcloud compute instances create app-vm --zone=europe-west1-b --machine-type=e2-micro \
     --subnet=app-subnet --no-address --tags=app,iap-ssh \
     --image-family=debian-12 --image-project=debian-cloud \
     --metadata=startup-script='mkdir -p /srv && echo "app-vm in europe-west1" > /srv/index.html && systemd-run --unit=app python3 -m http.server 8080 --directory /srv'
   ```

2. The web VM, in the US:

   ```bash
   gcloud compute instances create web-vm --zone=us-central1-a --machine-type=e2-micro \
     --subnet=web-subnet --no-address --tags=iap-ssh \
     --image-family=debian-12 --image-project=debian-cloud
   ```

   Both show an internal IP from their subnet and no external IP.

## Talk across regions over internal IPs

1. Connect to the web VM:

   ```bash
   gcloud compute ssh web-vm --zone=us-central1-a --tunnel-through-iap
   ```

2. Reach the app VM by its internal DNS name. Replace `gcf-lab-ab` with your project ID:

   ```bash
   ping -c 3 app-vm.europe-west1-b.c.gcf-lab-ab.internal
   curl http://app-vm.europe-west1-b.c.gcf-lab-ab.internal:8080
   ```

   The ping shows replies from a `10.20.1.x` address, about 100 ms away, and curl prints `app-vm in europe-west1`. One global VPC carried the traffic between regions with no VPN. Type `exit`.

## Prove the app VM has no internet, then add Cloud NAT

1. Try to update packages on the app VM, with a 30-second limit:

   ```bash
   gcloud compute ssh app-vm --zone=europe-west1-b --tunnel-through-iap \
     --command="sudo timeout 30 apt-get update"
   ```

   It stops after 30 seconds with errors connecting to `deb.debian.org`: a VM without an external IP has no route to the internet. Private Google Access only covers Google APIs.
2. Add a Cloud Router and Cloud NAT in the app VM's region:

   ```bash
   gcloud compute routers create lab-router --network=lab-vpc --region=europe-west1
   gcloud compute routers nats create lab-nat --router=lab-router --region=europe-west1 \
     --auto-allocate-nat-external-ips --nat-all-subnet-ip-ranges
   ```

3. After a minute, connect again and repeat:

   ```bash
   gcloud compute ssh app-vm --zone=europe-west1-b --tunnel-through-iap \
     --command="sudo timeout 60 apt-get update"
   ```

   This time it fetches the package lists and ends with `Reading package lists... Done`. The VM still has no external IP, and nothing on the internet can start a connection to it.

## Expand a subnet

```bash
gcloud compute networks subnets expand-ip-range web-subnet --region=us-central1 --prefix-length=23
gcloud compute networks subnets describe web-subnet --region=us-central1 --format="value(ipCidrRange)"
```

Confirm when asked. The second command prints `10.10.0.0/23`: the range doubled without touching the running VM. You can't shrink it back.

## Check your work

- From `web-vm`, curl reached `app-vm` on port 8080 across regions over internal IPs.
- `apt-get update` on `app-vm` failed before Cloud NAT and succeeded after it.
- `web-subnet` shows `10.10.0.0/23`.

## Clean up

Delete everything in this order, because a network can't be deleted while anything uses it:

```bash
gcloud compute instances delete web-vm --zone=us-central1-a --quiet
gcloud compute instances delete app-vm --zone=europe-west1-b --quiet
gcloud compute routers nats delete lab-nat --router=lab-router --region=europe-west1 --quiet
gcloud compute routers delete lab-router --region=europe-west1 --quiet
gcloud compute firewall-rules delete lab-allow-iap-ssh lab-allow-app-8080 lab-allow-icmp --quiet
gcloud compute networks subnets delete web-subnet --region=us-central1 --quiet
gcloud compute networks subnets delete app-subnet --region=europe-west1 --quiet
gcloud compute networks delete lab-vpc --quiet
```

Keep the lab project for the next lab; the last lab deletes it.
