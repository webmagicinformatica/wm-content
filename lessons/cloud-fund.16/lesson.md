# Cloud firewalls: security groups, network security groups and VPC firewall rules

A new virtual machine goes online, and within minutes automated scanners on the internet start knocking on its ports, trying common passwords on SSH and RDP. Whether they get anywhere depends on the firewall rules around the machine. Every cloud has built-in firewalls, and writing a few good rules is one of the most useful security skills you can learn.

## Why cloud firewalls

A firewall decides which traffic may reach a resource, on which port, and from where. The safe starting point is **deny by default**: block everything, then allow only what a service needs. A web server needs HTTPS on port 443 from anywhere. Its admin access needs much less: ideally nothing open at all.

Think of a guest list at the door: if your name and the door you are using aren't on the list, you don't get in.

## Stateful and stateless

- A **stateful** firewall remembers connections. If a request is allowed in, the reply is allowed back out automatically, and the other way round. You write rules only for the side that starts the connection.
- A **stateless** firewall checks every packet on its own. You must allow both the request and the reply, including the range of temporary ports replies use.

Most cloud firewalls you work with day to day are stateful.

## AWS

- **Security groups** attach to instances and network interfaces. They are **stateful** and contain **allow rules only**: anything not allowed is denied. A rule can name another security group as the source, such as "allow port 5432 from the web servers' security group".
- **Network ACLs** (access control lists) attach to subnets. They are **stateless** and have numbered **allow and deny** rules, checked in order. They are an extra, coarser layer; most teams rely mainly on security groups and leave network ACLs fairly open unless there is a clear reason.

## Microsoft Azure

- **Network security groups (NSGs)** attach to subnets or network interfaces. They are **stateful** and hold **allow and deny** rules, each with a **priority** number; lower numbers are checked first, and the first match wins. Default rules allow traffic inside the virtual network and deny other inbound traffic from the internet.
- **Azure Firewall** is a managed firewall service for central control across many networks, with features such as filtering by domain name and threat intelligence.

## Google Cloud

- **VPC firewall rules** and **Cloud Next Generation Firewall (Cloud NGFW)** policies are **stateful** and apply to VMs selected by **network tags**, **secure tags** or **service accounts**, rather than by subnet. Rules have priorities and can allow or deny. Because rules follow tags, a new server gets the right rules as soon as it carries the right tag. Firewall policies can be set for a whole organization, a folder or a network.

| | AWS | Microsoft Azure | Google Cloud |
|---|---|---|---|
| Main tool | Security groups | Network security groups | VPC firewall rules, Cloud NGFW policies |
| Attaches to | Instances and interfaces | Subnets or interfaces | VMs chosen by tags or service accounts |
| Allow and deny | Allow only | Both, by priority | Both, by priority |
| Stateful | Yes | Yes | Yes |
| Extra layer | Network ACLs (stateless) | Azure Firewall | Hierarchical firewall policies |

## Good habits

- **Never open SSH (port 22) or RDP (port 3389) to the whole internet** (`0.0.0.0/0`). Use browser-based access without open ports, a bastion host, or at least limit the source to one office address.
- **Open only the ports a service needs**, from only the sources that need them.
- **Use groups and tags as sources** instead of long lists of addresses, so rules stay correct as servers change.
- **Review rules regularly** and remove old ones.
- **Add a web application firewall (WAF)** in front of websites. It inspects HTTP requests for attacks such as SQL injection: **AWS WAF**, **Azure Web Application Firewall**, **Google Cloud Armor**.

## A worked example

A web server and a database, on any cloud:

| Resource | Allow in | From |
|---|---|---|
| Web server | HTTPS, port 443 | Anywhere |
| Web server | SSH, port 22 | One office address, `203.0.113.10/32` (or nothing, with browser-based access) |
| Database | PostgreSQL, port 5432 | The web servers' group or tag only |

Everything else is denied. Because the rules are stateful, replies flow back without extra rules.

## Try it

1. Open the networking section of a cloud console where you have a practice account.
2. Find the security groups, network security groups or firewall rules.
3. Look for any rule that allows port 22 or 3389 from `0.0.0.0/0`, and note what it applies to.
4. If you find one on a practice resource, restrict its source or delete it. Otherwise, nothing was changed and there is nothing to clean up.

## Common mistakes

- Opening SSH or RDP to the world "just for a minute" and forgetting.
- Allowing all ports between servers when only one is needed.
- Forgetting that a network ACL is stateless and blocking the replies.
- Assuming a WAF replaces network firewalls. It adds a layer for web traffic.

## Key terms

- **Security group**: AWS's stateful, allow-only firewall for instances and interfaces.
- **Network ACL**: AWS's stateless subnet firewall with allow and deny rules.
- **Network security group (NSG)**: Azure's stateful firewall with prioritised allow and deny rules.
- **Cloud NGFW**: Google Cloud's firewall service, using rules and policies.
- **Stateful**: replies to allowed traffic are allowed back automatically.
- **WAF**: web application firewall, which filters HTTP requests.
- **Least privilege**: allowing only what is needed, and nothing more.
