# Network segmentation: isolated subnets, north-south and east-west traffic

Think of a building. The lobby faces the street. Offices sit on the floors above, reachable only from inside. The vault in the basement has no outside door at all, and guards stand in the corridors between floors. If someone gets into the lobby, they still can't walk into the vault. Network segmentation gives your workloads the same shape, so one compromised server doesn't open the door to everything else.

## Public, private and isolated subnets

A subnet's type comes from its **route table**, not from its name.

| Subnet | Route to the internet | Typical use |
|---|---|---|
| Public | `0.0.0.0/0` to an **internet gateway** | Load balancers, NAT gateways |
| Private | `0.0.0.0/0` to a **NAT gateway** (outbound only) | Application servers |
| Isolated | **No** route to the internet | Databases, sensitive data stores |

- A subnet is **public** only if its route table sends traffic to an internet gateway. An instance there also needs a public IP address to be reached.
- A **private** subnet can start connections out through a NAT gateway, but nothing on the internet can start a connection in.
- An **isolated** subnet has neither. It reaches AWS services such as S3 or Secrets Manager through **VPC endpoints**, which keep traffic on the AWS network.

## North-south and east-west

- **North-south** traffic crosses the edge of your network: users coming in from the internet, or workloads going out to it. Protect it with load balancers, AWS WAF, AWS Shield, Network Firewall and tight egress rules.
- **East-west** traffic moves between your own workloads: web tier to app tier, one VPC to another, one account to another. Protect it with security groups that reference each other, network ACLs between tiers, Transit Gateway route tables, and inspection where needed.

Attackers who get in at the edge usually try to move sideways. Strong east-west controls limit how far they get.

## Segmenting between VPCs

**VPC peering** connects two VPCs directly. It is simple, but:

- it is **not transitive**: if A peers with B and B peers with C, A cannot reach C through B;
- a VPC cannot use its peer's internet gateway or NAT gateway;
- many VPCs need many peering connections, which becomes hard to manage.

**AWS Transit Gateway** is a hub that many VPCs and VPN or Direct Connect links attach to. Segmentation comes from **Transit Gateway route tables**:

- each attachment is **associated** with one route table, which decides where its traffic can go;
- attachments **propagate** their routes into the route tables you choose;
- a **blackhole route** drops traffic to a range on purpose.

A common pattern: a production route table and a development route table both learn routes to shared services, but not to each other. Production and development stay apart while both use shared DNS, logging and egress.

## VPC Block Public Access

**VPC Block Public Access** is a setting for an account in a Region. When it is on, it blocks traffic through internet gateways and egress-only internet gateways for the VPCs in that Region:

- **Bidirectional** mode blocks traffic in both directions.
- **Ingress-only** mode blocks inbound traffic from the internet but allows outbound traffic, for example through NAT gateways.
- **Exclusions** let named VPCs or subnets keep internet access, so a central egress VPC can still work.

It overrides route tables, so a mistake in one route cannot expose a workload. You can also set it across an organization with declarative policies.

## Controlling egress

- **NAT gateways** give IPv4 workloads outbound-only internet access.
- IPv6 addresses are public, and there is no NAT for them. An **egress-only internet gateway** allows IPv6 traffic out and blocks connections started from the internet.
- **Central egress**: many organizations send all outbound traffic through Transit Gateway to one egress VPC with NAT gateways and AWS Network Firewall. One place to filter domains, one set of logs, and fewer NAT gateways to run.

## Worked example

A company runs a three-tier application in a production VPC, plus a development VPC and a shared services VPC.

1. Public subnets hold only the Application Load Balancer. AWS WAF is attached to it.
2. Private subnets hold the application servers. Their security group allows port 443 only from the load balancer's security group. Outbound traffic goes to the central egress VPC.
3. Isolated subnets hold the database. Its security group allows the database port only from the application security group. There is no route out, and the backups reach S3 through a gateway endpoint.
4. In Transit Gateway, the production and development route tables each contain routes to shared services only. A development instance that tries to reach the production VPC has no route.
5. VPC Block Public Access is on in ingress-only mode, so no one can expose a database by adding an internet gateway route.

The CLI for step 5:

```bash
aws ec2 modify-vpc-block-public-access-options \
  --internet-gateway-block-mode block-ingress
aws ec2 describe-vpc-block-public-access-options
```

## Try it

1. In the console, open **VPC > Route tables** in us-east-1. For each route table in your default VPC, look at the **Routes** tab and decide whether its subnets are public, private or isolated.
2. Open **VPC > Settings > Block public access** (the page name may differ in the current console) and read the options without turning them on. Turning it on in bidirectional mode would break internet access for any running test workloads.
3. Nothing was created, so there is nothing to clean up.

## Exam tips

- "Is this subnet public?" Look for a route to an internet gateway. The name of the subnet proves nothing.
- VPC peering is not transitive. If a scenario needs many VPCs to share routes with control over which can talk, choose Transit Gateway with separate route tables.
- For IPv6 outbound-only access, the answer is an egress-only internet gateway, not a NAT gateway.
- To stop anyone exposing VPCs to the internet across accounts with the least effort, think of VPC Block Public Access, set centrally.
- Isolated subnets reach AWS services through VPC endpoints, not a NAT gateway.

## Key terms

- **Isolated subnet**: a subnet with no route to the internet in either direction.
- **North-south / east-west**: traffic across the network edge / traffic between your own workloads.
- **Transit Gateway route table**: decides which attachments can reach which.
- **Egress-only internet gateway**: outbound-only internet access for IPv6.
- **VPC Block Public Access**: a Region-level switch that blocks internet gateway traffic, with exclusions.
