# Cloud questions: identity, networks, compute, storage and cost

An interviewer draws a box on the whiteboard: "This app server must stay private, but it still needs to download updates, and users reach it only through a load balancer. How would you build it?" Questions like this often come up in cloud and DevOps rounds. They test a handful of ideas that every provider shares under different names.

The habit that works: explain the general idea first, then name the service on the provider the job uses. If you know one provider well, say so, and map the idea to the others.

## Identity and access

- **Users and groups** are for people; you grant permissions to groups, not to each person.
- **Roles** bundle permissions. People and workloads take on a role to act.
- **Least privilege:** grant only the actions needed, on only the resources needed, and review them.
- **Temporary credentials:** an app on a server should never hold long-lived keys. Attach an identity to the workload, and the platform hands it short-lived credentials that rotate automatically.

| Idea | AWS | Azure | Google Cloud |
|---|---|---|---|
| Identities and permissions | IAM users, groups, roles and policies | Microsoft Entra ID for identities; Azure RBAC for role assignments on a scope | Cloud IAM: roles granted to principals on a resource |
| Identity for a workload | IAM role (credentials from AWS STS) | Managed identity | Service account attached to the resource |

## Networks

- A **virtual network** is your private address range in the cloud: a VPC on AWS and Google Cloud, a virtual network (VNet) on Azure. You split it into **subnets**.
- A **public subnet** has a route to the internet (through an internet gateway on AWS). A **private subnet** has no route in from the internet.
- **Route tables** decide where traffic goes.
- A **NAT gateway** lets private servers start connections out (for updates) and receive the replies, but nobody on the internet can start a connection to them. AWS has NAT gateway, Azure has NAT Gateway, Google Cloud has Cloud NAT.

### Security groups vs network ACLs and firewall rules

| | AWS security group | AWS network ACL | Azure NSG | Google Cloud firewall rule |
|---|---|---|---|---|
| Applies to | Network interface of an instance | Subnet | Subnet or network interface | VPC network, targeted by tags or service accounts |
| State | Stateful | Stateless | Stateful | Stateful |
| Rules | Allow only | Allow and deny, checked in number order | Allow and deny, by priority | Allow and deny, by priority |

**Stateful** means return traffic for an allowed connection is allowed automatically. **Stateless** means you must also allow the return traffic, including the high-numbered ephemeral ports the client uses.

## Compute choices

| Choice | Use it when | AWS | Azure | Google Cloud |
|---|---|---|---|---|
| Virtual machines | You need full OS control or run software that expects a server; you patch the OS | EC2 | Virtual Machines | Compute Engine |
| Containers | You want a packaged app that runs the same everywhere | ECS, EKS | Container Apps, AKS | Cloud Run, GKE |
| Functions | Short, event-driven code that should scale to zero when idle | Lambda | Azure Functions | Cloud Run functions |

Functions have limits on run time and can start slowly after being idle (a cold start); check the current documentation for limits.

## Storage

- **Object storage** holds files through an API at very large scale: S3, Azure Blob Storage, Cloud Storage. Good for backups, logs, images and static sites.
- **Block storage** is a disk attached to one machine, for operating systems and databases: EBS, Azure Managed Disks, Persistent Disk or Hyperdisk.
- **File storage** is a shared file system that many machines mount: EFS, Azure Files, Filestore.
- **Backups:** snapshots and backup services, copies kept away from the original (another region or account), and restore tests. A backup you've never restored is a hope, not a plan.

## High availability and scaling

- An **availability zone** is one or more separate data centres within a region. Run servers in at least two zones.
- A **load balancer** spreads traffic across them and health checks each target: Elastic Load Balancing, Azure Load Balancer or Application Gateway, Cloud Load Balancing.
- An **autoscaling group** adds servers when load rises, removes them when it falls and replaces failed ones: EC2 Auto Scaling groups, Virtual Machine Scale Sets, managed instance groups.

## Cost questions

- **Right-size** from real CPU and memory use, not guesses.
- **Commit** for steady workloads: Savings Plans or Reserved Instances on AWS, reservations or savings plans on Azure, committed use discounts on Google Cloud.
- **Turn off idle resources**, such as development servers at night.
- **Tag** (labels on Google Cloud) every resource with an owner and project, so cost can be traced.
- Set **budgets and alerts**; an alert warns you but does not stop spending. Check the current pricing pages for real figures.

## Worked scenario: a private app server behind a load balancer

1. A virtual network with a public and a private subnet in each of two zones.
2. The load balancer in the public subnets, listening on 443 with a certificate.
3. The app servers in the private subnets, in an autoscaling group, with no public IP addresses.
4. The app servers' security group allows the app port (8000 for the portfolio app) only from the load balancer's security group.
5. The private route table sends `0.0.0.0/0` to a NAT gateway in a public subnet, so servers can download updates.
6. Admin access without SSH from the internet: AWS Systems Manager Session Manager, Azure Bastion, or Identity-Aware Proxy on Google Cloud.
7. A role on the servers for any cloud API calls, so there are no keys on disk.

Then a trade-off: NAT gateways charge by the hour and for data processed, so check the pricing; for traffic to the provider's own services, private endpoints can avoid the NAT path.

## Try it

1. In your `career-kit` repository, create `notes/cloud-scenario.md`.
2. Write the seven steps above in your own words for the provider you know best.
3. Add a small Mermaid flowchart: users, load balancer, app servers, NAT gateway, internet.
4. Say the answer out loud in under three minutes.

## Common mistakes

- Naming services without explaining the idea behind them.
- Giving a private server a public IP address to "fix" updates.
- Saying a security group can deny traffic, or that network ACLs are stateful.
- Putting long-lived access keys on a server instead of a role.
- Treating a budget alert as a spending cap.

## Key terms

- **Least privilege:** only the permissions a person or workload needs.
- **Subnet:** a range of addresses within a virtual network.
- **NAT gateway:** lets private resources start outbound connections without being reachable from the internet.
- **Stateful firewall:** allows return traffic automatically.
- **Availability zone:** an isolated location within a region.
- **Right-sizing:** matching resource size to real usage.
