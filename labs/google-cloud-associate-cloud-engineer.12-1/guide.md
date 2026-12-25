# Lab: Build a custom VPC with a firewall policy, Cloud NAT and a growing subnet

**Goal:** build a private network from scratch, control it with a Cloud NGFW network firewall policy, give it outbound internet with Cloud NAT, expand a subnet and test connectivity.

**Where and cost:** your `ace-lab` project, in Cloud Shell and the console. About 30 minutes. One `e2-micro` VM and a Cloud NAT gateway cost a few cents an hour; Connectivity Tests are free within a monthly allowance. Delete everything at the end.

**Before you start:** use the project, region `us-central1` and zone `us-central1-a` from the first lab.

## Create the network

1. Create a custom mode VPC and a subnet with Private Google Access:

   ```bash
   gcloud compute networks create ace-vpc --subnet-mode=custom
   gcloud compute networks subnets create ace-sub --network=ace-vpc \
     --region=us-central1 --range=10.10.0.0/24 --enable-private-ip-google-access
   ```

## Add a firewall policy

2. Create a global network firewall policy with two rules, and associate it with the network:

   ```bash
   gcloud compute network-firewall-policies create ace-fw --global

   gcloud compute network-firewall-policies rules create 1000 \
     --firewall-policy=ace-fw --global-firewall-policy \
     --direction=INGRESS --action=allow --layer4-configs=tcp:22 \
     --src-ip-ranges=35.235.240.0/20

   gcloud compute network-firewall-policies rules create 1100 \
     --firewall-policy=ace-fw --global-firewall-policy \
     --direction=EGRESS --action=deny --layer4-configs=tcp:25 \
     --dest-ip-ranges=0.0.0.0/0

   gcloud compute network-firewall-policies associations create \
     --firewall-policy=ace-fw --network=ace-vpc --global-firewall-policy
   ```

   In the console, the policy is under **Network Security > Firewall policies**.

## Create a private VM

3. Create a VM with no external IP and connect through IAP:

   ```bash
   gcloud compute instances create ace-net-vm --zone=us-central1-a \
     --machine-type=e2-micro --subnet=ace-sub --no-address \
     --image-family=debian-12 --image-project=debian-cloud
   gcloud compute ssh ace-net-vm --zone=us-central1-a --tunnel-through-iap
   ```

## Add Cloud NAT

4. On the VM, try to reach a website:

   ```bash
   curl -I --max-time 10 https://www.debian.org
   ```

   It times out: the VM has no external IP and no NAT. Type `exit`.
5. In Cloud Shell, add a Cloud Router and a NAT gateway:

   ```bash
   gcloud compute routers create ace-router --network=ace-vpc --region=us-central1
   gcloud compute routers nats create ace-nat --router=ace-router \
     --region=us-central1 --auto-allocate-nat-external-ips \
     --nat-all-subnet-ip-ranges
   ```

6. Connect again and repeat the `curl`. After a minute it returns `HTTP/2 200`.

## Expand the subnet and reserve an address

7. Expand the subnet and reserve an internal address in the new range:

   ```bash
   gcloud compute networks subnets expand-ip-range ace-sub \
     --region=us-central1 --prefix-length=22
   gcloud compute addresses create ace-internal-ip --region=us-central1 \
     --subnet=ace-sub --addresses=10.10.1.10
   gcloud compute addresses list
   ```

   The subnet now shows `10.10.0.0/22`, and `ace-internal-ip` is listed as `INTERNAL` and `RESERVED`.

## Run a Connectivity Test

8. In the console, go to **Network Intelligence > Connectivity Tests > Create connectivity test**.
   - Name: `ace-test`. Protocol: `tcp`.
   - Source: **VM instance** `ace-net-vm`.
   - Destination: **IP address** `8.8.8.8`, port `443`.
   - Select **Create**. The result shows the path through Cloud NAT and **Reachable**.

## Check your work

- The VM reached the internet only after Cloud NAT was added.
- The subnet shows `10.10.0.0/22`, and the reserved internal address is listed.

## Clean up

Delete in this order, because each item depends on the next:

```bash
gcloud compute instances delete ace-net-vm --zone=us-central1-a --quiet
gcloud network-management connectivity-tests delete ace-test --quiet
gcloud compute routers nats delete ace-nat --router=ace-router --region=us-central1 --quiet
gcloud compute routers delete ace-router --region=us-central1 --quiet
gcloud compute addresses delete ace-internal-ip --region=us-central1 --quiet
gcloud compute network-firewall-policies associations delete \
  --firewall-policy=ace-fw --name=network-ace-vpc --global-firewall-policy
gcloud compute network-firewall-policies delete ace-fw --global --quiet
gcloud compute networks subnets delete ace-sub --region=us-central1 --quiet
gcloud compute networks delete ace-vpc --quiet
```

If the association name differs, find it with `gcloud compute network-firewall-policies describe ace-fw --global`.
