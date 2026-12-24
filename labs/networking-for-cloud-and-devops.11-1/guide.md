# Lab (optional, Google Cloud): A custom VPC, firewall rules and a Connectivity Test in Cloud Shell

**Goal:** build a custom-mode VPC network with subnets in two regions, add tag-based firewall rules, turn on Private Google Access, and let a Connectivity Test explain whether a database path is allowed.

**Where and cost:** Google Cloud Shell in your own Google Cloud project. About 30 minutes. VPC networks, subnets, routes and firewall rules have no charge, and the lab creates no VM, Cloud NAT or external IP address. Connectivity Tests belong to Network Intelligence Center; check its current pricing page before you run tests often. The project needs a billing account linked to enable the Compute Engine API (a free trial account works).

**Before you start:** sign in to the Google Cloud console and select a project where you have the Owner or Compute Network Admin role. A new project for the lab makes clean-up easy.

## Open Cloud Shell and create the network

1. Click **Activate Cloud Shell** (the terminal icon in the console's top bar). Set your project and enable the two APIs:

```bash
gcloud config set project PROJECT_ID
gcloud services enable compute.googleapis.com networkmanagement.googleapis.com
```

Replace `PROJECT_ID` with your project's ID (shown in the project picker). Enabling the APIs can take a minute and prints `Operation ... finished successfully`.

2. Create a custom-mode network and one subnet in each of two regions:

```bash
gcloud compute networks create netlab --subnet-mode=custom
gcloud compute networks subnets create netlab-us --network=netlab \
  --region=us-central1 --range=10.70.1.0/24
gcloud compute networks subnets create netlab-eu --network=netlab \
  --region=europe-west1 --range=10.70.2.0/24
```

The network is **global**; each subnet is **regional**. Custom mode means no subnets are created for you. The first command also prints a reminder that the network has no firewall rules yet and suggests some; you add your own next.

## Add the firewall rules

1. Create three ingress rules:

```bash
gcloud compute firewall-rules create netlab-allow-https --network=netlab \
  --direction=INGRESS --action=ALLOW --rules=tcp:443 \
  --source-ranges=0.0.0.0/0 --target-tags=web
gcloud compute firewall-rules create netlab-allow-db --network=netlab \
  --direction=INGRESS --action=ALLOW --rules=tcp:5432 \
  --source-tags=web --target-tags=db
gcloud compute firewall-rules create netlab-allow-iap-ssh --network=netlab \
  --direction=INGRESS --action=ALLOW --rules=tcp:22 \
  --source-ranges=35.235.240.0/20
```

- `netlab-allow-https` applies only to VMs with the network tag `web`.
- `netlab-allow-db` lets VMs tagged `web` reach VMs tagged `db` on 5432. Source tags match the VM's internal address, not an address range you have to maintain.
- `netlab-allow-iap-ssh` allows SSH only from the range Identity-Aware Proxy uses for TCP forwarding, so you never open port 22 to the internet. It has no target, so it applies to every VM in the network.

## List the rules and the implied ones

1. List the network's rules with their priorities:

```bash
gcloud compute firewall-rules list --filter="network=netlab" --sort-by=priority \
  --format="table(name, direction, priority, sourceRanges.list():label=SRC_RANGES, sourceTags.list():label=SRC_TAGS, targetTags.list():label=TARGET_TAGS, allowed[].map().firewall_rule().list():label=ALLOW)"
```

Three rows, all `INGRESS` at priority `1000` (the default), with `tcp:443`, `tcp:5432` and `tcp:22`. In the console: **VPC network > Firewall** shows the same list, filtered by network.

2. Write down the rules you can't see. Every VPC network has two **implied rules** at priority 65535: **deny all ingress** and **allow all egress**. So any inbound traffic your three rules don't allow is dropped, and all outbound traffic is allowed until you add an egress deny rule.

## Private Google Access and routes

1. Turn on Private Google Access for the US subnet and check it:

```bash
gcloud compute networks subnets update netlab-us --region=us-central1 --enable-private-ip-google-access
gcloud compute networks subnets describe netlab-us --region=us-central1 --format="get(privateIpGoogleAccess)"
```

It prints `True`. VMs in `netlab-us` without an external IP can now reach Google APIs and services, such as Cloud Storage, through Google's network.

2. Read the routes the network created:

```bash
gcloud compute routes list --filter="network=netlab"
```

You see a subnet route for `10.70.1.0/24` and one for `10.70.2.0/24`, with the network as the next hop: VMs in the two regions reach each other directly, with no extra configuration. You also see a `0.0.0.0/0` route with next hop `default-internet-gateway`, created with the network. Private Google Access uses that route to reach Google APIs; without an external IP or Cloud NAT, it doesn't give a VM general internet access.

## Run a Connectivity Test

1. Test the path from an address in the US subnet to one in the EU subnet on port 5432. A configuration analysis needs no VM:

```bash
PROJECT=$(gcloud config get-value project)
gcloud network-management connectivity-tests create netlab-us-to-eu-5432 \
  --source-ip-address=10.70.1.10 \
  --source-network=projects/$PROJECT/global/networks/netlab \
  --destination-ip-address=10.70.2.20 \
  --destination-network=projects/$PROJECT/global/networks/netlab \
  --destination-port=5432 --protocol=TCP
```

The command waits until the analysis finishes.

2. Read the result:

```bash
gcloud network-management connectivity-tests describe netlab-us-to-eu-5432 \
  --format="yaml(reachabilityDetails.result, reachabilityDetails.traces)"
```

Read the `result` and then the `steps` of the trace, in order. Each step has a `state` (for example the start of the packet, a route being applied, a firewall rule being checked) and details such as the route or firewall rule it matched. Note in your notes:

- Which route carried the packet from `10.70.1.0/24` to `10.70.2.0/24` (the subnet route).
- Which firewall rule decided the outcome. These two addresses belong to no VM, so no VM has the tags `web` or `db`. Your tag-based rule can't match, and the analysis reaches the implied deny ingress rule. With a VM tagged `db` at the destination and one tagged `web` at the source, `netlab-allow-db` would allow the same path.
- If the result says the destination doesn't belong to a known resource, that is part of the answer: a configuration analysis between bare IP addresses can only evaluate what the network itself knows.

3. Open the same test in the console: **Network Intelligence > Connectivity Tests**, select `netlab-us-to-eu-5432`, and click **View** in the result column. The trace is drawn as a path with each hop's verdict.

## Check your work

- `gcloud compute firewall-rules list --filter=network=netlab` shows your three rules.
- `gcloud compute routes list` shows the subnet routes for both regions.
- You can explain, from the Connectivity Test trace, which rule allows or blocks the path on port 5432.

## Clean up

Delete everything in reverse order. Each command asks for no confirmation because of `--quiet`.

```bash
gcloud network-management connectivity-tests delete netlab-us-to-eu-5432 --quiet
gcloud compute firewall-rules delete netlab-allow-https netlab-allow-db netlab-allow-iap-ssh --quiet
gcloud compute networks subnets delete netlab-us --region=us-central1 --quiet
gcloud compute networks subnets delete netlab-eu --region=europe-west1 --quiet
gcloud compute networks delete netlab --quiet
```

Deleting the network also deletes its default route. Check with `gcloud compute networks list`: `netlab` is no longer listed. If you made a project just for this lab, you can shut it down instead: **IAM & Admin > Settings > Shut down**.
