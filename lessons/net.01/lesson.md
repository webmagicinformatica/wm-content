# How data moves: packets, layers, encapsulation and the TCP/IP model

You open `https://shop.example.com` and a page appears. Between your browser and the server, your request was cut into pieces, wrapped in several labels, passed from router to router and unwrapped again at the other end. Engineers describe that journey in **layers**, and they use the layer names all the time: "it's a layer 4 load balancer", "that's a layer 7 problem". This lesson gives you that vocabulary.

Think of sending a parcel. The gift goes in a box labelled with the room number. The box goes in a crate with the street address. The crate rides on a lorry that only knows the next depot. Each label serves a different person on the way, and nobody needs to open the gift to deliver it.

## Packets, not streams

A network doesn't send your data as one long piece. It splits it into **packets**, typically up to about 1,500 bytes each. Every packet carries the source and destination addresses, so each one can be forwarded on its own, **hop by hop**, by routers that look only at the destination address. Packets of the same request may even take different paths and arrive out of order; the receiving computer puts them back together.

## The TCP/IP model and the layer numbers

The internet is built on the **TCP/IP model**, which has four layers. People still use the numbers from the older seven-layer **OSI model**, so you need both:

| TCP/IP layer | OSI number people say | What it does | Its address | Examples |
|---|---|---|---|---|
| Application | Layer 7 | The conversation programs have | Names and URLs | HTTP, DNS, SSH |
| Transport | Layer 4 | Delivers data to the right program | Port | TCP, UDP |
| Internet | Layer 3 | Moves packets between networks | IP address | IPv4, IPv6, routers |
| Link | Layer 2 | Moves frames on one local network | MAC address | Ethernet, Wi-Fi, switches |

OSI layers 5 and 6 (session and presentation) are folded into the application layer in practice, and layer 1 is the physical cable or radio.

## Encapsulation: envelopes inside envelopes

When your browser sends a request, each layer wraps what it receives from the layer above and adds its own **header**:

1. The application writes the HTTP request.
2. The transport layer puts it in a **TCP segment** (or a UDP datagram) with the source and destination ports.
3. The internet layer puts the segment in an **IP packet** with the source and destination IP addresses.
4. The link layer puts the packet in an **Ethernet frame** with MAC addresses for the next hop only.

Each router on the way removes the frame, reads the IP header, chooses the next hop and puts the packet in a new frame for the next link. The IP addresses stay the same end to end (unless NAT rewrites them); the MAC addresses change at every hop. At the server, the layers peel off the headers in reverse order until the web server receives the HTTP request.

## Why the layers matter in your daily work

The layer names tell you what a device or rule can see:

- A **layer 4 load balancer** sees IP addresses and ports. It can't route by URL path because it never reads HTTP.
- A **layer 7 load balancer** reads HTTP, so it can route `/api` to one group of servers and `/images` to another.
- **Security groups** and most cloud firewall rules filter on addresses, protocols and ports: layers 3 and 4.
- A **web application firewall (WAF)** inspects HTTP requests: layer 7.

When something fails, the layers also give you an order to check things in: can packets reach the host (layer 3), is the port open (layer 4), does the application answer (layer 7)?

## MTU: how big a packet can be

The **maximum transmission unit (MTU)** is the largest packet a link carries without splitting it. The Ethernet default is 1,500 bytes. Tunnels and VPNs add their own headers around each packet, so the usable MTU inside a tunnel is smaller. If a packet is too big and can't be fragmented, it is dropped, and the symptom is odd: small requests work and large ones hang. Some clouds allow **jumbo frames** of up to 9,001 bytes between machines inside the same network, but traffic leaving that network falls back to 1,500 bytes or less.

## Worked example

Your laptop at `192.168.1.20` asks `https://shop.example.com` at `203.0.113.10` for a page:

- Layer 7: `GET /cart HTTP/1.1`, `Host: shop.example.com` (inside TLS).
- Layer 4: TCP from port 51834 (a temporary client port) to port 443.
- Layer 3: IP from `192.168.1.20` to `203.0.113.10`. On a home network, the router's NAT rewrites the source address before the packet goes out.
- Layer 2: an Ethernet or Wi-Fi frame from your laptop's MAC address to your home router's MAC address.

At the next router, the frame is replaced; the IP packet and everything inside it travel on.

## Try it

1. On Linux or macOS, run `ip addr` (Linux) or `ifconfig` (macOS) and find your MAC address (`link/ether` or `ether`) and your IP address (`inet`).
2. Run `ip route` (Linux) or `netstat -rn` (macOS) and note your default gateway: the next hop for everything outside your network.
3. Run `ip link` (Linux) and read the `mtu` value on your main interface; it is usually 1500.

Nothing is created, so there is nothing to clean up.

## Common mistakes

- Thinking the MAC address travels end to end. It is replaced at every router; only the IP addresses (and ports) travel end to end.
- Expecting a layer 4 device to route by URL or header. It can't see them.
- Treating a hanging large download over a VPN as an application bug before checking the MTU.
- Mixing up the models: "layer 3" always means the IP layer, whichever model someone learned.

## Key terms

- **Packet**: a small unit of data with addresses, forwarded on its own.
- **Encapsulation**: each layer wrapping the data from the layer above in its own header.
- **Segment, packet, frame**: the names of the unit at the transport, internet and link layers.
- **Hop**: one step from one router or device to the next.
- **MTU**: the largest packet a link carries without fragmenting it.
