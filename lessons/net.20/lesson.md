# VPNs and tunnels: IPsec, WireGuard, site-to-site and remote access

Your company's office runs a finance system on `10.10.0.0/16`, and your new app in the cloud runs on `10.20.0.0/16`. The two must talk privately, and you have no cable between them, only the public internet. A **virtual private network (VPN)** solves this by building an encrypted tunnel across the internet.

A VPN is like a sealed armoured van on a public motorway. Everyone can see the van, nobody can see inside, and it delivers between two private car parks.

## Tunnels: encapsulation again

A **tunnel** wraps each packet inside another packet. The inner packet keeps its private addresses, such as `10.10.4.20` to `10.20.1.15`. The outer packet carries the public addresses of the two VPN endpoints, so the internet can route it. In a VPN the inner packet is also **encrypted** and protected against changes. At the far end, the VPN gateway removes the outer packet, decrypts the inner one and forwards it on the private network.

## Site-to-site and remote access

| Site-to-site VPN | Remote-access VPN |
|---|---|
| Joins two **networks** | Joins one user's **device** to a network |
| Office or data centre to a cloud network | A laptop at home to the company network |
| Gateways at both ends, always on | A client app, on when the user needs it |

## IPsec

**IPsec** is the standard for site-to-site VPNs, and the cloud VPN gateways use it: **AWS Site-to-Site VPN**, **Azure VPN Gateway** and **Cloud VPN** (HA VPN) on Google Cloud.

- **IKE** (Internet Key Exchange) authenticates the two ends and negotiates keys. It uses **UDP 500**.
- **ESP** (Encapsulating Security Payload) carries the encrypted traffic.
- When there is NAT on the path, both are carried over **UDP 4500** (NAT traversal).

Tunnels come in two styles:

- **Route-based**: the tunnel is an interface, and routes decide what goes into it. Routes can be static or learned with **BGP** (Border Gateway Protocol), so each side announces its own ranges and failover is automatic.
- **Policy-based**: a list of source and destination ranges decides what is encrypted. Simpler, but harder to change and to make redundant.

Prefer route-based tunnels with BGP for cloud connections.

## WireGuard

**WireGuard** is a small, modern VPN protocol. Each peer has a **key pair**, and peers know each other by public key. It runs over UDP. The `AllowedIPs` setting does two jobs: it is the **routing table** (traffic to these ranges goes to this peer) and the **access list** (packets from this peer are accepted only from these ranges). Many remote-access products and mesh VPNs are built on it.

## Worked example: a WireGuard client

```ini
# wg genkey | tee laptop.key | wg pubkey > laptop.pub

[Interface]
PrivateKey = <contents of laptop.key>
Address = 10.8.0.2/32

[Peer]
PublicKey = <the gateway's public key>
Endpoint = vpn.example.com:51820
AllowedIPs = 10.8.0.0/24, 10.20.0.0/16
PersistentKeepalive = 25
```

Save it as `/etc/wireguard/wg0.conf` and start it with `sudo wg-quick up wg0`. The laptop sends traffic for `10.8.0.0/24` and `10.20.0.0/16` through the tunnel to `vpn.example.com`, and everything else goes out normally. `PersistentKeepalive` sends a small packet every 25 seconds so NAT devices keep the path open. `sudo wg show` lists the peer and the time of the latest handshake, which is the first thing to check when a tunnel seems dead.

## Design points

- **Two tunnels**, to two gateway addresses, for redundancy. Cloud VPN services offer two tunnel endpoints for this; use both.
- **Non-overlapping address ranges**. If the office and the cloud both use `10.0.0.0/16`, routing can't tell them apart. Plan ranges before you connect.
- **MTU and MSS clamping**. Tunnel headers make the usable packet size smaller. Large packets get dropped, so small requests work and big ones hang. Lower the MTU on the tunnel or **clamp the TCP MSS** (the largest TCP payload) to the value your provider recommends.
- **Monitor tunnel state**: alarm when a tunnel or its BGP session goes down, not when users complain.

## When a VPN isn't enough

A VPN rides on the internet, so its bandwidth and latency vary. For steady, high bandwidth, use a **dedicated private connection**: **AWS Direct Connect**, **Azure ExpressRoute** or **Cloud Interconnect**. These are private links but are not encrypted by default, so some teams also run IPsec over them. Many designs keep a VPN as the backup path.

## Try it

1. On a Linux machine, install the WireGuard tools (`sudo apt install wireguard-tools` on Debian or Ubuntu).
2. Run `wg genkey | tee test.key | wg pubkey > test.pub` and look at both files: one private key, one public key.
3. Read the config above and say, for each `AllowedIPs` range, which traffic would enter the tunnel.
4. Clean up: `rm test.key test.pub`.

## Common mistakes

- Building one tunnel and calling it production.
- Connecting networks whose address ranges overlap.
- Ignoring MTU, then chasing "random" hangs on large transfers.
- Setting `AllowedIPs = 0.0.0.0/0` on a client by accident, which sends all its traffic through the tunnel.

## Key terms

- **Tunnel**: a packet carried inside another packet.
- **IPsec**: the standard VPN protocol suite, with IKE for keys and ESP for traffic.
- **BGP**: the routing protocol that lets each side announce its ranges.
- **WireGuard**: a small VPN protocol based on key pairs.
- **MSS clamping**: lowering the largest TCP payload so packets fit the tunnel.
