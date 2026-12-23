# Ingress and image hygiene for containers: ALB, NLB, API Gateway, the AWS Load Balancer Controller and Amazon ECR

A platform team runs forty microservices on Amazon EKS. Each team created its own internet-facing load balancer, so the bill shows dozens of them, TLS certificates are managed in different ways, and nobody knows which images in Amazon ECR are still in use or how many have known vulnerabilities. Two design decisions sit at the edge of every container platform: **how traffic gets in** (ingress) and **what you run** (images). Both need a standard.

## The ingress question

Ingress is whatever sits between clients and your containers or functions. Choose it by the protocol and the features you need:

| Need | Choose |
|---|---|
| HTTP and HTTPS with path or host routing, gRPC, user authentication with OIDC or Amazon Cognito, AWS WAF | **Application Load Balancer** |
| TCP, UDP or TLS passthrough, static IP addresses, very high connection counts, preserving the client IP, AWS PrivateLink endpoint services | **Network Load Balancer** |
| API features: throttling, API keys and usage plans, request validation, caching, private APIs | **Amazon API Gateway REST API** |
| A simple, low-cost HTTP API with JWT authorizers | **Amazon API Gateway HTTP API** |

Optimise for the usage pattern: long-lived TCP connections and millions of requests point to an NLB; many small services sharing one domain point to one ALB with path rules; per-customer quotas point to REST API usage plans. Avoid extra hops: an API Gateway in front of an ALB in front of a service adds latency and cost, so use it only when you need its features.

## Ingress on Kubernetes: the AWS Load Balancer Controller

On Amazon EKS, the **AWS Load Balancer Controller** turns Kubernetes objects into AWS load balancers:

- An **Ingress** object becomes an **Application Load Balancer** with listener rules.
- A **Service** of type `LoadBalancer` becomes a **Network Load Balancer**.
- **IngressGroups** let many Ingress objects share one ALB, so forty services don't need forty load balancers.
- **Target type `ip`** sends traffic straight to pod IP addresses, which is required for pods on AWS Fargate.
- **TargetGroupBinding** attaches pods to a load balancer you created outside Kubernetes, for example with infrastructure as code.

```yaml
metadata:
  annotations:
    alb.ingress.kubernetes.io/scheme: internet-facing
    alb.ingress.kubernetes.io/target-type: ip
    alb.ingress.kubernetes.io/group.name: shop
```

With **EKS Auto Mode**, load balancing is a managed capability of the cluster. On Amazon ECS, services register tasks with ALB or NLB target groups directly. Internal, east-west traffic between services is better handled by **Amazon VPC Lattice** or **ECS Service Connect** than by more load balancers.

## Image hygiene in Amazon ECR

- **Scanning.** *Basic scanning* checks operating system packages when you push (scan on push) or on demand. *Enhanced scanning*, powered by **Amazon Inspector**, scans operating system and programming-language packages continuously, so an image is re-checked when a new vulnerability is published.
- **Tag immutability** stops anyone overwriting a tag such as `v1.4.2`, so the image you tested is the image you deploy. Deploying by **image digest** gives the same guarantee.
- **Lifecycle policies** expire images by count or age, for example keep the last 20 tagged images and delete untagged images after 7 days. Preview a policy before you apply it.
- **Replication** copies images to other Regions and accounts for multi-Region and multi-account platforms; **pull through cache** keeps copies of public images in your registry.

## A worked example

The platform team standardises: one internet-facing ALB per environment, shared by all services through an IngressGroup, with certificates from AWS Certificate Manager and AWS WAF attached; one NLB for a payment partner that needs static IPs; internal calls over VPC Lattice. In ECR, every repository has enhanced scanning, immutable tags and a lifecycle policy, and the deployment pipeline refuses images with critical findings.

## Try it

1. In the Amazon ECR console, create a private repository `demo-app` with **Tag immutability** on.
2. Under **Lifecycle policy**, add a rule that expires untagged images older than 1 day, then use **Preview** to see what it would delete.
3. Clean up: delete the repository (an empty repository costs nothing).

## Exam tips

- Static IPs or TCP/UDP: **NLB**. Path routing, authentication or WAF: **ALB**. Usage plans and API keys: **API Gateway REST API**.
- Many Kubernetes services, one load balancer: **AWS Load Balancer Controller with IngressGroups**.
- Pods on Fargate behind a load balancer need **target type `ip`**.
- Continuous vulnerability scanning of images: **ECR enhanced scanning with Amazon Inspector**.
- Prevent overwritten tags: **tag immutability**; control storage cost: **lifecycle policies**.

## Key terms

- **Ingress:** the entry point that routes outside traffic to services.
- **IngressGroup:** a set of Ingress objects that share one ALB.
- **Enhanced scanning:** continuous ECR scanning by Amazon Inspector.
- **Lifecycle policy:** rules that expire images in an ECR repository.
