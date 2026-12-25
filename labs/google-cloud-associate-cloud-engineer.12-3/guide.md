# Lab: Connect two VPC networks with VPC Network Peering and see what peering doesn't do

**Goal:** connect two teams' networks privately. You peer two VPC networks, check that VMs reach each other on internal addresses, read the routes each side imports, and learn the limits that decide when you would use Shared VPC or Network Connectivity Center instead.

**Where and cost:** your `ace-lab` project, in Cloud Shell. About 25 minutes. Peering itself has no charge; two `e2-micro` VMs for under an hour cost a few cents. Traffic between zones in the same region is billed at a small rate, and a few pings round to zero. Delete everything at the end.

**Before you start:** watch the lesson "Connecting networks: VPC Network Peering, Shared VPC, Cloud VPN and Cloud Interconnect". Continue in the project from the first lab, with the Compute Engine API enabled. In real life the two networks are often in different projects; peering works the same way.

## Step 1: Create two networks with a VM each

```bash
export REGION=us-central1
export ZONE=us-central1-a
for N in team-a team-b; do
  gcloud compute networks create $N-vpc --subnet-mode=custom
done
gcloud compute networks subnets create team-a-sub --network=team-a-vpc --region=$REGION --range=10.40.0.0/24
gcloud compute networks subnets create team-b-sub --network=team-b-vpc --region=$REGION --range=10.50.0.0/24
for N in team-a team-b; do
  gcloud compute firewall-rules create $N-allow-iap-ssh --network=$N-vpc --allow=tcp:22 --source-ranges=35.235.240.0/20
  gcloud compute firewall-rules create $N-allow-icmp --network=$N-vpc --allow=icmp --source-ranges=10.40.0.0/24,10.50.0.0/24
  gcloud compute instances create $N-vm --zone=$ZONE --machine-type=e2-micro \
    --subnet=$N-sub --no-address --image-family=debian-12 --image-project=debian-cloud
done
export B_IP=$(gcloud compute instances describe team-b-vm --zone=$ZONE --format="value(networkInterfaces[0].networkIP)")
echo $B_IP
```

The last line prints an address in `10.50.0.0/24`. The subnet ranges must not overlap, or peering is refused.

## Step 2: Try before peering

```bash
gcloud compute ssh team-a-vm --zone=$ZONE --tunnel-through-iap --command="ping -c 3 -W 2 $B_IP"
```

Accept the SSH key prompt the first time. All packets are lost: the networks are separate.

## Step 3: Peer the networks in both directions

A peering only becomes active when both sides create it.

```bash
gcloud compute networks peerings create a-to-b --network=team-a-vpc --peer-network=team-b-vpc
gcloud compute networks peerings list --network=team-a-vpc
```

The state is `INACTIVE`: team B hasn't agreed yet. Create the other side:

```bash
gcloud compute networks peerings create b-to-a --network=team-b-vpc --peer-network=team-a-vpc
gcloud compute networks peerings list --network=team-a-vpc
```

The state is now `ACTIVE`. When the networks are in other projects, add `--peer-project=PROJECT_ID`.

**UI alternative:** **VPC network > VPC network peering > Create connection**, once on each side.

## Step 4: Test and read the routes

```bash
gcloud compute ssh team-a-vm --zone=$ZONE --tunnel-through-iap --command="ping -c 3 -W 2 $B_IP"
gcloud compute networks peerings list-routes a-to-b --network=team-a-vpc \
  --region=$REGION --direction=INCOMING
```

The pings succeed. The route list shows `10.50.0.0/24` imported from the peer. Subnet routes are exchanged automatically; custom routes, such as routes to an on-premises network, are exchanged only if you turn on `--export-custom-routes` and `--import-custom-routes`.

The firewall rules in each network still apply: peering connects the routes, not the security. Team B's `allow-icmp` rule is what let the ping in.

## Step 5: Know the limits

Write these down for your notes, with the alternative for each:

- **Peering isn't transitive.** If team B also peers with team C, team A can't reach team C through B. For many networks, use Network Connectivity Center or Shared VPC.
- **Each network stays administered by its own team.** If one central team should own the network and others only deploy into it, use Shared VPC.
- **Ranges can't overlap**, now or later. Plan IP ranges across the organization before you peer.

## Check your work

- `gcloud compute networks peerings list` shows both peerings `ACTIVE`.
- `team-a-vm` pings `team-b-vm` on its internal address.
- The incoming route list on `a-to-b` includes `10.50.0.0/24`.

## Clean up

```bash
gcloud compute instances delete team-a-vm team-b-vm --zone=$ZONE --quiet
gcloud compute networks peerings delete a-to-b --network=team-a-vpc --quiet
gcloud compute networks peerings delete b-to-a --network=team-b-vpc --quiet
for N in team-a team-b; do
  gcloud compute firewall-rules delete $N-allow-iap-ssh $N-allow-icmp --quiet
  gcloud compute networks subnets delete $N-sub --region=$REGION --quiet
  gcloud compute networks delete $N-vpc --quiet
done
```

## Troubleshooting

- **The peering stays `INACTIVE`.** The other side's peering is missing or points at the wrong network. List both sides and check `--peer-network`.
- **`overlaps with` when you create the peering.** A subnet range in one network overlaps the other. Use the ranges shown here.
- **The ping still fails after peering.** Check the firewall rule on team B's network allows ICMP from `10.40.0.0/24`.
