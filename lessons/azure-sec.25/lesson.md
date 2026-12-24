# Securing VPN connections: IPsec and IKE policies, point-to-site with Microsoft Entra ID authentication

An auditor asks two questions about your VPN. Which encryption algorithms does the site-to-site tunnel to the head office use? And when an employee leaves, how fast can you stop their laptop from connecting? If the answers are "whatever the defaults are" and "when the certificate expires", the VPN needs work. Azure VPN Gateway lets you pin strong cryptography on tunnels and tie remote access to Microsoft Entra ID, with MFA and Conditional Access.

## Choosing the gateway

- Use a **route-based** VPN gateway. Policy-based gateways are limited to the Basic SKU, one tunnel and IKEv1.
- Use the **zone-redundant AZ SKUs** (**VpnGw1AZ** to **VpnGw5AZ**) for new gateways. The non-AZ VpnGw1 to VpnGw5 SKUs are being migrated to AZ SKUs and shouldn't be used for new gateways, and the old Standard and High Performance SKUs are retired.
- The **Basic** SKU is for dev-test only: no BGP, no custom IPsec/IKE policy, no RADIUS, no OpenVPN, and limited support.
- New gateways use a **Standard SKU public IP address**.

## Site-to-site: pin the cryptography

A site-to-site connection joins the gateway to a **local network gateway**, which describes the on-premises device's public IP address and address ranges (or its BGP peer). The two sides share a **pre-shared key**: make it long and random, and rotate it.

By default, Azure offers a broad set of algorithms so most devices connect. For compliance, apply a **custom IPsec/IKE policy** to the connection so only the algorithms you choose are accepted:

| Setting | Strong choice |
|---|---|
| IKE version | **IKEv2** |
| IKE (phase 1) encryption and integrity | **AES256** and **SHA256** (or stronger) |
| DH group | **DHGroup14** or higher, or **ECP256** / **ECP384** |
| IPsec (phase 2) encryption and integrity | **GCMAES256** (both) or AES256 with SHA256 |
| PFS group | **PFS2048**, **ECP256** or higher, not None |

When the on-premises device is policy-based, enable **policy-based traffic selectors** on the connection so a route-based gateway can still connect to it. **BGP** exchanges routes dynamically and is supported on all SKUs except Basic.

```bash
az network vpn-connection ipsec-policy add -g rg-net --connection-name cn-hq \
  --ike-encryption AES256 --ike-integrity SHA256 --dh-group DHGroup14 \
  --ipsec-encryption GCMAES256 --ipsec-integrity GCMAES256 --pfs-group PFS2048 \
  --sa-lifetime 27000 --sa-max-size 102400000
```

The on-premises device must be configured with matching settings, or the tunnel won't come up.

## Point-to-site: authentication

Point-to-site (P2S) connects individual devices. Choose how users prove who they are:

- **Microsoft Entra ID**: users sign in with their Entra account. It works only with the **OpenVPN** tunnel type and the **Azure VPN Client**. New configurations use the **Microsoft-registered app ID** for Azure VPN, so you don't register an app yourself. Because the sign-in is an Entra sign-in, you can apply **MFA** and **Conditional Access**, such as requiring a compliant device, targeted at the Azure VPN app.
- **Certificates**: you upload a trusted root certificate; each client has a client certificate issued from it.
- **RADIUS**: the gateway passes authentication to a RADIUS server, often to reuse existing on-premises MFA. Not on Basic.

You can enable more than one method on a gateway.

### Tunnel types and the address pool

- **OpenVPN** (TLS-based, works through most firewalls; needed for Entra ID authentication), **IKEv2** (native on many devices), **SSTP** (Windows only, legacy).
- The **client address pool** is a private range that the gateway hands out to connected clients. It mustn't overlap with your virtual networks or on-premises ranges.

### Split or forced tunnelling

By default P2S uses **split tunnelling**: only traffic for Azure and advertised routes goes through the tunnel; the rest goes straight to the internet. To send all client traffic through Azure for inspection, advertise a default route (forced tunnelling), and make sure a firewall in Azure handles that internet traffic.

## Revoking access and watching the logs

- **Certificates**: add the client certificate's thumbprint to the gateway's **revoked certificates** list; the device can no longer connect.
- **Entra ID**: disable the user, remove them from the group allowed to use the Azure VPN app, or block them with Conditional Access. Revoke their sessions so existing tokens stop working.
- **Diagnostic logs** to Log Analytics: **GatewayDiagnosticLog** (configuration events), **TunnelDiagnosticLog** (tunnel up and down), **RouteDiagnosticLog**, **IKEDiagnosticLog** (IKE negotiation, useful when policies don't match) and **P2SDiagnosticLog** (point-to-site connections and authentication).

## ExpressRoute isn't encrypted by default

ExpressRoute is a **private** connection that doesn't cross the internet, but traffic on it **isn't encrypted** by default. To encrypt it:

- **MACsec** encrypts at layer 2 between your routers and Microsoft's edge routers, on **ExpressRoute Direct** ports.
- **IPsec over ExpressRoute**: a VPN tunnel that runs over ExpressRoute private peering for end-to-end encryption.

## Worked example

Contoso runs a **VpnGw2AZ** gateway in `vnet-hub`.

1. The head-office tunnel `cn-hq` gets the custom IPsec/IKE policy shown above, with a 64-character pre-shared key held in Key Vault.
2. P2S is configured with **OpenVPN**, client pool `172.16.200.0/24` and **Microsoft Entra ID** authentication. A Conditional Access policy requires MFA and a compliant device for the Azure VPN app.
3. Diagnostic logs go to the security workspace, with an alert on repeated failures in `IKEDiagnosticLog`.

When an employee leaves, disabling their Entra account and revoking sessions ends their VPN access the same hour.

## Try it

1. In a test virtual network with a **GatewaySubnet**, create a route-based **VpnGw1AZ** gateway (creation takes a long time).
2. Open **Point-to-site configuration**, set **Tunnel type: OpenVPN (SSL)** and **Authentication type: Microsoft Entra ID**, with a test address pool.
3. Download the VPN client profile, import it into the Azure VPN Client and connect with your Entra account.
4. Turn on diagnostic logs and find your connection in `P2SDiagnosticLog`.
5. Clean up: delete the gateway and its public IP address. Gateways are billed per hour.

## Exam tips

- **Microsoft Entra ID** P2S authentication needs **OpenVPN** and the **Azure VPN Client**; it enables MFA and Conditional Access.
- A **custom IPsec/IKE policy** is set per connection; both sides must match.
- New gateways: route-based, **AZ SKUs**; Basic lacks BGP, RADIUS and custom policies.
- ExpressRoute is private but **unencrypted** by default: MACsec on ExpressRoute Direct, or IPsec over ExpressRoute.

## Key terms

- **Local network gateway**: Azure's description of the on-premises VPN device and its ranges.
- **Custom IPsec/IKE policy**: the exact algorithms a connection accepts.
- **Client address pool**: addresses given to point-to-site clients.
- **MACsec**: layer 2 encryption on ExpressRoute Direct.
