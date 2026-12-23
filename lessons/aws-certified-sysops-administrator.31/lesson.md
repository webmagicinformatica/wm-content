# A method for connectivity problems: routes, security groups, NACLs, NAT, Transit Gateway and hybrid links

"It doesn't connect" is the most common network ticket, and the most tempting one to fix by guessing: open a security group to `0.0.0.0/0`, add a route, restart something. Guessing creates security holes and rarely finds the real cause. A calm method works better: read the symptom, then walk the path from source to destination, checking each hop in both directions.

## Step 1: read the symptom

| Symptom | What it usually means | Look at |
|---|---|---|
| **Timeout** (no answer at all) | Packets are dropped silently: filtering or routing | Security groups, network ACLs, route tables, gateways |
| **Connection refused** | The packet arrived, but nothing listens on that port, or the host's firewall rejects it | The application, its port, the OS firewall |
| **Name not resolved** | DNS, not the network path | Records, private hosted zone associations, Resolver rules |

Security groups and network ACLs never send "refused"; they drop. So a refusal tells you the network path is fine. Test with tools that show the difference:

```bash
dig db.internal.example.com +short     # does the name resolve?
nc -zv -w 5 10.0.2.25 5432             # timeout, refused or succeeded?
curl -v --max-time 5 http://10.0.2.25/ # for HTTP services
sudo ss -tlnp | grep 5432              # on the server: is anything listening?
```

## Step 2: walk the path

For a timeout, check each hop from source to destination, and then the way back:

1. **The instance itself**: the OS firewall (iptables, firewalld, Windows Firewall) and whether the service listens on the right address and port.
2. **Security groups at both ends**: outbound on the source (usually open by default) and inbound on the destination, for the right protocol, port and source (an address range or the source's security group).
3. **Network ACLs at both subnets, both directions**: the request needs an allow, and so does the **response on ephemeral ports** (1024 to 65535). Missing outbound ephemeral rules are the classic cause.
4. **Route tables**: a route from the source subnet to the destination, and a **return route** from the destination subnet back.
5. **Gateways**: an internet gateway attached, a NAT gateway working, a transit gateway or VPN up.

Two tools speed this up: **VPC Reachability Analyzer** checks the configuration of the whole path and names the blocking component, and **VPC Flow Logs** show REJECT records for traffic that was actually dropped.

## NAT gateway problems

Private instances cannot reach the internet when:

- the NAT gateway was created in a **private subnet** (it must be in a public subnet with a route to the internet gateway);
- the private subnet's route table has **no `0.0.0.0/0` route** to the NAT gateway;
- a public NAT gateway has **no Elastic IP address**, or the NAT gateway is in a failed state;
- network ACLs on the NAT gateway's subnet block the traffic or the ephemeral-port responses.

## Transit Gateway problems

- The VPC attachment is **not associated** with the transit gateway route table you expect, or the destination's routes are **not propagated** into that table.
- The VPC route tables have **no route to the transit gateway** for the remote range, or the remote VPC has **no return route**.
- The attachment has no subnet in the Availability Zone of the instance. Attach a subnet in every zone you use.
- Traffic passes through a stateful firewall in an inspection VPC and replies come back through another zone: turn on **appliance mode** on that VPC attachment.

## VPN and Direct Connect problems

- **Tunnel down**: check the `TunnelState` metric and the VPN logs for IKE or IPsec negotiation errors, mismatched settings or a changed public IP on the customer gateway.
- **Routes not advertised**: with BGP, the on-premises router does not advertise the prefix, or the AWS side does not propagate it into route tables. With static routing, the prefix was never added.
- **Overlapping CIDRs**: the on-premises network uses the same range as the VPC; traffic cannot be routed until one side changes or a private NAT gateway translates it.
- **MTU**: tunnels and some links have a smaller maximum packet size. Small requests work but large transfers hang. Lower the MTU or enable TCP MSS clamping on the customer device.
- **Direct Connect**: check the connection and BGP session state, and that the virtual interface is attached to the right gateway.

## Private connectivity problems

- **Interface endpoints**: private DNS off (clients resolve the public address), or the endpoint's security group does not allow 443 from the client.
- **Endpoint policies** or bucket policies with `aws:SourceVpce` deny the request.
- **VPC peering**: a route missing on one side, security groups that do not allow the peer's range, or an expectation of transitive routing.

## Worked example

An instance in VPC A cannot reach a server in the data centre at `192.168.20.10` over Transit Gateway and a VPN. `nc` times out. Reachability Analyzer cannot follow the path into the data centre, so you walk it: the VPC A route table sends `192.168.0.0/16` to the transit gateway; the transit gateway route table has a propagated route to the VPN attachment; `TunnelState` is 1. Flow logs on the instance show the request ACCEPTed but no reply. On-premises, the router has no route back to VPC A's range: BGP was not advertising it to the data centre's core. Adding the return route fixes it.

## Try it

1. On any instance you can reach with Session Manager, run `nc -zv -w 5 example.com 443` and then `nc -zv -w 5 127.0.0.1 9999`. Compare "succeeded" with "refused".
2. Write down the hops between two of your own subnets and the rules that apply at each.
3. Nothing to clean up.

## Exam tips

- Timeout means filtering or routing; refused means nothing listening.
- Network ACLs are stateless: allow the response on ephemeral ports.
- A NAT gateway must be in a public subnet; private subnets route `0.0.0.0/0` to it.
- Transit Gateway needs associations, propagations, VPC routes and return routes.
- Large transfers hanging over a VPN suggests MTU; routes missing suggests BGP advertisement.

## Key terms

- **Timeout**: no response, usually because packets were dropped.
- **Connection refused**: the host answered that nothing accepts connections on the port.
- **Return route**: the route the response needs to get back.
- **Appliance mode**: keeps a flow's two directions in one zone through a transit gateway.
- **MTU**: the largest packet a link carries without fragmenting.
