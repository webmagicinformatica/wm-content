# DDoS protection and threat vectors: AWS Shield, AWS WAF and Firewall Manager

A launch goes live and traffic jumps. Some of it is customers, much of it is a botnet trying to knock the site over, and a few requests are trying to pull data out of your database. These are different threats, and AWS has a different service for each: **AWS Shield** for distributed denial of service (DDoS) floods, **AWS WAF** for malicious requests, and **AWS Firewall Manager** to apply both across many accounts.

## Threat vectors from outside AWS

| Threat | Layer | What it does |
|---|---|---|
| **Volumetric flood** (often UDP reflection) | 3/4 | Sends more traffic than the network can carry |
| **SYN flood** | 4 | Opens half-finished TCP connections until the server runs out |
| **HTTP flood** | 7 | Sends valid-looking requests in huge numbers |
| **SQL injection** | 7 | Hides database commands in input fields |
| **Cross-site scripting (XSS)** | 7 | Injects a script that runs in other users' browsers |

## AWS Shield

| | Shield Standard | Shield Advanced |
|---|---|---|
| Cost | No extra charge | Monthly subscription fee (check the current pricing page) |
| Enabled | Automatically, for every account | You turn it on and choose resources to protect |
| Protection | Common layer 3 and 4 attacks | Enhanced detection, application layer mitigation with AWS WAF |
| Help during attacks | None beyond standard support | The **Shield Response Team** (with Business or Enterprise support) |
| Cost protection | No | Credits for scaling charges caused by an attack |

Shield Advanced protects resources such as CloudFront distributions, Route 53 hosted zones, Global Accelerator accelerators, load balancers and Elastic IP addresses.

## AWS WAF

AWS WAF is a web application firewall. You create a **web ACL** of rules and attach it to:

- Amazon CloudFront distributions
- Application Load Balancers (not Network Load Balancers, which do not see HTTP requests)
- Amazon API Gateway REST APIs
- AWS AppSync GraphQL APIs
- Amazon Cognito user pools

**Managed rule groups** block common attacks such as SQL injection and XSS; **rate-based rules** limit how many requests one client can send, which slows HTTP floods and password-guessing.

## A resilient edge

1. **Amazon Route 53** answers DNS from a global network of edge locations, built to absorb DNS floods.
2. **Amazon CloudFront** receives user traffic at the edge. Shield Standard and WAF rules stop attacks there, spread across many locations and far from the origin.
3. The **origin** (an Application Load Balancer, or an S3 bucket) accepts traffic only from CloudFront: restrict its security group to CloudFront's managed prefix list, or use origin access control for S3. Otherwise attackers bypass the edge.
4. **Application servers** stay in private subnets in an Auto Scaling group, so they can scale if some load still gets through.

## AWS Firewall Manager

Firewall Manager applies security policies across accounts in AWS Organizations, from a delegated administrator account. Prerequisites include AWS Organizations and AWS Config. Policies can cover:

- AWS WAF web ACLs on load balancers, API Gateway stages and CloudFront distributions
- Shield Advanced protection for chosen resources
- Security group rules (audit or enforce)
- AWS Network Firewall and Route 53 Resolver DNS Firewall deployments

New accounts and new resources that match a policy are protected automatically.

## Worked example

A retailer runs 50 accounts. Its storefront uses Route 53 and CloudFront in front of an Application Load Balancer whose security group allows only CloudFront's prefix list. A WAF web ACL on the distribution uses managed rule groups for SQL injection and XSS plus a rate-based rule. Because the storefront is critical, the retailer adds Shield Advanced protection for the distribution and the hosted zone, gaining the Shield Response Team and cost protection. A Firewall Manager policy requires a baseline web ACL on every Application Load Balancer in every account, including accounts created later.

## Try it

1. In the AWS WAF console, choose **Web ACLs > Create web ACL**, Resource type: Regional resources, Region: US East (N. Virginia). Name: `lab-web-acl`.
2. Add the managed rule group **Core rule set** and **SQL database**, and a rate-based rule with a low limit. Do not associate any resource.
3. Review the rules, then cancel or delete the web ACL. Note: a web ACL and its rules are charged monthly while they exist, so delete it straight away.

## Exam tips

- Associate-level questions often pair "SQL injection" or "cross-site scripting" with AWS WAF, never with Shield.
- "DDoS protection at no additional cost" points to Shield Standard; "24/7 DDoS response team" or "cost protection" points to Shield Advanced.
- AWS WAF attaches to CloudFront, Application Load Balancers, API Gateway, AppSync and Cognito user pools, not to Network Load Balancers or EC2 instances directly.
- "Apply WAF rules across all accounts in an organization" points to AWS Firewall Manager.

## Key terms

- **DDoS**: a distributed denial of service attack, flooding a target from many sources.
- **Web ACL**: an AWS WAF collection of rules attached to a resource.
- **Managed rule group**: a set of WAF rules maintained by AWS or a vendor.
- **Rate-based rule**: a WAF rule that limits requests per client over time.
- **Shield Response Team (SRT)**: AWS DDoS specialists available to Shield Advanced customers.
