# Private and outbound access: static IPs, Cloud NAT, Private Google Access and Cloud DNS

A security review says "no VM may have a public IP". The next morning, package updates fail, the app can't write to Cloud Storage, and the payment provider rejects calls because it allows only known addresses. Four features fix all of this without giving any VM a public address.

## Static and ephemeral IP addresses

- An **ephemeral** external IP is assigned when a VM starts and can change when it stops or is recreated.
- A **static** external IP is **reserved** in your project and stays until you release it. Reserve one for anything people or partners must reach at a fixed address, such as a load balancer's front end.
- Static addresses are **regional** (for VMs and regional load balancers) or **global** (for global external load balancers).
- You can also reserve **static internal IPs** inside a subnet, for example for a database VM other systems point at.
- External IPv4 addresses are billed by the hour while in use, ephemeral or static, and a reserved address you aren't using is billed too, so release ones you no longer need.

```bash
gcloud compute addresses create web-ip --region=us-central1
gcloud compute addresses create lb-ip --global
gcloud compute addresses list
```

## Cloud NAT: outbound internet without public IPs

**Cloud NAT** lets VMs (and GKE nodes, and serverless services using Direct VPC egress) with only internal IPs make **outbound** connections to the internet, for updates and external APIs. It doesn't allow unsolicited **inbound** connections.

- Cloud NAT is a managed, software-defined service, configured on a **Cloud Router** in one region. It isn't a VM or appliance, so there's no single point of failure to manage.
- You choose which subnets use it.
- NAT IPs can be **automatically allocated**, or **manually** chosen static addresses. Use manual static IPs when a partner must allowlist your outbound address.
- Turn on **NAT logging** to troubleshoot dropped connections and port exhaustion.

```bash
gcloud compute routers create nat-router --network=shop-vpc --region=us-central1
gcloud compute routers nats create shop-nat --router=nat-router --region=us-central1 \
  --auto-allocate-nat-external-ips --nat-all-subnet-ip-ranges --enable-logging
```

## Private Google Access

**Private Google Access** is a setting on a **subnet**. With it on, VMs that have only internal IPs can reach Google APIs and services, such as Cloud Storage, BigQuery and Artifact Registry, without Cloud NAT and without a public IP. It's off by default on custom subnets.

```bash
gcloud compute networks subnets update web-us --region=us-central1 \
  --enable-private-ip-google-access
```

For stricter set-ups, **Private Service Connect** gives Google APIs, or a producer's service, an internal IP endpoint inside your VPC. **Private services access** is the older peering-based way to give managed services such as Cloud SQL private IPs.

## Cloud DNS

**Cloud DNS** is Google Cloud's managed, highly available DNS service.

- **Public zones** serve records to the internet for domains you own, such as `shop.example.com` pointing to your load balancer's static IP.
- **Private zones** are visible only to the VPC networks you choose, for internal names such as `db.internal.shop`.
- **Forwarding zones** send queries for some names to other DNS servers, such as on-premises ones; **inbound server policies** let on-premises systems query Cloud DNS.
- **DNS peering** lets one VPC use another VPC's private zones.
- **DNSSEC** can be turned on for public zones to protect against spoofed answers.

```bash
gcloud dns managed-zones create internal --dns-name=internal.shop. \
  --visibility=private --networks=shop-vpc --description="Internal names"
gcloud dns record-sets create db.internal.shop. --zone=internal \
  --type=A --ttl=300 --rrdatas=10.10.1.10
```

## Putting it together

A private web tier: VMs with internal IPs only, behind a load balancer that has a **global static IP** and a **Cloud DNS public record**; **Cloud NAT** with a manual static IP for calls to the payment provider; **Private Google Access** on for Cloud Storage; a **private zone** so the app finds the database by name.

## Try it

1. Reserve a regional static external IP and list it.
2. Create a Cloud Router and Cloud NAT for a test subnet.
3. Create a VM with no external IP and run `curl -I https://example.com` through IAP SSH; it works through NAT.
4. Clean up: delete the VM, the NAT and router, and release the address.

## Exam tips

- Cloud NAT is outbound only and lives on a Cloud Router per region.
- Private Google Access is per subnet, and only for Google APIs; it doesn't give general internet access.
- Use a manual static NAT IP when a third party must allowlist you.
- Private zones are visible only to chosen VPC networks; forwarding zones reach on-premises DNS.

## Key terms

- **Static IP**: a reserved address that stays until released.
- **Cloud NAT**: managed outbound NAT for resources without public IPs.
- **Cloud Router**: the regional control plane used by Cloud NAT and BGP.
- **Private Google Access**: lets internal-only VMs reach Google APIs.
- **Cloud DNS**: managed public and private DNS.
