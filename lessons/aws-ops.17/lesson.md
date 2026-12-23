# CloudFormation StackSets and AWS RAM: deploying and sharing across accounts and Regions

Once an organization has dozens of accounts, two needs appear. First, the **same baseline** must exist everywhere: an IAM role for auditors, a CloudTrail trail, AWS Config rules, an SNS topic for alerts. Second, some resources should exist **once** and be used by many accounts: a network, a Transit Gateway, DNS rules. CloudFormation **StackSets** handle the first; **AWS Resource Access Manager (RAM)** handles the second; **AWS Service Catalog** lets teams launch approved products themselves.

## CloudFormation StackSets

A **stack set** is a template plus parameters, managed from an **administrator account**, that deploys **stack instances** into chosen **target accounts and Regions**. Updating the stack set updates every instance.

### Permission models

| Model | How it works | Use when |
|---|---|---|
| **Self-managed** | you create `AWSCloudFormationStackSetAdministrationRole` in the administrator account and `AWSCloudFormationStackSetExecutionRole` in each target account | accounts outside an organization, or full control |
| **Service-managed** | uses **AWS Organizations** trusted access; you target **organizational units (OUs)**, and CloudFormation creates the roles | most organizations |

With service-managed permissions you can turn on **automatic deployment**: when an account joins a target OU it gets the stack, and when it leaves, the stack is removed or retained as you choose. The management account can register a **delegated administrator** account to run stack sets.

### Deployment options

- **Region order**: deploy to one Region first, then the rest.
- **Maximum concurrent accounts**: how many accounts at once, as a number or percentage.
- **Failure tolerance**: how many account failures per Region before CloudFormation stops the operation.
- **Region concurrency**: sequential or parallel.

Start conservative (one account at a time, zero failures tolerated) for risky changes. Each stack instance has a status; a failed instance shows the reason, which is usually a missing execution role, a resource name clash, or a quota in that account. Stack sets also support **drift detection** across all instances.

## AWS Resource Access Manager

RAM shares resources you own with other accounts, OUs or the whole organization, so they don't have to create their own copies.

Commonly shared resources:

- **VPC subnets** (for shared VPCs)
- **Transit Gateways**
- **Route 53 Resolver rules** (forwarding rules for hybrid DNS) and Resolver DNS Firewall rule groups
- **Prefix lists** and **IPAM pools**
- **License Manager** configurations
- **EC2 Capacity Reservations** and dedicated hosts
- **AWS Network Firewall** policies, Aurora DB clusters and others

Inside an organization with sharing turned on, shares are accepted automatically; outside it, the other account must accept an invitation. A **resource share** lists the resources, the principals, and the permissions (managed permissions control what the other account may do).

## Shared VPCs

With RAM, a central networking account owns a VPC and **shares subnets** with application accounts.

| Owner account | Participant accounts |
|---|---|
| creates and manages the VPC, subnets, route tables, network ACLs, gateways, VPC endpoints | launch their own resources (EC2, RDS, Lambda, load balancers) into the shared subnets |
| pays for NAT gateways, Transit Gateway attachments and VPC endpoints | pay for their own resources |
| can't modify participants' resources | can't see or modify other participants' resources, or change the network |

Security groups belong to the account that creates them; the owner can also share security groups with participants. Shared VPCs cut the number of VPCs and IP ranges to manage while keeping billing and permissions separate per account.

## AWS Service Catalog

Service Catalog offers **approved, self-service products**:

- An administrator creates **products** (CloudFormation templates or Terraform configurations) and groups them into **portfolios**.
- Portfolios are shared with accounts or the organization, and granted to IAM principals.
- **Launch constraints** give the product an IAM role to launch with, so end users don't need permissions for the underlying services.
- **Template constraints** limit parameter values, such as allowed instance types.

A developer launches "standard web server" from the catalog and gets the approved, tagged, compliant version.

## Which tool?

| Need | Tool |
|---|---|
| The same IAM role, trail or Config rule in every account and Region | StackSets with service-managed permissions |
| Every new account gets the baseline automatically | StackSets automatic deployment (or Control Tower) |
| One network used by many accounts | RAM: shared VPC subnets or a shared Transit Gateway |
| Central DNS forwarding rules used by all VPCs | RAM: Route 53 Resolver rules |
| Teams launch approved resources without broad permissions | Service Catalog with launch constraints |

## Try it

1. In **CloudFormation > StackSets**, choose **Create StackSet** and read the permission options.
2. In **Resource Access Manager**, open **Settings** and see whether sharing within your organization is on.
3. In **Service Catalog**, look at **Portfolios** and the constraint types.

## Exam tips

- New accounts must get a stack automatically: StackSets, service-managed, automatic deployment.
- StackSet fails in some accounts with self-managed permissions: execution role missing in those accounts.
- Share subnets, Transit Gateways or Resolver rules: AWS RAM.
- Self-service without granting underlying permissions: Service Catalog launch constraints.

## Key terms

- **Stack instance**: one stack set deployment in one account and Region.
- **Failure tolerance**: failures allowed before a stack set operation stops.
- **Resource share**: a RAM grant of resources to principals.
- **Launch constraint**: the role Service Catalog uses to launch a product.
