# AWS Network Firewall and Route 53 Resolver DNS Firewall

An EC2 instance in a private subnet starts sending traffic to a domain nobody recognises. Its security group allows all outbound traffic, as most do, so nothing stops it. Security groups and network ACLs work with IP addresses and ports. They cannot say "only these domains" or "drop traffic that looks like an exploit". For that you add two more layers: AWS Network Firewall for the traffic itself, and Route 53 Resolver DNS Firewall for the name lookups that come before it.

## AWS Network Firewall

AWS Network Firewall is a managed, stateful network firewall and intrusion prevention service for your VPCs.

### How traffic reaches it

- You create a **firewall** in a VPC and give it a **firewall subnet** in each Availability Zone. These subnets hold only the **firewall endpoints**.
- Nothing is inspected until you **change the route tables**. Traffic must be routed through the endpoint in both directions:
  - the workload subnet's route table sends `0.0.0.0/0` to the firewall endpoint;
  - the firewall subnet's route table sends `0.0.0.0/0` to the internet gateway;
  - an **ingress route table** on the internet gateway (an edge association) sends traffic for the workload subnet back to the firewall endpoint.
- Keep each Availability Zone's traffic on its own endpoint, so flows stay symmetric.

### Rules

A **firewall policy** holds rule groups:

- **Stateless rule groups** look at each packet's source, destination, ports and protocol. Their actions are pass, drop, or forward to the stateful engine. Most designs forward everything to the stateful engine.
- **Stateful rule groups** follow connections. You can write them as:
  - **Suricata-compatible rules**, the open-source intrusion prevention rule format, for signatures and detailed matches;
  - **domain lists**, which allow or deny traffic by the domain in the HTTP Host header or the TLS server name indication (SNI);
  - simple five-tuple rules.
- AWS managed rule groups add threat signatures and lists of known bad domains.
- **TLS inspection** decrypts traffic with a certificate you manage in AWS Certificate Manager, inspects it, and re-encrypts it. Without it, the firewall sees only what is visible outside the encryption, such as the SNI.

### Central inspection

With many VPCs, you don't need a firewall in each one. You build an **inspection VPC** and send traffic to it through **AWS Transit Gateway**. Turn on **appliance mode** on the inspection VPC's attachment so both directions of a flow use the same Availability Zone.

### Logs

Network Firewall writes **alert logs** (rule matches), **flow logs** (connection records) and TLS logs. Send them to Amazon S3, CloudWatch Logs or Amazon Data Firehose.

## Route 53 Resolver DNS Firewall

Instances in a VPC normally resolve names through the **Route 53 Resolver**. DNS Firewall filters those queries before they are answered.

- A **domain list** holds domains, with wildcards such as `*.example.com`. You can write your own, or use **AWS managed domain lists** of known malware and botnet command-and-control domains.
- A **rule group** holds rules. Each rule links a domain list to an action:
  - **ALLOW**: answer normally, and stop checking further rules;
  - **BLOCK**: return NODATA, NXDOMAIN or an override answer that you choose;
  - **ALERT**: answer normally, but log the match. A safe rollout starts a new rule with ALERT, reads the query logs for a few days, then switches it to BLOCK.
- You **associate** rule groups with VPCs, each with a priority. AWS Firewall Manager can do this across an organization.
- **Fail-open or fail-closed**: if DNS Firewall cannot evaluate a query, the VPC setting decides. Fail-closed (the default) blocks the query, which favours security. Fail-open lets it through, which favours availability.
- **Query logs** from Resolver query logging show every lookup and the action taken. Newer advanced protections can also flag patterns such as DNS tunnelling; check the current documentation for what is available.

A DNS block stops lookups that go through the Resolver. It does not stop a workload that connects straight to an IP address, or one using its own DNS server over the internet. Pair it with Network Firewall egress rules for that.

## Which control for which job

| Need | Use |
|---|---|
| Allow a port to one workload | Security group |
| Deny an IP range for a whole subnet | Network ACL |
| Domain allow lists, signatures and IPS for VPC traffic | Network Firewall |
| Block lookups of malicious domains | DNS Firewall |
| Filter HTTP requests (SQL injection, bots, rate limits) at CloudFront, ALB or API Gateway | AWS WAF |

## Worked example

You want to block a malicious domain for every instance in a VPC, and keep DNS working if the firewall itself has a problem:

```bash
aws route53resolver create-firewall-domain-list --name blocked-domains --creator-request-id dl-001
aws route53resolver update-firewall-domains --firewall-domain-list-id <list-id> \
  --operation ADD --domains "bad.example.com" "*.bad.example.com"
aws route53resolver create-firewall-rule-group --name egress-dns --creator-request-id rg-001
aws route53resolver create-firewall-rule --firewall-rule-group-id <group-id> \
  --firewall-domain-list-id <list-id> --priority 100 --action BLOCK \
  --block-response NXDOMAIN --name block-bad --creator-request-id r-001
aws route53resolver associate-firewall-rule-group --firewall-rule-group-id <group-id> \
  --vpc-id <vpc-id> --priority 101 --name egress-dns-vpc --creator-request-id a-001
```

A lookup of `bad.example.com` from an instance in the VPC now returns NXDOMAIN, and the query log shows the BLOCK action. If availability matters more than blocking during an outage, set fail-open with `aws route53resolver update-firewall-config --resource-id <vpc-id> --firewall-fail-open ENABLED`.

## Try it

DNS Firewall is charged by domains stored and queries checked, so check the current pricing page; a short test costs very little.

1. In the console, open **Route 53 > Resolver > DNS Firewall > Domain lists**. Look at the AWS managed domain lists.
2. Create a domain list `blocked-domains` with `bad.example.com`.
3. Create a rule group `egress-dns` with one rule: that list, action **BLOCK**, response **NXDOMAIN**.
4. Read the rule group's **VPCs** tab, but don't associate it unless you have a test instance.
5. Clean up: delete the rule, the rule group and the domain list.

## Exam tips

- Network Firewall inspects nothing until route tables send traffic through its endpoints. Missing return routes cause asymmetric, dropped traffic.
- "Allow outbound HTTPS only to approved domains" points to Network Firewall domain lists. "Block lookups of known malware domains with least effort" points to DNS Firewall with AWS managed lists.
- Fail-closed favours security; fail-open favours availability. Read which one the scenario values.
- AWS WAF protects HTTP applications. It does not filter general VPC egress.

## Key terms

- **Firewall endpoint**: where Network Firewall receives traffic in a firewall subnet.
- **Suricata**: the open-source rule format the stateful engine accepts.
- **Domain list**: a set of domains used by Network Firewall or DNS Firewall rules.
- **Fail-open / fail-closed**: whether DNS queries are allowed or blocked when DNS Firewall cannot evaluate them.
