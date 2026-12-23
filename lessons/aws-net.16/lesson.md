# VPC Flow Logs and VPC Reachability Analyzer

An application server cannot reach its database. The developer says it is the network; the network team says the database is down. You need evidence. VPC Flow Logs show what traffic actually tried to cross the network and whether it was accepted or rejected. VPC Reachability Analyzer reads your configuration and tells you whether a path can work at all, and which component blocks it.

## VPC Flow Logs

A **flow log** captures information about IP traffic going to and from network interfaces. You can create one at three levels:

- a **VPC** (every interface in it),
- a **subnet**,
- a single **network interface** (ENI).

Destinations are **CloudWatch Logs**, **Amazon S3** or **Amazon Data Firehose**. Records are grouped over an aggregation interval of 10 minutes by default, or 1 minute. Flow logs record metadata about connections, never the packet contents.

### Reading a record

The default format has these fields:

```
2 123456789012 eni-0abc123example 10.0.1.15 10.0.2.25 49152 5432 6 10 840 1735000000 1735000060 REJECT OK
```

| Field | Value here |
|---|---|
| version, account, interface | `2`, the account, the ENI |
| source and destination address | `10.0.1.15` to `10.0.2.25` |
| source and destination port | `49152` (an ephemeral port) to `5432` (PostgreSQL) |
| protocol | `6` = TCP (`17` = UDP, `1` = ICMP) |
| packets, bytes, start, end | volume and time window |
| action | `ACCEPT` or `REJECT` |
| log status | `OK`, `NODATA` or `SKIPDATA` |

A **custom format** can add fields such as `vpc-id`, `subnet-id`, `instance-id`, `tcp-flags`, `flow-direction`, `pkt-srcaddr` and `pkt-dstaddr` (the original addresses behind a NAT gateway).

### What flow logs do not capture

- DNS queries to the **Amazon-provided DNS server** (the Route 53 Resolver). Use Resolver query logging for those.
- Traffic to the **instance metadata service** (`169.254.169.254`) and the **Amazon Time Sync Service**.
- **DHCP** traffic.
- Windows license activation traffic for AWS-provided licenses, and traffic to the reserved VPC router address.

So "no record" does not always mean "no traffic".

### Security group or network ACL?

Security groups are **stateful**: if a request is allowed in, the response is allowed out automatically. Network ACLs are **stateless**: the request and the response are checked separately, and the response usually goes to an **ephemeral port** (1024 to 65535).

- The inbound request is **REJECT**ed: a security group or a network ACL blocks it.
- The inbound request is **ACCEPT**ed but the outbound response is **REJECT**ed: that can only be a **network ACL**, because a security group always allows the response. Look for a missing outbound rule for ephemeral ports.

### Querying flow logs

In **CloudWatch Logs Insights**, flow log fields are discovered automatically:

```
fields @timestamp, srcAddr, dstAddr, dstPort, action
| filter action = "REJECT" and dstAddr = "10.0.2.25"
| stats count(*) as rejects by srcAddr, dstPort
| sort rejects desc
```

For flow logs in **S3**, use **Amazon Athena**. The flow log console can generate the Athena table and partitions for you, then you query with SQL, for example the top talkers by bytes.

## VPC Reachability Analyzer

**Reachability Analyzer** analyzes your configuration, without sending any packets, to find whether a path exists between a **source** and a **destination**, such as two instances, an instance and an internet gateway, or a network interface and a VPC endpoint. You can set the protocol and destination port.

- If the path is **reachable**, it shows every hop: interfaces, security groups, network ACLs, route tables, gateways.
- If it is **not reachable**, it names the **blocking component** and explains why, for example "the security group sg-0abc does not allow inbound TCP 5432 from 10.0.1.15", or "no route to the destination in route table rtb-0abc".

Because it reads configuration, it works even when the instances are stopped, and it is ideal for proving a fix before you test it live. Each analysis has a small charge; check the current pricing page.

```bash
aws ec2 create-network-insights-path --source i-0aaa111example --destination i-0bbb222example \
  --protocol tcp --destination-port 5432
aws ec2 start-network-insights-analysis --network-insights-path-id nip-0abc123example
aws ec2 describe-network-insights-analyses --network-insights-analysis-ids nia-0abc123example \
  --query 'NetworkInsightsAnalyses[0].[NetworkPathFound,Explanations[0].ExplanationCode]'
```

## Network Access Analyzer

**Network Access Analyzer** answers a broader question: "Which resources can be reached in ways I did not intend?" You define a **Network Access Scope**, such as "no path from the internet gateway to any database subnet", and it reports every path that breaks the rule. Use it for audits; use Reachability Analyzer for one specific path.

## Worked example

The app server `10.0.1.15` times out on the database `10.0.2.25:5432`. A Logs Insights query shows REJECT records from `10.0.1.15` to port 5432 on the database's interface. Reachability Analyzer, from the app instance to the database instance on TCP 5432, reports that the database's security group has no inbound rule for that source. You add a rule allowing TCP 5432 from the app server's security group, re-run the analysis, and it shows the path as reachable.

## Try it

1. In the VPC console, select your default VPC and choose **Actions > Create flow log**: filter **All**, interval **1 minute**, destination a new CloudWatch Logs log group with 1-day retention, and let the console create the IAM role.
2. After a few minutes, open the log group and run the Logs Insights query above with `action = "REJECT"`.
3. Open **Reachability Analyzer** and read the path form without running it.
4. Clean up: delete the flow log, the log group and the IAM role.

## Exam tips

- Flow logs capture metadata at VPC, subnet or ENI level, to CloudWatch Logs, S3 or Data Firehose.
- They skip DNS to the Amazon-provided resolver, instance metadata, Time Sync and DHCP traffic.
- An accepted request with a rejected response points to a network ACL.
- Reachability Analyzer names the blocking component without sending traffic.
- Query flow logs in S3 with Athena; in CloudWatch Logs with Logs Insights.

## Key terms

- **Flow log record**: one summarised connection with addresses, ports, protocol and action.
- **Ephemeral port**: the temporary high port a client uses for a connection's responses.
- **Network insights path**: a saved source, destination, protocol and port for analysis.
- **Blocking component**: the resource Reachability Analyzer says stops the path.
- **Network Access Scope**: a rule describing access that should not exist.
