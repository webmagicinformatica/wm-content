# Service-to-service networking: Amazon VPC Lattice and Amazon ECS Service Connect

An order service in one account must call a pricing service in another account. The pricing team runs on Amazon EKS, the order team on AWS Lambda, and the two VPCs use overlapping address ranges. The old answer was a web of VPC peering, internal load balancers, security group rules and hand-written retry code. Service-to-service networking services replace that web with discovery, routing, authorization and metrics built in.

## What microservices need from the network

- **Discovery:** find the other service by name.
- **Routing:** send each request to a healthy target, sometimes split by path or weight.
- **Authorization:** only the right callers may call each service.
- **Resilience and observability:** retries, timeouts, and metrics per service.

A *service mesh* traditionally provides these with a proxy next to every container. On AWS, two managed options cover most needs.

## Amazon VPC Lattice

**VPC Lattice** is an application networking service that works across VPCs, accounts and compute types.

- A **service network** is a logical boundary that groups services. You associate VPCs with it, and clients in those VPCs can reach its services.
- A **service** has **listeners** (for example HTTPS on port 443) and **rules** that route by path, header or method to **target groups**.
- Target groups can be EC2 instances, IP addresses, AWS Lambda functions, Application Load Balancers, Amazon ECS tasks, or Kubernetes pods through the AWS Gateway API controller.
- **Auth policies** use IAM: a caller signs requests with SigV4, and the policy on the service network or service decides which principals may call which paths. This gives zero-trust, identity-based access between services.
- Service networks and services are shared across accounts with **AWS RAM**.
- Because Lattice handles connectivity itself, VPCs with **overlapping CIDRs** can still reach each other's services, without peering or transit gateways.
- Lattice also gives access logs and CloudWatch metrics per service, and can expose TCP resources such as databases through resource configurations.

## Amazon ECS Service Connect

**Service Connect** is built into Amazon ECS. You choose a namespace in **AWS Cloud Map**, and ECS adds a managed proxy to each task.

- Services call each other by short names such as `http://pricing:8080`.
- The proxy load-balances, retries failed requests and removes unhealthy endpoints.
- ECS publishes per-service metrics (requests, errors, latency) to CloudWatch, and traffic can be encrypted with TLS using AWS Private CA.
- It needs no load balancer between services and no changes to application code.

## Choosing

| | VPC Lattice | ECS Service Connect |
|---|---|---|
| Scope | Many VPCs and accounts | ECS services in one namespace |
| Compute | EC2, ECS, EKS, Lambda, IPs | ECS only |
| Authorization | IAM auth policies | Network controls, TLS |
| Overlapping CIDRs | Supported | Not the problem it solves |

AWS App Mesh, the earlier mesh service, has reached its end of support (30 September 2026). Workloads that used it move to Service Connect (for ECS) or VPC Lattice.

## A worked example

The company creates a service network `shop-prod` in a networking account and shares it with the order and pricing accounts through AWS RAM. The pricing service on EKS is registered through the Gateway API controller; the order Lambda function's VPC is associated with the service network. An auth policy allows only the order function's IAM role to call `GET /prices/*`. No peering, no transit gateway attachment, and the overlapping CIDRs don't matter. Inside the order team's own ECS cluster, its five internal services use Service Connect.

## Try it

1. In the VPC console, open **VPC Lattice > Service networks** and choose **Create service network**.
2. Read the **Access** options (none or AWS IAM) and the VPC association step, then cancel.
3. Nothing to clean up if you cancelled. (VPC Lattice charges per service hour and per request.)

## Exam tips

- Service-to-service calls across many accounts and VPCs, with IAM authorization: **VPC Lattice**.
- Overlapping CIDRs that still need to call each other's APIs: **VPC Lattice** (or AWS PrivateLink for one service).
- ECS services discovering each other with retries and metrics, no code changes: **ECS Service Connect**.
- App Mesh is discontinued: don't choose it for new designs.

## Key terms

- **Service network:** a VPC Lattice boundary that groups services and the VPCs that may reach them.
- **Auth policy:** an IAM policy on a Lattice service network or service.
- **Cloud Map namespace:** the naming domain ECS Service Connect uses.
