# Elastic Load Balancing: ALB, NLB, target groups, health checks and troubleshooting

A load balancer spreads requests across healthy targets in several Availability Zones, so one failed instance or zone doesn't take the application down. When users see errors, the load balancer's metrics and logs are usually the fastest way to find out whether the problem is the load balancer, the network, or the application behind it.

## Choosing a type

| Type | Layer | Strengths | Use for |
|---|---|---|---|
| **Application Load Balancer (ALB)** | 7 (HTTP, HTTPS, gRPC) | path, host, header and query rules; redirects; fixed responses; Lambda targets; authentication with Amazon Cognito or OIDC; AWS WAF | web applications and microservices |
| **Network Load Balancer (NLB)** | 4 (TCP, UDP, TLS) | millions of requests per second, very low latency, a **static IP per AZ** (or Elastic IPs), preserves client source IP, PrivateLink services | non-HTTP protocols, extreme throughput, fixed IPs for allow lists |
| **Gateway Load Balancer (GWLB)** | 3 (GENEVE) | sends traffic through fleets of virtual appliances transparently | firewalls, intrusion detection |

The Classic Load Balancer is legacy.

## Target groups and health checks

A **target group** is a set of targets of one type: **instances**, **IP addresses** (including on-premises over a VPN or Direct Connect), a **Lambda function**, or an ALB (behind an NLB). Listener rules send requests to target groups.

Each target group has a **health check**:

- **Protocol, port and path**, for example HTTP on the traffic port, path `/health`.
- **Healthy and unhealthy thresholds**: how many checks in a row change the state.
- **Interval** and **timeout**.
- **Success codes**, such as `200` or `200-299`.

Make the health check path cheap and meaningful: it should fail when the application can't serve, but not depend on every downstream system, or one slow database marks every target unhealthy. If **all** targets are unhealthy, an ALB **fails open** and sends traffic to all of them.

## Behaviour settings

- **Cross-zone load balancing**: spreads traffic evenly across targets in all enabled zones. On by default for ALB; off by default for NLB and GWLB (where inter-AZ data charges apply when on).
- **Deregistration delay** (connection draining): how long a deregistering target finishes in-flight requests; default 300 seconds. Lower it for short requests so deployments and scale-in are faster.
- **Sticky sessions**: send a client to the same target, with a load balancer cookie (duration-based) or an application cookie. Better to keep session state outside the instance.
- **Slow start**: ramps traffic to a new target gradually.
- **HTTPS listeners** use certificates from **AWS Certificate Manager (ACM)**, with security policies that control TLS versions and ciphers. ACM renews its own certificates automatically.

## Security groups

The usual pattern: the load balancer's security group allows 80 and 443 from the internet; the targets' security group allows the application port **only from the load balancer's security group**. If the targets' group doesn't allow the health check port, every target shows unhealthy.

## Reading the errors

| Code | From | Usual cause |
|---|---|---|
| **502 Bad Gateway** | load balancer | the target closed the connection or sent a malformed response; a Lambda target errored |
| **503 Service Unavailable** | load balancer | the target group has **no registered targets** (or capacity is exhausted) |
| **504 Gateway Timeout** | load balancer | the target didn't respond within the **idle timeout** (default 60 seconds), or the connection couldn't be made (security group, network ACL) |
| **5XX from target** | your application | an application error, passed through |

Key CloudWatch metrics:

- `HTTPCode_ELB_5XX_Count`: errors the **load balancer** generated (502, 503, 504).
- `HTTPCode_Target_5XX_Count`: errors the **targets** returned.
- `UnHealthyHostCount` and `HealthyHostCount` per target group.
- `TargetResponseTime`: time from the load balancer sending a request to the target responding.
- `RequestCount`, `RejectedConnectionCount`, `SurgeQueueLength` (Classic).

**Access logs** (off by default) write every request to an S3 bucket, with the client, target, timings and status codes, and are the best source for finding which target or path fails. ALBs also offer **connection logs** for TLS details.

## A troubleshooting order

1. Is the error from the **ELB** or the **target**? Compare the two 5XX metrics.
2. Are targets **healthy**? Check the target group's health status and reason codes, such as `Target.Timeout` or `Target.ResponseCodeMismatch`.
3. Can the load balancer reach the targets? Security groups, network ACLs and routes.
4. Is the application slow? `TargetResponseTime` close to the idle timeout leads to 504s.

Route 53 health checks fail if the endpoint's security group or NACL blocks the Route 53 health checker IP ranges; their status is a CloudWatch metric in us-east-1.

## Try it

1. Open **EC2 > Target groups**, choose one, and read the **Health checks** settings and each target's status and reason.
2. On the load balancer's **Monitoring** tab, compare ELB 5XX with target 5XX.
3. Under **Attributes**, find access logs, deregistration delay and cross-zone settings.

## Exam tips

- Static IPs, TCP or UDP, extreme throughput: NLB. Path routing, Lambda targets, WAF: ALB. Appliances: GWLB.
- 502: bad response from target. 503: no targets. 504: target too slow or unreachable.
- All targets unhealthy right after launch: health check path, port or security group.
- Which requests failed and where: access logs in S3.

## Key terms

- **Listener**: a protocol and port the load balancer accepts traffic on.
- **Target group**: a set of targets with one health check.
- **Deregistration delay**: time for in-flight requests to finish when a target leaves.
