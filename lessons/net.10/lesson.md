# UDP and QUIC: when not to use TCP

Your DNS lookups, your video calls, your WireGuard VPN and, more and more, your web traffic don't use TCP at all. They use **UDP**, a much simpler transport. And the newest version of HTTP, HTTP/3, runs on **QUIC**, a protocol built on top of UDP. If a firewall rule, a health check or a test treats everything as TCP, these quietly break.

TCP is registered post with signatures at every step. UDP is a postcard: cheap and fast, and if it matters whether it arrived, you ask.

## What UDP does and doesn't do

Because there is no connection to set up or tear down, UDP is light: a busy DNS server answers huge numbers of small questions without holding state for each one.

UDP sends independent **datagrams**, each with a source port, a destination port, a length and a checksum. That's almost all:

- **No handshake**: the first packet already carries data.
- **No delivery guarantee**: a lost datagram is simply gone.
- **No ordering**: datagrams can arrive out of order.
- **No connection state** at the endpoints.

The application decides what to do about loss. For a DNS query, the client just asks again after a short wait. For a voice call, a lost packet is better skipped than delivered late.

## Where UDP is used

| Protocol | Port | Why UDP |
|---|---|---|
| DNS | 53 | One small question, one small answer |
| NTP (time) | 123 | Tiny, frequent, time-sensitive |
| DHCP | 67 and 68 | A machine with no address yet asks for one |
| Syslog | 514 | Fire-and-forget log lines |
| WireGuard, IPsec NAT traversal | 51820 (WireGuard's usual port), 500 and 4500 | Tunnels carry their own reliability inside |
| Voice, video, games | various | Late data is useless |
| QUIC (HTTP/3) | 443 | A modern transport built in user space |

DNS also uses TCP on port 53 for large answers and zone transfers, so firewall rules for DNS need both.

## QUIC and HTTP/3

**QUIC** builds reliable, encrypted streams on top of UDP, with **TLS 1.3 built in**:

- **Faster setup**: the transport and encryption handshakes are combined, so a new connection needs one round trip, and a repeat visit can send data immediately.
- **No head-of-line blocking between streams**: in HTTP/2 over TCP, one lost packet holds up every request on the connection. In QUIC, it holds up only its own stream.
- **Connection migration**: a phone moving from Wi-Fi to mobile data keeps the same QUIC connection, because connections are identified by an ID, not by the 4-tuple.

- **Little visible to middle boxes**: QUIC encrypts almost everything, including much of its own header, so firewalls and proxies see far less than with TCP. That is by design.

**HTTP/3** is HTTP over QUIC. Browsers and big CDNs use it widely.

## What this means in operations

- **Allow UDP 443** as well as TCP 443 if you want HTTP/3. If UDP is blocked, browsers fall back to HTTP/2 over TCP, so nothing breaks, but users lose the benefit.
- **Stateless filters** (such as AWS network ACLs) need rules for UDP replies too. Stateful firewalls track UDP "connections" by timing out flows.
- **Load balancers**: layer 4 load balancers can forward UDP (for example AWS Network Load Balancer), while many layer 7 ones speak only TCP to backends.
- **Health checks for UDP services** are harder: there is no handshake to test, so use the real protocol or a separate TCP or HTTP health endpoint.

## Testing UDP

`nc -u` sends and receives UDP datagrams, but "no reply" proves very little: a working UDP service may not answer junk, and a blocked one looks the same. Test with the real protocol instead:

```bash
dig @10.0.0.2 example.com          # DNS over UDP
dig @10.0.0.2 example.com +tcp     # the same over TCP
curl --http3 -I https://example.com   # needs a curl built with HTTP/3 support
```

## Try it

1. Run `dig example.com` and note "Query time" and "SERVER"; the query went over UDP port 53.
2. In one terminal run `sudo tcpdump -n -i any udp port 53`, and in another run `dig example.com` to see one datagram out and one back.
3. Run `dig example.com +tcp` while capturing `tcp port 53` and compare: a handshake appears first.

Nothing is created, so there is nothing to clean up.

## Common mistakes

- Opening only TCP 53 for DNS, or only UDP 53.
- Treating silence from `nc -u` as proof that a UDP port is closed.
- Putting a UDP service behind a load balancer that only forwards TCP.
- Blocking UDP 443 and wondering why HTTP/3 never shows up in your metrics.

## Key terms

- **Datagram**: one independent UDP message.
- **QUIC**: a reliable, encrypted transport over UDP, with TLS 1.3 built in.
- **HTTP/3**: HTTP carried over QUIC.
- **Head-of-line blocking**: one lost packet delaying everything queued behind it.
- **Connection migration**: keeping a connection when the client's address changes.
