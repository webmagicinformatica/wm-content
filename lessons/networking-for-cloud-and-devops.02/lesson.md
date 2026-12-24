# Capstone and next steps: a network design you can defend

Imagine a design review. You show a diagram of a small production network, and a senior engineer asks: "Why is this subnet private? What happens to the reply? Who can reach the database, and how do you know?" A design you can defend is one where you can answer every question like that in a sentence. This capstone brings together everything you have built so far into one such design.

A good network design is like a building plan an inspector signs off: every door, corridor and fire exit has a reason you can explain.

## The capstone brief

A two-tier web app runs in one cloud network:

- **Public subnets** hold only the **load balancer**, which ends **TLS** with an automatically renewed certificate.
- **Private app subnets** hold the app servers. They have no public addresses.
- **Private database subnets** hold the database, reachable only from the app tier.
- The app reaches the internet for updates and external APIs **outbound only, through NAT**.
- A **private DNS** zone gives internal names such as `db.internal.example.com`.
- A **site-to-site VPN** joins the office network.
- **Admin access** goes through a session manager or an identity-aware proxy, never through open SSH or RDP.

## Worked example: the address plan

```
Cloud network   10.20.0.0/16
  public  (zones a, b)   10.20.0.0/24    10.20.1.0/24
  app     (zones a, b)   10.20.10.0/24   10.20.11.0/24
  db      (zones a, b)   10.20.20.0/24   10.20.21.0/24
Office          10.10.0.0/16
```

Each tier has a subnet in two zones, so one zone can fail. The gaps between `10.20.1.0` and `10.20.10.0` leave room for new subnets in each tier, and most of the `/16` is still free for growth. The cloud range doesn't overlap the office range, so the VPN can route between them. You can check that in one line:

```bash
python3 -c "import ipaddress as i; print(i.ip_network('10.20.0.0/16').overlaps(i.ip_network('10.10.0.0/16')))"
# False
```

## The flows

| Flow | Port | Allowed by |
|---|---|---|
| Internet to load balancer | TCP 443 | Load balancer's rule, from anywhere |
| Load balancer to app | TCP 8080 | App rule, from the load balancer's group |
| App to database | TCP 5432 | Database rule, from the app's group |
| App to internet | TCP 443 out | Route to the NAT gateway |
| Office to app (admin tools) | As needed | VPN route and a rule for the office range |
| Engineers to servers | None inbound | Session manager or identity-aware proxy |

Everything else is denied.

## The checklist to defend it

1. **Address plan**: no overlaps with any network you'll connect, and room to grow.
2. **Routes**: every flow has a route there **and back**: public subnets to the internet gateway, private subnets to NAT, the office range to the VPN.
3. **Least-privilege firewall rules**: one rule per flow, referencing groups or identities, outbound rules included.
4. **Certificate automation**: renewal is automatic, because public certificate lifetimes are falling to 47 days by 2029, and expiry is monitored.
5. **Health checks** on a real readiness path, allowed by the firewall.
6. **Flow logs** turned on, so you can see what was accepted and rejected.
7. A **troubleshooting runbook**: the method (flow, name, route, filters, listener, app), the path analyser to use, and who to call.

## The same design in three clouds and Kubernetes

| Piece | AWS | Azure | Google Cloud |
|---|---|---|---|
| Network | Amazon VPC | Azure Virtual Network | Google Cloud VPC |
| Load balancer | Application Load Balancer | Application Gateway | Application Load Balancer |
| Outbound | NAT gateway | NAT Gateway | Cloud NAT |
| Private DNS | Route 53 private hosted zone | Azure Private DNS zone | Cloud DNS private zone |
| VPN | AWS Site-to-Site VPN | Azure VPN Gateway | Cloud VPN |
| Admin access | Session Manager | Azure Bastion | IAP TCP forwarding |
| Flow logs | VPC Flow Logs | Virtual network flow logs | VPC Flow Logs |

Remember the differences that bite: AWS subnets sit in one zone, new Azure subnets are private by default, and Google Cloud networks are global.

In **Kubernetes**, the load balancer and TLS become a **Gateway API** gateway (or an ingress controller) with **cert-manager**, the tier rules become **network policies**, and private names come from Services and the cluster DNS. If you still run Ingress NGINX, plan your move: it was retired in March 2026, and Gateway API is the way forward.

## What to learn next

- **An associate cloud certification**: AWS Certified Solutions Architect – Associate, Microsoft Azure Administrator (AZ-104) or Google Cloud Associate Cloud Engineer. Networking is a large part of each.
- **Kubernetes networking in depth**: CNI plugins, Services, Gateway API, network policies and service meshes.
- **Infrastructure as code with Terraform**, so your network is reviewed and rebuilt from code.
- **Observability**: metrics, logs and traces, so you see problems before users report them.

## Try it

1. Draw the capstone design from memory: subnets, load balancer, NAT, DNS, VPN and admin path.
2. Write the address plan and the flow table without looking.
3. For each line of the checklist, write one sentence that defends your choice.
4. Rebuild the lab network from memory, then break one thing on purpose (a route, a rule, a DNS record) and fix it with the troubleshooting method.
5. Clean up: run `scripts/reset.sh` and stop your Codespace.

## Common mistakes

- Giving every tier a public subnet "to make testing easier".
- Choosing a range that overlaps the office, then discovering it only when the VPN is built.
- Writing rules for the request but forgetting the route or rule for the reply.
- Treating the diagram as the design; the reasons behind each box are the design.

## Key terms

- **Two-tier app**: a web or app tier in front of a data tier.
- **Address plan**: the ranges for every network and subnet, written down before building.
- **Flow table**: every allowed flow with its port and the rule that allows it.
- **Runbook**: the written steps for finding and fixing a known kind of problem.
