# Lab: Connect two networks with HA VPN and dynamic routing

**Goal:** build the hybrid connection pattern you design for on-premises sites, using a second VPC network to play the "data centre". You create two custom VPC networks, an HA VPN gateway and a Cloud Router in each, two tunnels with BGP sessions, and test that a VM in one network reaches a VM in the other over private addresses. Then you take one tunnel down and see traffic keep flowing over the other.

**Where and cost:** your `pca-lab` project, in Cloud Shell. About 45 minutes. Each HA VPN tunnel costs about US$0.05 an hour and this lab uses four, plus two `e2-micro` VMs, so an hour costs well under a dollar. Delete everything at the end: tunnels keep charging while they exist.

**Before you start:** watch the lesson "Hybrid and multicloud connectivity: Cloud Interconnect, HA VPN, Cross-Cloud Interconnect and Network Connectivity Center". Continue in the project from the first lab, with the Compute Engine API enabled. Both networks are in `us-central1`.

## Step 1: Create two networks and a test VM in each

1. Set variables:

   ```bash
   export REGION=us-central1
   export ZONE=us-central1-a
   ```

2. Create the "cloud" network `vpc-a` and the "on-premises" network `vpc-b`, each with one subnet that doesn't overlap the other:

   ```bash
   gcloud compute networks create vpc-a --subnet-mode=custom --bgp-routing-mode=global
   gcloud compute networks subnets create subnet-a --network=vpc-a --region=$REGION --range=10.10.0.0/24
   gcloud compute networks create vpc-b --subnet-mode=custom --bgp-routing-mode=global
   gcloud compute networks subnets create subnet-b --network=vpc-b --region=$REGION --range=10.20.0.0/24
   ```

3. Allow ping between the two ranges, and SSH through Identity-Aware Proxy (its range is `35.235.240.0/20`):

   ```bash
   for N in a b; do
     gcloud compute firewall-rules create vpc-$N-allow-internal --network=vpc-$N \
       --allow=icmp --source-ranges=10.10.0.0/24,10.20.0.0/24
     gcloud compute firewall-rules create vpc-$N-allow-iap-ssh --network=vpc-$N \
       --allow=tcp:22 --source-ranges=35.235.240.0/20
   done
   ```

4. Create one VM in each subnet, with no external address:

   ```bash
   gcloud compute instances create vm-a --zone=$ZONE --machine-type=e2-micro \
     --subnet=subnet-a --no-address --image-family=debian-12 --image-project=debian-cloud
   gcloud compute instances create vm-b --zone=$ZONE --machine-type=e2-micro \
     --subnet=subnet-b --no-address --image-family=debian-12 --image-project=debian-cloud
   export VM_B_IP=$(gcloud compute instances describe vm-b --zone=$ZONE --format="value(networkInterfaces[0].networkIP)")
   echo $VM_B_IP
   ```

   The last line prints an address in `10.20.0.0/24`.

5. Try to reach `vm-b` from `vm-a` before the VPN exists:

   ```bash
   gcloud compute ssh vm-a --zone=$ZONE --tunnel-through-iap --command="ping -c 3 -W 2 $VM_B_IP"
   ```

   Accept the SSH key prompt the first time. All three pings are lost: the networks aren't connected.

## Step 2: Create the gateways and Cloud Routers

Each side gets an HA VPN gateway, which has two interfaces with two external addresses, and a Cloud Router with its own private ASN for BGP.

```bash
gcloud compute vpn-gateways create gw-a --network=vpc-a --region=$REGION
gcloud compute vpn-gateways create gw-b --network=vpc-b --region=$REGION
gcloud compute routers create router-a --network=vpc-a --region=$REGION --asn=65001
gcloud compute routers create router-b --network=vpc-b --region=$REGION --asn=65002
```

Each command prints `Created`. Look at the gateways' two interfaces:

```bash
gcloud compute vpn-gateways describe gw-a --region=$REGION --format="yaml(vpnInterfaces)"
```

You see interface `0` and `1`, each with an IP address.

## Step 3: Create two tunnels in each direction

1. Generate a shared secret for this lab only. Don't reuse it anywhere:

   ```bash
   export VPN_SECRET=$(openssl rand -base64 24)
   ```

2. Create the tunnels. Interface 0 of `gw-a` pairs with interface 0 of `gw-b`, and interface 1 with interface 1:

   ```bash
   for I in 0 1; do
     gcloud compute vpn-tunnels create tunnel-a$I --region=$REGION \
       --vpn-gateway=gw-a --interface=$I --peer-gcp-gateway=gw-b \
       --router=router-a --ike-version=2 --shared-secret="$VPN_SECRET"
     gcloud compute vpn-tunnels create tunnel-b$I --region=$REGION \
       --vpn-gateway=gw-b --interface=$I --peer-gcp-gateway=gw-a \
       --router=router-b --ike-version=2 --shared-secret="$VPN_SECRET"
   done
   ```

   Four tunnels are created.

## Step 4: Add BGP sessions

Each tunnel gets a router interface with a link-local address and a BGP peer on the other side's address.

```bash
for I in 0 1; do
  gcloud compute routers add-interface router-a --region=$REGION \
    --interface-name=if-a$I --vpn-tunnel=tunnel-a$I --ip-address=169.254.$I.1 --mask-length=30
  gcloud compute routers add-bgp-peer router-a --region=$REGION \
    --peer-name=peer-a$I --interface=if-a$I --peer-ip-address=169.254.$I.2 --peer-asn=65002
  gcloud compute routers add-interface router-b --region=$REGION \
    --interface-name=if-b$I --vpn-tunnel=tunnel-b$I --ip-address=169.254.$I.2 --mask-length=30
  gcloud compute routers add-bgp-peer router-b --region=$REGION \
    --peer-name=peer-b$I --interface=if-b$I --peer-ip-address=169.254.$I.1 --peer-asn=65001
done
```

Wait two or three minutes, then check the tunnels and the BGP sessions:

```bash
gcloud compute vpn-tunnels list --format="table(name,status,detailedStatus)"
gcloud compute routers get-status router-a --region=$REGION \
  --format="yaml(result.bgpPeerStatus[].name,result.bgpPeerStatus[].status,result.bestRoutes[].destRange)"
```

All four tunnels show `ESTABLISHED`. Both peers of `router-a` show `UP`, and its best routes include `10.20.0.0/24`, learnt from `router-b` over BGP. You didn't write a single static route.

**UI alternative:** **Network Connectivity > VPN** lists the gateways and tunnels with their status, and **Cloud Routers > router-a** shows the BGP sessions.

## Step 5: Test, then fail one tunnel

1. Ping again:

   ```bash
   gcloud compute ssh vm-a --zone=$ZONE --tunnel-through-iap --command="ping -c 3 -W 2 $VM_B_IP"
   ```

   All three pings succeed, over private addresses through the VPN.

2. Simulate a failure of tunnel 0 by turning off its BGP session on both routers, then ping again:

   ```bash
   gcloud compute routers update-bgp-peer router-a --region=$REGION --peer-name=peer-a0 --no-enabled
   gcloud compute routers update-bgp-peer router-b --region=$REGION --peer-name=peer-b0 --no-enabled
   sleep 60
   gcloud compute ssh vm-a --zone=$ZONE --tunnel-through-iap --command="ping -c 3 -W 2 $VM_B_IP"
   ```

   The pings still succeed. The routes learnt over tunnel 0 were withdrawn, and traffic uses tunnel 1. `gcloud compute routers get-status router-a --region=$REGION` now shows `peer-a0` as `DOWN` and `peer-a1` as `UP`. This is why HA VPN gives a 99.99% SLA only with two tunnels: a single tunnel is a single point of failure.

3. Write down for your notes when you would choose Dedicated or Partner Interconnect instead (higher bandwidth, lower and steadier latency, no internet path) and Cross-Cloud Interconnect (another cloud provider).

## Check your work

- `vm-a` couldn't ping `vm-b` before the VPN, and could after.
- `router-a` learnt `10.20.0.0/24` over BGP.
- Pings kept working with the BGP session on tunnel 0 turned off.

## Clean up

Delete in this order: tunnels, then routers (with their interfaces and BGP sessions), then gateways, then networks.

```bash
gcloud compute instances delete vm-a vm-b --zone=$ZONE --quiet
gcloud compute vpn-tunnels delete tunnel-a0 tunnel-a1 tunnel-b0 tunnel-b1 --region=$REGION --quiet
gcloud compute routers delete router-a router-b --region=$REGION --quiet
gcloud compute vpn-gateways delete gw-a gw-b --region=$REGION --quiet
for N in a b; do
  gcloud compute firewall-rules delete vpc-$N-allow-internal vpc-$N-allow-iap-ssh --quiet
  gcloud compute networks subnets delete subnet-$N --region=$REGION --quiet
  gcloud compute networks delete vpc-$N --quiet
done
unset VPN_SECRET
```

Check that `gcloud compute vpn-tunnels list` prints `Listed 0 items.`

## Troubleshooting

- **Tunnels stay `FIRST_HANDSHAKE` or `NO_INCOMING_PACKETS`.** Both sides must use the same shared secret. If you opened a new Cloud Shell tab, `VPN_SECRET` is empty: delete the tunnels and create them again in one tab.
- **BGP peers show `DOWN`.** Check the link-local addresses: each side's `--ip-address` must be the other side's `--peer-ip-address`, in the same `/30`.
- **SSH fails with `failed to connect to backend`.** The IAP firewall rule is missing on that network, or the VM is still booting. Wait a minute and try again.
- **`The resource ... is already being used` on clean-up.** Delete the tunnels before the gateways, and the VMs and subnets before the networks.
