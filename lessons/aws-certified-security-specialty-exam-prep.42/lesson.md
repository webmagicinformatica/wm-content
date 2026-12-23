# Zero trust access and finding unneeded paths: AWS Verified Access, Network Access Analyzer and Inspector reachability

A contractor needs one internal web application. The old answer was a VPN account, which put the contractor's laptop on your network, next to everything else. And somewhere in your VPCs there may be a route or a security group rule that quietly opens a database to the internet. This topic covers both sides of the zero trust idea: give people access to exactly one application after checking who they are and what device they use, and keep finding and removing network paths that nobody needs.

## Zero trust in one sentence

Zero trust means **no request is trusted because of where it comes from**. Being "inside the network" earns nothing. Each request is checked against identity, device and policy, and access is given to one application, not to a network.

## AWS Verified Access

AWS Verified Access gives users access to applications **without a VPN**. It checks **every request** before forwarding it.

How it is built:

- A **Verified Access instance** evaluates requests.
- **Trust providers** supply the facts:
  - a **user identity** trust provider, such as **IAM Identity Center** or any **OIDC**-compatible identity provider;
  - optionally a **device** trust provider, from supported device management and security partners, which reports device posture.
- **Groups** hold endpoints that share a policy, for example all finance applications.
- **Endpoints** point to the application: a load balancer or a network interface for HTTP applications, and, for **TCP** resources such as databases or SSH servers, supported non-HTTP endpoints. Check the current documentation for what is supported.
- **Policies** are written in **Cedar**, AWS's open-source policy language. A policy can use group membership, email domain, device risk and more.

An example group policy, with IAM Identity Center as the trust provider and `idc` as its policy reference name:

```cedar
permit(principal, action, resource)
when {
  context.idc.groups has "<finance-group-id>" &&
  context.idc.user.email.address like "*@example.com"
};
```

Every request, allowed or denied, can be logged to CloudWatch Logs, S3 or Data Firehose. You can also attach AWS WAF to a Verified Access instance for HTTP applications.

Verified Access versus Client VPN: Client VPN connects a device to a network. Verified Access connects a user to an application, checking each request. When a scenario says "without a VPN", "per-request", or "device posture", think Verified Access.

## Network Access Analyzer

Network Access Analyzer finds **unintended network paths** to and from your resources. You describe what should never happen, and it tells you where it can.

- A **network access scope** is the rule. It has match conditions (sources, destinations, ports, and resource types) and optional exclusions. For example: "no path from an internet gateway to any network interface in the database subnets".
- The console includes **Amazon-created scopes** for common checks, such as all traffic from internet gateways. You can also write your own in JSON.
- An **analysis** runs a scope. Each **finding** is a path that matches, shown hop by hop: internet gateway, route table, network ACL, security group, network interface.
- It reads configuration. It sends no packets.
- Each analysis is charged per network interface analysed. Check the current pricing page.

From the AWS CLI:

```bash
aws ec2 create-network-insights-access-scope \
  --match-paths '[{"Source":{"ResourceStatement":{"ResourceTypes":["AWS::EC2::InternetGateway"]}},"Destination":{"ResourceStatement":{"Resources":["subnet-0db1111111111111a"]}}}]'
aws ec2 start-network-insights-access-scope-analysis \
  --network-insights-access-scope-id <scope-id>
aws ec2 get-network-insights-access-scope-analysis-findings \
  --network-insights-access-scope-analysis-id <analysis-id>
```

Its sibling, **Reachability Analyzer**, answers a different question: "can this one source reach this one destination?" Network Access Analyzer answers "where, across my network, does this kind of path exist?"

## Amazon Inspector network reachability

Amazon Inspector scans EC2 instances for **network reachability** without an agent. A network reachability finding says that a port on an instance can be reached from outside the VPC, for example from an internet gateway, and lists the path. Inspector also uses reachability to raise the risk score of software vulnerabilities on exposed instances.

## Removing access you don't need

Findings only help if you act on them:

- Close **open administrative ports**. SSH or RDP open to `0.0.0.0/0` is almost never needed; use Session Manager instead.
- Narrow **wide CIDR ranges** to specific ranges or security group references.
- Delete **unused security groups**. AWS Firewall Manager usage audits and AWS Config rules help find them.
- Run Network Access Analyzer on a schedule, and after each change, so new paths are caught early.

## Worked example

A company's rule is "no path from the internet to the database subnets". It creates a scope for that rule and runs it weekly. One week, a finding appears: a developer added a route from the database subnet's route table to the internet gateway, and the database security group allowed a wide CIDR range. The team removes the route, replaces the CIDR rule with a reference to the application security group, and runs the analysis again. It returns no findings. For a contractor who needs one internal web application, they add a Verified Access endpoint with a policy that allows only the contractor group from IAM Identity Center.

## Try it

1. In the console in us-east-1, open **VPC > Network Access Analyzer** and look at the Amazon-created scopes and their JSON. Don't run an analysis unless you accept the small charge.
2. Open **VPC > Verified Access instances** and read the steps in **Create Verified Access instance**. Choose **Cancel**.
3. Nothing was created, so there is nothing to clean up.

## Exam tips

- "Access to one internal application without a VPN, checking identity and device on every request" points to AWS Verified Access.
- Verified Access policies are written in Cedar.
- "Prove there is no path from the internet to these subnets" points to Network Access Analyzer. "Why can't A reach B?" points to Reachability Analyzer.
- Amazon Inspector network reachability findings need no agent.

## Key terms

- **Zero trust**: trust is never assumed from network location; each request is checked.
- **Trust provider**: a source of identity or device facts for Verified Access.
- **Cedar**: the policy language Verified Access uses.
- **Network access scope**: a description of paths that should not exist.
- **Finding**: a path that matches a scope.
