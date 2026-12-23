# Central policy and safe sharing: Firewall Manager, Service Catalog and AWS RAM

The security team has written a good AWS WAF web ACL and a strict security group baseline. Now 80 accounts need them, new accounts arrive every week, and application teams keep asking for VPCs and databases they could build badly on their own. Three services help you apply security once and share safely: **AWS Firewall Manager**, **AWS Service Catalog** and **AWS Resource Access Manager (AWS RAM)**.

## AWS Firewall Manager

Firewall Manager applies firewall rules across all the accounts in your organization from one place. You create a **policy**, choose its scope (accounts, OUs, resource types or tags), and Firewall Manager applies it, including to accounts and resources created later.

Policy types include:

- **AWS WAF**: the same web ACL rules on every CloudFront distribution, Application Load Balancer or API Gateway stage in scope.
- **AWS Shield Advanced**: DDoS protection on chosen resources (needs a Shield Advanced subscription).
- **Security groups**: apply a common security group, audit existing groups for rules that are too open, and find unused or redundant groups.
- **AWS Network Firewall** and **Route 53 Resolver DNS Firewall**: deploy firewalls and DNS filtering rules to VPCs.
- **Network ACLs** and supported **third-party firewalls**.

Each policy can **report** non-compliant resources or **remediate automatically**, for example by attaching the web ACL to a new load balancer.

### Prerequisites

1. Your account must be in **AWS Organizations** with all features enabled.
2. A **Firewall Manager administrator account** must be set from the management account. As with other security services, use a security tooling account, not the management account.
3. **AWS Config** must be enabled in every account and Region the policies cover. Firewall Manager uses Config to find resources.

Missing Config is the most common reason a Firewall Manager policy shows nothing.

## AWS Service Catalog

Service Catalog lets a central team publish **approved products**, usually CloudFormation templates, in **portfolios** that other accounts can use. A developer launches "Encrypted S3 bucket" or "Standard VPC" from the catalog instead of writing their own.

The security feature that matters most is the **launch constraint**: an IAM role that Service Catalog assumes when it launches the product. The developer needs only permission to use Service Catalog, not broad rights to create buckets, roles or VPCs. The template sets the safe defaults, and the developer can change only the parameters you allow. **Template constraints** can limit those parameter values further, for example to approved instance types.

## AWS RAM

AWS RAM shares resources from one account with other accounts, so you don't build copies. Common shared resources:

- **VPC subnets** (VPC sharing): a central networking account owns the VPC; workload accounts launch resources into shared subnets but can't change the VPC, subnets, route tables or network ACLs.
- **Transit Gateways**, **Route 53 Resolver rules**, prefix lists and IPAM pools.
- **License Manager** configurations and other resource types. Check the RAM documentation for the current list.

Turn on sharing with AWS Organizations, so shares inside the organization need no invitations. To stop sharing outside it, set **Allow external principals** to off on each share, and add an SCP that denies `ram:CreateResourceShare` and `ram:UpdateResourceShare` when `ram:AllowsExternalPrincipals` is `true`.

## Which tool for which job

| Need | Tool |
|---|---|
| Same WAF, security group or firewall rules in every account, with auto-remediation | Firewall Manager |
| Let teams deploy approved, secure stacks without broad IAM permissions | Service Catalog with a launch constraint |
| One VPC or Transit Gateway used by many accounts | AWS RAM |

## Worked example: share a subnet

The networking account `111122223333` owns a VPC. It shares one private subnet with a workload account, and blocks sharing outside the organization:

```bash
aws ram enable-sharing-with-aws-organization

aws ram create-resource-share --name app-private-subnet \
  --resource-arns arn:aws:ec2:us-east-1:111122223333:subnet/subnet-0123456789abcdef0 \
  --principals 444455556666 \
  --no-allow-external-principals
```

Run the first command once from the management account. The workload account now sees the subnet and launches instances into it. Its instances use the central network, and the networking team keeps control of routing and network ACLs.

## Try it

Read-only, in CloudShell (us-east-1):

1. List the resource types AWS RAM can share: `aws ram list-resource-types --query 'resourceTypes[].resourceType'`.
2. List shares you own: `aws ram get-resource-shares --resource-owner SELF`. An empty list is normal in a lab account.
3. Check the Firewall Manager administrator: `aws fms get-admin-account`. In an account without one, it returns an error saying no administrator is set.
4. Nothing was created, so there is nothing to clean up.

## Exam tips

- "Apply WAF rules to every new load balancer in every account automatically" points to **Firewall Manager**, which needs Organizations, an administrator account and AWS Config.
- "Developers must deploy approved resources without IAM permissions to create them" points to **Service Catalog with a launch constraint**.
- "Many accounts must use one central VPC" points to **VPC sharing with AWS RAM**. Participants can't change the shared VPC's routing.
- Block sharing outside the organization with the share setting plus an SCP on `ram:AllowsExternalPrincipals`.

## Key terms

- **Firewall Manager policy**: a rule set applied to resources across accounts, with optional auto-remediation.
- **Launch constraint**: the IAM role Service Catalog uses to launch a product.
- **Portfolio**: a collection of Service Catalog products shared with accounts.
- **Resource share**: an AWS RAM object listing shared resources and who can use them.
- **VPC sharing**: sharing subnets with other accounts in the organization through AWS RAM.
