# Hybrid and multi-cloud connectivity: Site-to-Site VPN, Direct Connect, MACsec and Client VPN

A bank moves its customer database to AWS. Its office systems must still reach it, compliance says every byte between the data centre and AWS must be encrypted, and staff who work from home need access too. AWS gives you three main ways to connect: Site-to-Site VPN, Direct Connect and Client VPN. Each has a different answer to the question "is this encrypted?", and that answer is a favourite exam trap.

## AWS Site-to-Site VPN

A Site-to-Site VPN connects your network to AWS over the internet using **IPsec**, which encrypts and authenticates the traffic.

- On your side, a **customer gateway** device (a router or firewall) terminates the tunnels.
- On the AWS side, the connection ends at a **virtual private gateway** (for one VPC) or an **AWS Transit Gateway** (for many VPCs).
- Every connection has **two tunnels** to different AWS endpoints, for redundancy. Configure both.
- Routing can be static or dynamic with BGP.
- It is quick to set up and **encrypted by default**, but its performance depends on the internet path.

## AWS Direct Connect

Direct Connect is a private connection from your network to AWS through a Direct Connect location. It gives more consistent latency and bandwidth than the internet.

- **Virtual interfaces** carry the traffic: a private virtual interface to a VPC, a transit virtual interface to a Transit Gateway (through a Direct Connect gateway), or a public virtual interface to AWS public endpoints.
- Direct Connect is **private, but not encrypted by default**. Private does not mean encrypted.
- To encrypt it, you have two options:
  - **MACsec** (IEEE 802.1AE) encrypts at layer 2, between your router and the AWS device. It works on **dedicated connections** at supported speeds and locations, not on hosted connections. Check the current documentation for the details.
  - An **IPsec VPN over Direct Connect** runs Site-to-Site VPN tunnels across the Direct Connect link. With a Transit Gateway you can use private IP addresses for the tunnels, so the traffic never touches the internet.
- A new Direct Connect link takes time to order and install, often weeks. A Site-to-Site VPN is a common **backup** path.

## AWS Client VPN

Client VPN is a managed remote-access VPN for people, based on **OpenVPN**. Users run an OpenVPN-compatible client on their laptops.

- **Authentication**, one or a combination of:
  - **mutual certificate** authentication;
  - **Active Directory** authentication through AWS Directory Service;
  - **SAML-based federated** authentication, for example with IAM Identity Center or another identity provider.
- **Authorization rules** say which networks each group can reach, for example "the finance group may reach `10.0.2.0/24`".
- **Security groups** on the endpoint's network interfaces limit what clients can reach in the VPC.
- **Connection logs** go to CloudWatch Logs. A **client connect handler** (a Lambda function) can run extra checks before a connection is allowed.
- **Split tunnel** sends only VPC traffic through the VPN, which reduces load; full tunnel sends everything.

## Routing, segmentation and logging

Hybrid links are part of your network, so segment them like any other connection:

- Attach VPN and Direct Connect links to a **Transit Gateway** and give them their own route table. Decide which VPCs on-premises networks can reach. A link from a partner should not see your whole estate.
- Filter the BGP routes you accept and advertise.
- Log it: VPC Flow Logs, Transit Gateway Flow Logs and Site-to-Site VPN tunnel logs in CloudWatch Logs.
- For another cloud provider, the usual pattern is a Site-to-Site VPN between the two providers' VPN gateways, or a private interconnect through a partner. Treat it as untrusted until your rules say otherwise.

## Choosing

| Need | Choose |
|---|---|
| Encrypted link this week, modest bandwidth | Site-to-Site VPN |
| Consistent high bandwidth, low latency | Direct Connect |
| Direct Connect that must be encrypted | Direct Connect with MACsec, or VPN over Direct Connect |
| Resilient and cost-aware | Direct Connect with Site-to-Site VPN as backup |
| Remote staff on laptops | Client VPN (or AWS Verified Access for app-level access) |

Check the current pricing pages: Direct Connect charges for port hours and data out, and VPN and Client VPN charge per connection hour.

## Worked example

The bank from the start:

1. A dedicated Direct Connect connection runs to a Transit Gateway through a Direct Connect gateway. **MACsec** is enabled on it, so the link is encrypted at layer 2.
2. A Site-to-Site VPN to the same Transit Gateway is the backup path. Its traffic is already encrypted with IPsec.
3. The on-premises attachments use their own Transit Gateway route table, which reaches only the database VPC.
4. Staff at home use Client VPN with SAML authentication, and an authorization rule lets only the database team reach the database subnet:

```bash
aws ec2 authorize-client-vpn-ingress \
  --client-vpn-endpoint-id cvpn-endpoint-0123456789abcdef0 \
  --target-network-cidr 10.0.2.0/24 \
  --access-group-id <identity-provider-group-id>
```

## Try it

Creating VPN resources costs money per hour, so this is a read-only look.

1. In the console in us-east-1, open **VPC > Virtual private network (VPN) > Site-to-Site VPN connections** and choose **Create VPN connection**. Read the target gateway options and the tunnel options, including the encryption and integrity algorithms. Choose **Cancel**.
2. Open **VPC > Client VPN endpoints > Create Client VPN endpoint**. Read the authentication options and the connection logging section. Choose **Cancel**.
3. Nothing was created, so there is nothing to clean up.

## Exam tips

- Direct Connect is **not encrypted** by default. For encryption, choose MACsec (dedicated connections) or a VPN over Direct Connect.
- "Quickest encrypted connection" points to Site-to-Site VPN. "Consistent performance" points to Direct Connect.
- Client VPN authenticates with certificates, Active Directory or SAML. Authorization rules then limit which networks each group can reach.
- Give hybrid attachments their own Transit Gateway route table to limit what on-premises networks can reach.

## Key terms

- **IPsec**: a protocol suite that encrypts and authenticates IP traffic in tunnels.
- **Customer gateway**: your side of a Site-to-Site VPN.
- **Virtual interface**: a logical connection that carries traffic over Direct Connect.
- **MACsec**: layer 2 encryption between directly connected devices.
- **Authorization rule**: a Client VPN rule that grants a group access to a network.
