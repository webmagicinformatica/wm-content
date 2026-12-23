# Network logs: VPC Flow Logs, Transit Gateway flow logs and Route 53 Resolver query logs

An instance in a private subnet starts sending small, regular bursts of traffic. Nobody changed anything in CloudTrail. Is it talking to a command-and-control server? Is it leaking data through DNS lookups? To answer, you need network logs, and AWS gives you three main kinds. Each sees a different part of the picture.

## VPC Flow Logs

A **flow log** records metadata about IP traffic: source and destination addresses and ports, protocol, packets, bytes, a time window, and whether the traffic was **ACCEPT**ed or **REJECT**ed by security groups or network ACLs.

You create a flow log at one of three levels:

- **VPC**: every network interface in the VPC;
- **Subnet**: every interface in that subnet;
- **Network interface (ENI)**: one interface, for example a single suspicious instance.

Key options:

| Option | Choices |
|---|---|
| Traffic type | `ACCEPT`, `REJECT` or `ALL` |
| Destination | CloudWatch Logs (needs an IAM role for delivery), Amazon S3, or Amazon Data Firehose |
| Record format | The default fields, or a custom format that adds fields such as `vpc-id`, `instance-id`, `tcp-flags`, `pkt-srcaddr` and `flow-direction` |
| Aggregation interval | 1 minute or 10 minutes |

Flow logs are not real time. Records arrive after the aggregation interval plus a delivery delay. Creating a flow log does not affect network performance.

The custom fields `pkt-srcaddr` and `pkt-dstaddr` matter behind a NAT gateway or load balancer: they show the original address of the packet, not the intermediate interface.

## What flow logs don't capture

Flow logs record **metadata only, never packet contents**. If you need payloads, use **VPC Traffic Mirroring** to copy packets to an inspection tool.

Some traffic is not logged at all, including:

- DNS queries to the **Amazon-provided DNS server** (the Route 53 Resolver). If you run your own DNS server, that traffic is logged;
- requests to the **instance metadata service** at 169.254.169.254;
- Amazon Time Sync Service traffic, DHCP traffic and Windows license activation traffic;
- traffic to the reserved IP address of the default VPC router.

That first gap is why DNS needs its own log.

## Transit Gateway flow logs

When VPCs, VPNs and AWS Direct Connect connections meet at an **AWS Transit Gateway**, you can create a flow log on the transit gateway itself. It records traffic that passes through the gateway, between VPCs and to and from on-premises networks, with attachment IDs so you can see which network sent it. Destinations are the same three: CloudWatch Logs, S3 or Firehose. Use it when the question is "what crossed between networks", rather than "what reached this instance".

## Route 53 Resolver query logs

**Resolver query logging** records the DNS queries made from your VPCs: the domain name, query type, response code, the answers, and the **source IP and instance ID** that asked. It can also log queries that arrive from on-premises through a Resolver inbound endpoint.

You create a query logging configuration with a destination (CloudWatch Logs, S3 or Firehose), then **associate** it with VPCs. You can share a configuration with other accounts through AWS Resource Access Manager.

Why it matters for security:

- Malware often looks up its command-and-control domain before connecting.
- **DNS exfiltration** hides stolen data in long, random-looking subdomains, such as `a8f3k2...data.example.com`. Flow logs miss it because DNS to the Resolver isn't recorded; query logs show every name.
- To block bad domains rather than only log them, use Route 53 Resolver DNS Firewall.

## Which log answers which question

| Question | Log |
|---|---|
| Did this IP reach my instance on port 22, and was it allowed? | VPC Flow Logs |
| What traffic crossed from one VPC to another, or to on-premises? | Transit Gateway flow logs |
| Which instance looked up a suspicious domain? | Resolver query logs |
| Who changed the security group? | CloudTrail |
| What was inside the packets? | Traffic Mirroring |

## Worked example

A security team gets an alert about lookups of strange, long subdomains under `example.net`. The Resolver query logs show the queries came from instance `i-0abc1234` in a private subnet. The team checks the VPC flow logs for that instance's network interface: no unusual outbound connections, which fits DNS exfiltration, because the data leaves inside the queries. They add the domain to a DNS Firewall block list and isolate the instance for investigation.

Creating the two logs from the CLI:

```bash
aws ec2 create-flow-logs --resource-type VPC \
  --resource-ids vpc-0abc12345def67890 --traffic-type ALL \
  --log-destination-type s3 \
  --log-destination arn:aws:s3:::example-flow-logs-bucket

aws route53resolver create-resolver-query-log-config --name vpc-dns-logs \
  --destination-arn arn:aws:s3:::example-dns-logs-bucket \
  --creator-request-id dns-logs-001
```

Then associate the configuration with the VPC using `aws route53resolver associate-resolver-query-log-config`.

## Try it

In CloudShell (us-east-1), see what you already log. These commands only read:

1. `aws ec2 describe-flow-logs` lists flow logs and their resource, traffic type and destination.
2. `aws route53resolver list-resolver-query-log-configs` lists DNS query logging configurations.
3. `aws ec2 describe-vpcs --query 'Vpcs[].VpcId'` lists your VPCs, so you can see which have no flow log.

Nothing is created, so there is nothing to clean up.

## Exam tips

- Flow logs never contain payloads; "inspect packet contents" means **Traffic Mirroring** (or a firewall that inspects traffic).
- DNS queries to the Amazon-provided resolver are **not** in flow logs; for DNS exfiltration or malware domain lookups, choose **Resolver query logs**.
- Logging to CloudWatch Logs needs a **delivery role**; S3 needs a suitable bucket policy.
- Behind a NAT gateway, use the `pkt-srcaddr` and `pkt-dstaddr` fields to see the original addresses.
- Traffic between VPCs through a transit gateway: **Transit Gateway flow logs**.

## Key terms

- **Flow log**: metadata records of IP traffic for a VPC, subnet or network interface.
- **ACCEPT / REJECT**: whether security groups and network ACLs allowed the traffic.
- **Transit Gateway flow log**: records traffic through a transit gateway.
- **Resolver query log**: records DNS queries made from VPCs.
- **DNS exfiltration**: hiding data in DNS queries to send it out.
