# Designing a multi-tier VPC: public, private and isolated subnets

A web application has a load balancer, application servers and a database. Where each one sits in the network, and which doors exist between them, decides how much an attacker or an outage can affect. This design brings together subnets, route tables, NAT gateways, security groups and endpoints into one secure, highly available layout.

## Three tiers across at least two AZs

| Tier | Holds | Route table |
|---|---|---|
| **Public** | Application Load Balancer, NAT gateways | `0.0.0.0/0` to the internet gateway |
| **Private** | Application servers or containers | `0.0.0.0/0` to the NAT gateway in the same AZ |
| **Isolated** | Databases | Local route only (plus gateway endpoints if needed) |

Repeat each tier in at least two Availability Zones. Example address plan for `10.0.0.0/16`:

| | AZ a | AZ b |
|---|---|---|
| Public | `10.0.1.0/24` | `10.0.2.0/24` |
| Private | `10.0.11.0/24` | `10.0.12.0/24` |
| Isolated | `10.0.21.0/24` | `10.0.22.0/24` |

Traffic flows one way through the layers: users reach the load balancer, the load balancer reaches the application, and the application reaches the database. Nothing in the private or isolated tiers has a public IP address.

## Security group chaining

Routes decide where packets can go; security groups decide who may talk to whom. Chain them by referencing the previous tier's security group:

| Security group | Inbound rule | Source |
|---|---|---|
| `alb-sg` | TCP 443 | `0.0.0.0/0` |
| `app-sg` | TCP 8080 | `alb-sg` |
| `db-sg` | TCP 5432 | `app-sg` |

Each tier trusts only the tier in front of it. Because the rules reference groups, not IP addresses, they keep working when Auto Scaling replaces instances.

## Administrative access without open ports

| | Bastion host | AWS Systems Manager Session Manager |
|---|---|---|
| Inbound ports | SSH (22) open on the bastion | None on any instance |
| Credentials | SSH keys to distribute and rotate | IAM policies decide who can start a session |
| Auditing | Your own logging | Session activity can be logged to CloudWatch Logs or S3 |
| Upkeep | Another server to patch and harden | Managed service; the SSM Agent runs on the instance |

Session Manager needs the instance to reach the Systems Manager endpoints, through a NAT gateway or through interface endpoints, and an instance profile that allows it. Make it the default for administrative access.

## Seeing and filtering traffic

- **VPC Flow Logs** record accepted and rejected IP traffic for a VPC, subnet or network interface, delivered to CloudWatch Logs, S3 or Amazon Data Firehose. Use them to find rules that are too open or too tight.
- **AWS Network Firewall** is a managed, stateful network firewall for the VPC. You place firewall endpoints in dedicated subnets and route traffic through them. It supports stateful rules, intrusion prevention signatures and **domain filtering**, for example letting the application tier reach only the update and payment domains it needs.

## High availability in every tier

- The Application Load Balancer spans the public subnets in each AZ.
- The application runs in an Auto Scaling group across the private subnets.
- Each AZ has its own NAT gateway, and each private route table uses its own AZ's gateway.
- The database runs Multi-AZ, with a standby in a second AZ.

## Common traps

- **A database in a public subnet.** It should not be reachable from the internet, whatever its password.
- **A single NAT gateway for production.** If its AZ fails, every private subnet loses outbound access.
- **SSH open to `0.0.0.0/0`.** Use Session Manager, or at least a narrow source range.
- **IP-range rules between tiers.** They break when addresses change; reference security groups.

## Worked example

An online store builds the layout above in `us-east-1a` and `us-east-1b`. `alb-sg` allows HTTPS from anywhere; `app-sg` allows 8080 from `alb-sg`; `db-sg` allows 5432 from `app-sg`. Admins use Session Manager through interface endpoints, so no instance has port 22 open. Flow Logs go to S3, and Network Firewall allows outbound HTTPS from the private tier only to the payment provider's domain and the operating system update domains. An S3 gateway endpoint carries backups without using the NAT gateways.

## Try it

Using a lab VPC in `us-east-1` (no instances or NAT gateways, so no charge):

1. Create three security groups: `alb-sg` (inbound TCP 443 from `0.0.0.0/0`), `app-sg` (inbound TCP 8080 from `alb-sg`) and `db-sg` (inbound TCP 5432 from `app-sg`).
2. Open `db-sg` and confirm that its source is a security group ID, not a CIDR.
3. Clean up: delete `db-sg`, then `app-sg`, then `alb-sg` (a group that is referenced cannot be deleted first).

## Exam tips

- Databases belong in private or isolated subnets, never public ones.
- "Only the application tier may reach the database" points to a security group rule that references the application's security group.
- "No open inbound ports for administration" points to Session Manager, not a bastion host.
- Highly available outbound access needs one NAT gateway per AZ.
- Domain-based outbound filtering for a VPC points to AWS Network Firewall.

## Key terms

- **Isolated subnet**: a subnet with no route to or from the internet.
- **Security group chaining**: each tier's security group allows traffic only from the previous tier's group.
- **Bastion host**: a hardened instance used as a jump point for SSH.
- **Session Manager**: a Systems Manager capability for shell access without inbound ports.
- **VPC Flow Logs**: records of accepted and rejected IP traffic in a VPC.
