# Elastic Load Balancing: Application, Network and Gateway Load Balancers

A web app sends `/api` traffic to one set of servers and `/images` to another. A game server needs raw UDP at very low latency. A security team wants every packet to pass through a firewall appliance. Elastic Load Balancing (ELB) offers a different load balancer for each job, and all of them share the same building blocks.

## Building blocks

- **Listener**: accepts connections on a protocol and port, for example HTTPS on 443.
- **Rules**: on an Application Load Balancer, decide where each request goes.
- **Target group**: a set of targets (instances, IP addresses, Lambda functions or another ALB) that receive traffic.
- **Health checks**: each target group checks its targets (for example, `GET /health` expecting `200`). Unhealthy targets stop receiving traffic until they recover.

## The three types

| | Application Load Balancer | Network Load Balancer | Gateway Load Balancer |
|---|---|---|---|
| Layer | 7 | 4 | 3 (network) |
| Protocols | HTTP, HTTPS (also gRPC and WebSockets) | TCP, UDP, TLS | IP packets, wrapped in GENEVE |
| Routing | Path, host, header, query string, method | By port and protocol | To appliance fleet |
| Targets | Instances, IPs, Lambda functions, containers | Instances, IPs, an ALB | Appliance instances or IPs |
| Static IP | No (use a DNS name) | One per AZ, or your Elastic IPs | Not applicable |
| Extras | AWS WAF, Amazon Cognito/OIDC sign-in | Millions of requests per second, client IP preserved | Transparent inline inspection |

### Application Load Balancer

Reads each HTTP request, so it can route `/api/*` to one target group and `/images/*` to another, or route by host name (`shop.example.com` vs `blog.example.com`). Containers in Amazon ECS and Amazon EKS register as targets. Attach **AWS WAF** to filter attacks, and use the authenticate action to sign users in with **Amazon Cognito** or an OIDC provider.

### Network Load Balancer

Forwards TCP, UDP and TLS connections without inspecting requests, with very low latency and the capacity to handle millions of requests per second. It has one **static IP address per AZ** (or Elastic IP addresses you assign), useful when clients must allow-list your addresses, and it can **preserve the client's source IP**.

### Gateway Load Balancer

Inserts third-party virtual appliances (firewalls, intrusion detection and prevention, deep packet inspection) transparently into the traffic path. Route tables send traffic to a **Gateway Load Balancer endpoint**; the GWLB distributes it across appliances using the **GENEVE** protocol on port 6081, and the inspected traffic returns the same way.

## Settings that matter

- **TLS termination**: attach an AWS Certificate Manager (ACM) certificate to an HTTPS (ALB) or TLS (NLB) listener. Several certificates can share a listener using SNI.
- **Cross-zone load balancing**: spreads traffic evenly across targets in all enabled AZs. On by default for ALBs (it can be turned off per target group); off by default for NLBs and GWLBs, where cross-AZ data charges can apply when you turn it on.
- **Sticky sessions**: an ALB cookie keeps a user on one target. It helps legacy apps that keep sessions in memory, but it makes load uneven and loses sessions when a target fails, so stateless apps avoid it.
- **Deregistration delay (connection draining)**: lets in-flight requests finish before a target is removed. The default is 300 seconds; shorten it for quick requests.

## Worked example

A company runs a public website, an internal partner feed and a firewall fleet. The website uses an internet-facing ALB with an ACM certificate, rules that send `/api/*` to an ECS service target group and everything else to an EC2 Auto Scaling group, AWS WAF attached, and ELB health checks on `/health`. Partners send a TCP data feed to an NLB with Elastic IP addresses they allow-list, with client IP preservation so the servers can log the sender. All inbound traffic to the VPC first passes through a GWLB endpoint to a fleet of third-party firewall appliances.

## Try it

1. In the EC2 console in `us-east-1`, open **Target groups > Create target group**. Type: Instances, Name: `lab-tg`, Protocol: HTTP, Port: 80, Health check path: `/health`.
2. Open **Load balancers > Create load balancer** and look at the three types, then choose **Application Load Balancer** and review the listener and routing options without creating it (load balancers are charged by the hour).
3. Clean up: delete the target group `lab-tg`.

## Exam tips

- "Route by URL path or host name" points to an Application Load Balancer.
- "Static IP addresses", "UDP" or "extreme performance" points to a Network Load Balancer.
- "Third-party firewall appliances inline" points to a Gateway Load Balancer.
- Stateless applications should not need sticky sessions; store session data outside the instance.
- Health checks on the target group, combined with Auto Scaling ELB health checks, replace failed instances.

## Key terms

- **Listener**: the protocol and port a load balancer accepts connections on.
- **Target group**: the set of targets a listener rule forwards to.
- **Cross-zone load balancing**: distributing traffic across targets in all AZs.
- **Sticky session**: keeping a client on the same target with a cookie.
- **Deregistration delay**: time given to in-flight requests before a target is removed.
