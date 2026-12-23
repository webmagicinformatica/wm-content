# Auditing network protection: Route 53 Resolver DNS Firewall, AWS Network Firewall and AWS Shield

A security review asks a simple question: "What protects this application's network, and is it actually blocking anything?" The account has a web ACL, a DNS Firewall rule group and a Network Firewall, set up by different people over two years. Auditing means finding each control, checking where it is attached, whether it blocks or only counts, and whether it logs. Here are the four services and what to look at in each.

## The layers

| Layer | Service | Protects against |
|---|---|---|
| DNS queries from your VPCs | Route 53 Resolver DNS Firewall | Lookups of malicious or unapproved domains |
| Traffic entering and leaving VPCs | AWS Network Firewall | Unwanted connections, by IP, port, protocol or domain |
| HTTP requests to your applications | AWS WAF | Web attacks such as SQL injection, bad bots, floods |
| The edge and public endpoints | AWS Shield | DDoS attacks |

## Route 53 Resolver DNS Firewall

**DNS Firewall** filters DNS queries that resources in a VPC send to the Route 53 Resolver.

- **Domain lists**: your own lists, or AWS managed lists of domains associated with malware, botnets and other threats.
- **Rule groups**: ordered rules, each with a domain list and an action: **ALLOW**, **BLOCK** (answer with NODATA, NXDOMAIN or a custom override) or **ALERT** (log only).
- A rule group protects nothing until it is **associated with a VPC**.
- **Fail open or fail closed**: a per-VPC setting that decides what happens if DNS Firewall cannot evaluate a query. Fail closed favours security; fail open favours availability. Check which one each VPC uses and that it matches your policy.
- Evidence comes from **Resolver query logs**, sent to CloudWatch Logs, S3 or Amazon Data Firehose.

A common pattern is to block exfiltration by allowing only approved domains and blocking everything else (`*`) with a lower priority rule.

## AWS Network Firewall

**AWS Network Firewall** is a managed, stateful firewall for VPC traffic.

- It runs as **firewall endpoints** in dedicated **firewall subnets**, one per Availability Zone.
- It only inspects traffic that **route tables send through those endpoints**. If a subnet's route table goes straight to the internet gateway, the firewall sees nothing. This is the most common audit finding.
- A **firewall policy** contains **stateless rule groups** (fast checks on each packet: pass, drop, or forward to the stateful engine) and **stateful rule groups** (connection-aware rules by 5-tuple, domain lists, or Suricata-compatible rules).
- Stateful rules can **drop** or only **alert**.
- **Logs**: alert logs, flow logs and TLS logs to S3, CloudWatch Logs or Data Firehose. Logging is off until you configure it.

Network Firewall is charged per endpoint hour and per gigabyte processed; check the current pricing page.

## AWS Shield

- **AWS Shield Standard** protects every AWS customer automatically, at no extra cost, against common network and transport layer DDoS attacks on AWS edge services and endpoints.
- **AWS Shield Advanced** is a paid subscription for specific resources (CloudFront distributions, Route 53 hosted zones, Global Accelerator accelerators, Application and Classic Load Balancers, and Elastic IP addresses (including those of Network Load Balancers)). It adds enhanced detection, application layer DDoS mitigation with AWS WAF, the **Shield Response Team** (with a Business or Enterprise level support plan), **cost protection** for scaling charges caused by an attack, and detailed attack reports.

When auditing, check which resources are actually listed as protected in Shield Advanced. A subscription does not protect a resource that was never added.

## AWS WAF

For each **web ACL**, check:

- **Associations**: which CloudFront distributions, load balancers and APIs it protects. A web ACL with no association does nothing.
- **Rule actions**: rules left in **Count** mode after testing only record matches; they never block.
- **Default action**: Allow or Block for requests no rule matches.
- **Logging**: web ACL logs to CloudWatch Logs, S3 or Data Firehose, and **sampled requests** in the console.

## An audit checklist

1. **Inventory**: list each web ACL, DNS Firewall rule group, Network Firewall and Shield Advanced protection, and what it is attached to.
2. **Coverage**: is every internet-facing resource behind WAF? Is every VPC associated with a DNS Firewall rule group? Do route tables send traffic through the Network Firewall endpoints?
3. **Mode**: which rules block and which only count or alert? Are those choices deliberate?
4. **Failure behaviour**: fail open or closed for DNS Firewall; the default action of each web ACL.
5. **Logging**: is every control logging somewhere you keep and review?

Useful commands:

```bash
aws wafv2 list-web-acls --scope REGIONAL
aws wafv2 list-resources-for-web-acl --web-acl-arn <web-acl-arn>
aws route53resolver list-firewall-rule-group-associations
aws network-firewall list-firewalls
aws network-firewall describe-logging-configuration --firewall-name <name>
aws shield list-protections
```

For many accounts, **AWS Firewall Manager** applies WAF, Shield Advanced, security group, Network Firewall and DNS Firewall policies centrally across an organization, and reports non-compliant resources.

## Worked example

An audit finds: a web ACL whose SQL injection rule is still in Count mode, a DNS Firewall rule group that was never associated with the new production VPC, and a Network Firewall whose new subnet routes straight to the internet gateway. Fixes: switch the rule to Block after checking sampled requests, associate the rule group, and change the subnet's route table to send `0.0.0.0/0` to the firewall endpoint in its Availability Zone.

## Try it

1. Open **AWS WAF & Shield > Web ACLs** and choose your Region; list any web ACLs and their associated resources.
2. Open **Route 53 > Resolver > DNS Firewall > Rule groups** and check VPC associations.
3. Run `aws network-firewall list-firewalls` and `aws shield list-protections` in CloudShell.
4. Nothing to clean up: you only read settings. Do not create a Network Firewall or Shield Advanced subscription in a lab account.

## Exam tips

- Network Firewall only inspects traffic routed through its endpoints; check the route tables.
- DNS Firewall rule groups must be associated with a VPC; know fail open versus fail closed.
- Shield Standard is automatic and free; Shield Advanced adds the response team and cost protection.
- WAF rules in Count mode only record; check sampled requests and logs.
- Firewall Manager is the multi-account option.

## Key terms

- **Domain list**: the domains a DNS Firewall rule matches.
- **Firewall endpoint**: where Network Firewall inspects traffic in each Availability Zone.
- **Stateful rule**: a rule that tracks connections, not single packets.
- **Count mode**: a WAF rule action that records matches without blocking.
- **Cost protection**: Shield Advanced credit for scaling charges caused by a DDoS attack.
