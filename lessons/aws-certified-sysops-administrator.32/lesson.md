# Network logs and CloudWatch network monitoring: ELB, WAF, CloudFront and container logs, Internet Monitor and Network Flow Monitor

Users in one country say your site is slow. Another group gets 502 errors, and a partner says their requests are being blocked. Each complaint is answered by a different log or monitor. The skill is knowing which one to open, and what the important fields mean.

## Which source answers which question

| Question | Source |
|---|---|
| Was this connection accepted or rejected in the VPC? | VPC Flow Logs |
| Which requests got 5xx errors, from the load balancer or from the target? | ELB access logs |
| Why did a TLS handshake fail at the load balancer? | ALB connection logs |
| Was a request blocked by a WAF rule, and which one? | AWS WAF logs |
| What did users get from the edge: hit, miss, error? | CloudFront standard or real-time logs |
| What did my containers print? | Container logs in CloudWatch Logs |
| Is the internet between my users and AWS healthy? | CloudWatch Internet Monitor |
| Is my hybrid link to the data centre losing packets? | CloudWatch Network Synthetic Monitor |
| Is TCP performance between my own workloads degraded? | CloudWatch Network Flow Monitor |

## ELB access logs

**Application Load Balancer access logs** are off by default. When turned on, they are delivered to an S3 bucket every few minutes, one line per request. The key fields:

- `client:port` and `target:port`: who asked, and which target answered.
- `request_processing_time`, `target_processing_time`, `response_processing_time`: where the time went. A value of `-1` means the load balancer could not send the request or get a response, for example when the target closed the connection.
- `elb_status_code` and `target_status_code`: the status the client got, and the status the target returned. A 502 or 504 from the load balancer with target status `-` means the target never answered properly.
- `request`, `user_agent`, `ssl_protocol`, `matched_rule_priority`, `error_reason` (when present).

**Connection logs** record TLS connection details, such as the protocol, cipher and handshake result, which help when clients cannot connect at all. Network Load Balancers write access logs for TLS listeners.

## AWS WAF logs

Web ACL logs record every inspected request with the **action** (ALLOW, BLOCK, COUNT, CAPTCHA, CHALLENGE), the **terminatingRuleId**, the **labels** added by rules, and request details such as the client IP, country, URI and headers. Destinations are CloudWatch Logs, S3 or Amazon Data Firehose, and the destination name must start with `aws-waf-logs-`. To answer "why was my partner blocked?", filter on their IP address and read the terminating rule.

## CloudFront logs

- **Standard logs** record each request with the edge location, status code, **edge result type** (Hit, RefreshHit, Miss, Error) and time taken, delivered to S3 or other supported destinations within minutes.
- **Real-time logs** arrive in seconds through Amazon Kinesis Data Streams, for live dashboards and alerts.

## Container logs

- **Amazon ECS**: the `awslogs` log driver in the task definition sends container output to a CloudWatch Logs log group; **FireLens** (Fluent Bit) can route logs to other destinations too.
- **Amazon EKS**: the Amazon CloudWatch Observability add-on runs Fluent Bit to send container logs to CloudWatch Logs, alongside Container Insights metrics.

## Querying logs

- Logs in **S3** (ELB, CloudFront, WAF, flow logs): query with **Amazon Athena** and SQL. For example, count 5xx responses by target:

```sql
SELECT target_ip, count(*) AS errors
FROM alb_logs
WHERE elb_status_code >= 500
GROUP BY target_ip
ORDER BY errors DESC;
```

- Logs in **CloudWatch Logs** (WAF, containers, flow logs): use **Logs Insights**, for example blocked requests by rule:

```
fields @timestamp, httpRequest.clientIp, terminatingRuleId
| filter action = "BLOCK"
| stats count(*) by terminatingRuleId
```

## CloudWatch network monitoring

Three newer CloudWatch services watch the network itself:

- **CloudWatch Internet Monitor** uses AWS's own view of internet connectivity to show the availability and performance your users experience, by city and internet service provider, for traffic to your VPCs, CloudFront distributions and other resources. It raises **health events** when a provider has a problem, publishes to CloudWatch and EventBridge, and can suggest which Region or setup would serve users better.
- **CloudWatch Network Synthetic Monitor** sends probes (ICMP or TCP) from AWS to your on-premises addresses over Direct Connect or VPN, and measures **packet loss and latency** on those hybrid paths. Nothing needs to be installed on-premises.
- **CloudWatch Network Flow Monitor** uses lightweight agents on EC2 instances and EKS nodes to measure **TCP performance between your workloads**: retransmissions, round-trip time and data transferred, with a network health indicator that shows whether AWS's network is the cause.

## Worked example

Users report 502 errors. An Athena query on ALB access logs shows `elb_status_code` 502 with `target_status_code` `-` and `target_processing_time` `-1`, all from two targets. Their container logs in CloudWatch Logs show the application crashing on start. Meanwhile, users in one city report slowness: Internet Monitor shows a health event for a local provider, outside your control, so you post a status update instead of changing your servers.

## Try it

1. Open an Application Load Balancer, choose **Attributes > Edit**, and look at **Access logs** and **Connection logs** (do not turn them on unless you have a bucket ready).
2. Open **CloudWatch > Network monitoring** and look at **Internet Monitor**, **Synthetic monitors** and **Flow monitors**.
3. Nothing to clean up if you only looked.

## Exam tips

- ELB access logs go to S3 and are off by default; compare `elb_status_code` with `target_status_code`.
- WAF logs show the terminating rule; destinations must start with `aws-waf-logs-`.
- Query logs in S3 with Athena and logs in CloudWatch Logs with Logs Insights.
- Internet Monitor: your users' internet experience. Network Synthetic Monitor: hybrid paths. Network Flow Monitor: TCP between your workloads.
- CloudFront real-time logs go through Kinesis Data Streams.

## Key terms

- **Access log**: one record per request handled by a load balancer or distribution.
- **Terminating rule**: the WAF rule that decided a request's final action.
- **Edge result type**: whether CloudFront served a request from cache.
- **Health event**: an Internet Monitor alert about an internet provider problem.
- **Probe**: a test packet Network Synthetic Monitor sends to measure a path.
