# Route 53 Resolver: inbound and outbound endpoints, forwarding rules and hybrid DNS

The VPN to your data centre is up, and pings by IP address work in both directions. But an instance in AWS cannot resolve `ldap.corp.example.com`, and servers in the data centre cannot resolve `db.aws.example.com` from your private hosted zone. Packets can travel; names cannot. Hybrid DNS with Route 53 Resolver endpoints fixes that.

## The Resolver in every VPC

Every VPC has a built-in DNS resolver, the **Route 53 Resolver**, at the VPC's base address plus two (for `10.20.0.0/16`, that is `10.20.0.2`), and also at `169.254.169.253`. It answers:

- names in **private hosted zones** associated with the VPC;
- AWS internal names, such as instance and VPC endpoint names;
- public internet names, by looking them up recursively.

It only listens inside the VPC. On-premises servers cannot send queries to it, and it knows nothing about your corporate DNS zones. Two kinds of endpoint bridge the gap.

## Outbound endpoints and forwarding rules

An **outbound endpoint** lets the Resolver send queries out of the VPC to DNS servers you choose.

- It is a set of **network interfaces** in subnets you pick; use at least two Availability Zones.
- Its **security group** must allow outbound DNS (TCP and UDP port 53) to the target servers.
- A **forwarding rule** names a domain and target IP addresses: "send queries for `corp.example.com` to `192.168.10.10` and `192.168.10.11`". The rule applies to the VPCs you **associate** it with.
- The most specific rule wins, so a rule for `corp.example.com` beats a rule for `example.com`.
- **System rules** are built in, and **share rules** let you share forwarding rules with other accounts through **AWS Resource Access Manager (AWS RAM)**, so one central outbound endpoint can serve many VPCs and accounts.

```bash
aws route53resolver create-resolver-rule \
  --creator-request-id corp-rule-001 \
  --rule-type FORWARD \
  --domain-name corp.example.com \
  --resolver-endpoint-id rslvr-out-0abc123example \
  --target-ips Ip=192.168.10.10,Port=53 Ip=192.168.10.11,Port=53
aws route53resolver associate-resolver-rule \
  --resolver-rule-id rslvr-rr-0abc123example --vpc-id vpc-0abc123example
```

## Inbound endpoints

An **inbound endpoint** gives the Resolver IP addresses that on-premises servers can reach.

- It is also a set of network interfaces in your subnets, each with a private IP address.
- Its security group must allow **inbound** DNS (TCP and UDP port 53) from your on-premises DNS servers.
- On the on-premises DNS server, add a **conditional forwarder**: "send queries for `aws.example.com` to the inbound endpoint's addresses".
- The Resolver then answers from the private hosted zones associated with the endpoint's VPC.

## The full hybrid picture

| Direction | Query | Path |
|---|---|---|
| AWS to on-premises | `ldap.corp.example.com` | Instance, VPC Resolver, forwarding rule, outbound endpoint, VPN or Direct Connect, on-premises DNS |
| On-premises to AWS | `db.aws.example.com` | On-premises DNS, conditional forwarder, VPN or Direct Connect, inbound endpoint, VPC Resolver, private hosted zone |

Both directions need **network connectivity**: routes over the VPN or Direct Connect, and network ACLs and firewalls that allow port 53.

Resolver endpoints are charged per network interface per hour, plus per query; check the current pricing page.

## Resolver query logging

**Resolver query logging** records the DNS queries made from your VPCs, including those answered through rules, with the query name, type, response code and the source instance. Send logs to CloudWatch Logs, S3 or Amazon Data Firehose, and associate the logging configuration with each VPC. It is the best evidence when someone says "DNS is broken".

## Troubleshooting hybrid DNS

1. **Does the query reach the Resolver?** Test from an instance with `dig ldap.corp.example.com`. Check the response code in Resolver query logs.
2. **Is the rule associated with this VPC?** An unassociated rule does nothing. A shared rule must also be accepted and associated in the other account.
3. **Do the security groups allow port 53?** Outbound on the outbound endpoint; inbound on the inbound endpoint. Remember both TCP and UDP.
4. **Is there a route?** The endpoint subnets need a route to the on-premises DNS servers over the VPN or Direct Connect, and the on-premises side needs a route back.
5. **Is the on-premises conditional forwarder correct?** It must point to the inbound endpoint's IP addresses, not to the VPC's base plus two address.
6. **Is the private hosted zone associated with the endpoint's VPC?**

## Worked example

A company runs its Active Directory DNS on-premises at `192.168.10.10` and `.11`. In a shared networking account, it creates an outbound endpoint and an inbound endpoint in two Availability Zones. A forwarding rule for `corp.example.com` targets the AD servers and is shared with every workload account through AWS RAM. The on-premises DNS servers get a conditional forwarder for `aws.example.com` to the inbound endpoint addresses.

## Try it

1. Open **Route 53 > Resolver > Inbound endpoints** and **Outbound endpoints** to see the creation forms; note the security group and subnet fields.
2. Open **Rules** and look at the built-in system rules.
3. Open **Query logging** and read the destination options.
4. Nothing to clean up if you only looked. Endpoints bill by the hour, so delete any you create.

## Exam tips

- Outbound endpoint plus forwarding rules: AWS resources resolve on-premises names.
- Inbound endpoint plus on-premises conditional forwarders: on-premises servers resolve private hosted zones.
- Share forwarding rules with other accounts through AWS RAM.
- Endpoint security groups must allow TCP and UDP port 53.
- Resolver query logs show what each VPC asked and what came back.

## Key terms

- **Route 53 Resolver**: the DNS resolver built into every VPC.
- **Outbound endpoint**: network interfaces the Resolver uses to forward queries out.
- **Inbound endpoint**: network interfaces that accept queries from outside the VPC.
- **Forwarding rule**: a domain and the DNS servers its queries are sent to.
- **Conditional forwarder**: an on-premises DNS setting that sends one domain's queries elsewhere.
