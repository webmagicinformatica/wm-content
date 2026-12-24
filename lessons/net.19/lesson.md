# Firewalls: stateful and stateless filtering, allow lists and the security group model

You add a rule that lets your web servers reach an external API on port 443, and it still times out. The request leaves, but the reply never gets back. Whether you need a rule for the reply depends on one property of the filter: is it **stateful** or **stateless**? Cloud networks give you both kinds, sometimes on the same path.

A stateful firewall is like a doorman who remembers who went out and lets them back in. A stateless one checks every person's pass, in both directions, every time.

## What a rule is

A firewall rule matches on:

- **source** (an address range, or an identity such as a security group),
- **destination**,
- **protocol** (TCP, UDP, ICMP),
- **port**,

and then **allows** or **denies** the traffic. Rules are evaluated by **priority** or **order**, and a **default** applies at the end when nothing matched, usually deny for inbound traffic. A good rule set is an **allow list**: allow exactly the flows you need, and let the default deny the rest.

## Stateful and stateless

| Stateful | Stateless |
|---|---|
| Remembers each connection | Judges every packet on its own |
| Replies are allowed automatically | Replies need their own rule |
| Write one rule per flow | Write a rule for each direction |

When a client opens a connection, it uses a random **ephemeral port** as its source port, from a high range such as 1024 to 65535. The reply goes back to that port. A stateless filter needs a rule that allows the reply to those ephemeral ports; a stateful one already knows the connection and lets it through.

## The cloud split

| Cloud | Filter | Stateful? | Applies to | Rules |
|---|---|---|---|---|
| AWS | **Security group** | Stateful | Network interfaces | Allow only; new groups allow all outbound |
| AWS | **Network ACL** | Stateless | Subnets | Allow and deny, numbered, lowest number first |
| Azure | **Network security group (NSG)** | Stateful | Subnets or interfaces | Allow and deny by priority, with default rules such as `AllowVnetInBound` |
| Google Cloud | **VPC firewall rules** and **Cloud NGFW** policies | Stateful | The whole network, by targets | Allow and deny by priority; targets by network tags or service accounts |

On AWS, a path can cross both a network ACL (stateless) and a security group (stateful). Most teams leave network ACLs open and do the real filtering in security groups.

## Reference identities, not addresses

Addresses change when servers scale or are replaced. Rules that name an **identity** keep working:

- AWS: allow traffic from **another security group**, not from an address range.
- Azure: **application security groups** group interfaces by role, such as `web` or `db`.
- Google Cloud: target instances by **service account** (or network tags).

## Worked example: a three-tier app

- Internet to the load balancer on **443**.
- Load balancer to the app servers on the app port, say **8080**.
- App servers to the database on **5432**.
- Nothing else inbound.

On AWS, with one security group per tier:

```bash
aws ec2 authorize-security-group-ingress --group-id sg-0aaa1111bbbb2222a \
  --protocol tcp --port 443 --cidr 0.0.0.0/0

aws ec2 authorize-security-group-ingress --group-id sg-0aaa1111bbbb2222b \
  --protocol tcp --port 8080 --source-group sg-0aaa1111bbbb2222a

aws ec2 authorize-security-group-ingress --group-id sg-0aaa1111bbbb2222c \
  --protocol tcp --port 5432 --source-group sg-0aaa1111bbbb2222b
```

Each tier accepts traffic only from the tier in front of it, by group, not by address. Because security groups are stateful, no rules are needed for replies.

**Outbound rules matter too.** If a server is compromised, outbound rules limit where it can send data. Restrict the database tier's outbound traffic, and allow the app tier only the destinations it needs.

## More layers

- **Host firewalls** such as **nftables**, **ufw** and **firewalld** on Linux, and **Windows Firewall**, are a second layer on the server itself.
- **Next-generation firewalls** inspect traffic beyond ports, and **web application firewalls (WAFs)** inspect HTTP requests at layer 7.

## Try it

1. In the AWS console, open **VPC > Security groups**, create a group named `demo-sg` in a test VPC, and note that it has no inbound rules and one outbound rule allowing everything.
2. Add an inbound rule for TCP 443 from `0.0.0.0/0`, and another for TCP 8080 whose source is the group `demo-sg` itself.
3. Open **VPC > Network ACLs**, choose the default one, and read its numbered inbound and outbound rules.
4. Clean up: delete `demo-sg`. Security groups have no cost.

## Common mistakes

- Adding a stateless network ACL rule for the request but not for the reply on ephemeral ports.
- Allowing whole private ranges such as `10.0.0.0/8` between tiers instead of referencing groups.
- Ignoring outbound rules, so a compromised server can reach anywhere.
- Opening SSH or a database port to `0.0.0.0/0` "just for testing" and forgetting it.

## Key terms

- **Stateful**: remembers connections and allows replies automatically.
- **Stateless**: checks every packet; replies need their own rules.
- **Ephemeral port**: the temporary source port a client uses for a connection.
- **Allow list**: allow only what is needed; deny everything else by default.
- **Security group**: AWS's stateful, allow-only filter on network interfaces.
