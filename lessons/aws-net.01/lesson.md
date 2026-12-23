# Security groups and network ACLs: stateful vs stateless filtering

A web server in a private subnet can reach its database. Requests arrive, but the replies never come back, and the application times out. The security group looks right. The problem is one line in a network ACL that nobody thought about: the rule for return traffic. To fix problems like this quickly, you need to know how the two VPC firewalls differ.

## Two firewalls at two places

A packet that enters a subnet meets two checks:

1. The **network ACL** (NACL) at the subnet border.
2. The **security group** at the network interface (ENI) of the instance, container task, Lambda function or database.

Both must allow the traffic. A deny at either point drops it.

| | Security group | Network ACL |
|---|---|---|
| Applies to | Network interfaces (ENIs) | Subnets |
| State | Stateful: return traffic is allowed automatically | Stateless: return traffic needs its own rule |
| Rules | Allow only | Allow and deny |
| Evaluation | All rules together | In number order, first match wins |
| Sources | CIDR ranges, prefix lists, other security groups | CIDR ranges only |

## Security groups: the stateful door

A security group remembers connections. If an inbound rule lets a client in on TCP port 443, the reply goes back out without any outbound rule. The same works the other way: an outbound request from the instance gets its reply back in.

Key behaviour:

- **Allow rules only.** You cannot write a deny. Anything not allowed is dropped.
- **Several groups per interface.** Their rules are combined.
- **Reference another security group** as a source. "Allow TCP 5432 from the web tier's group" means any interface with that group can connect, whatever its IP address. This scales better than IP ranges when instances come and go.
- **Prefix lists** group CIDR blocks under one name, including AWS-managed lists for some services.
- **A new security group** has no inbound rules and allows all outbound traffic.
- **The default security group** of a VPC allows inbound traffic from other members of the same group and all outbound traffic. Good practice is to remove its rules and not use it.
- **Removing a rule does not cut tracked connections** that are already open. They continue until they close or time out.

## Network ACLs: the stateless border

A network ACL checks every packet on its own, in both directions. It has a numbered list of rules for inbound traffic and another for outbound traffic. Rules are checked from the lowest number up, and the first match decides. A final `*` rule denies anything that matched nothing.

- Each subnet has exactly one NACL. One NACL can serve many subnets.
- **The default NACL** allows all inbound and outbound traffic.
- **A new custom NACL** denies everything until you add rules.
- Because a NACL is stateless, return traffic needs a rule too. Replies go to the client's **ephemeral port**, a temporary high port the client chose. Operating systems use different ranges, so a common rule allows TCP **1024 to 65535** for return traffic.

NACLs are useful for broad subnet-level rules, and for explicit denies, such as blocking a known bad IP range. Security groups do the detailed, per-workload work.

## Troubleshooting with both

Ask three questions in order:

1. Does the NACL on the **source** subnet allow the request out and the reply in?
2. Does the NACL on the **destination** subnet allow the request in and the reply out?
3. Does the destination's security group allow the request in?

VPC Flow Logs help here. A `REJECT` record for the request points to a security group or a NACL. A request that is accepted while its replies are rejected is the classic sign of a NACL missing its ephemeral-port rule, because a security group never blocks a reply.

## Worked example

A web tier in `10.0.1.0/24` talks to PostgreSQL in a database subnet `10.0.2.0/24`.

The database security group allows only the web tier's security group:

```bash
aws ec2 authorize-security-group-ingress \
  --group-id sg-0db1111111111111a \
  --protocol tcp --port 5432 \
  --source-group sg-0web222222222222b
```

The database subnet has a custom NACL. Inbound rule 100 allows TCP 5432 from `10.0.1.0/24`. Connections still time out, because there is no outbound rule for the replies. This entry fixes it:

```bash
aws ec2 create-network-acl-entry \
  --network-acl-id acl-0abc333333333333c \
  --egress --rule-number 100 \
  --protocol tcp --port-range From=1024,To=65535 \
  --cidr-block 10.0.1.0/24 --rule-action allow
```

The web subnet's NACL needs the mirror image: TCP 5432 out to `10.0.2.0/24`, and ephemeral ports in from it.

## Managing at scale

- **AWS Firewall Manager** applies security group policies across an AWS Organizations organization. It can push common groups, audit groups for rules that are too open, and find unused or redundant groups.
- **Shared VPCs** let several accounts place resources in subnets owned by one account. The VPC owner can share security groups with participant accounts, so everyone uses the same reviewed groups.

## Try it

Run these in AWS CloudShell in us-east-1. Creating a security group costs nothing.

1. Find your default VPC: `aws ec2 describe-vpcs --filters Name=is-default,Values=true --query 'Vpcs[0].VpcId' --output text`
2. Create a group: `aws ec2 create-security-group --group-name demo-web-sg --description "Demo web group" --vpc-id <vpc-id>`. Note the `GroupId`.
3. Look at its rules: `aws ec2 describe-security-groups --group-ids <group-id>`. You will see no inbound rules and one outbound rule allowing all traffic.
4. In the console, open **VPC > Network ACLs**, select the default VPC's NACL and read its inbound and outbound rules, including the `*` rule.
5. Clean up: `aws ec2 delete-security-group --group-id <group-id>`

## Exam tips

- Replies blocked but requests allowed: look for a NACL missing an ephemeral-port rule. A security group never blocks return traffic.
- To block one IP address or range explicitly, use a NACL deny rule (or AWS WAF for web traffic). Security groups cannot deny.
- Prefer security group references over IP ranges between tiers. They keep working when instances are replaced.
- Removing a security group rule does not end connections that are already tracked.

## Key terms

- **Stateful**: remembers a connection and allows its return traffic automatically.
- **Stateless**: checks each packet on its own, so both directions need rules.
- **Ephemeral port**: a temporary high port a client uses for one connection.
- **ENI**: elastic network interface, where a security group attaches.
- **Prefix list**: a named set of CIDR blocks that rules can reference.
