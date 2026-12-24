# TCP: ports, the three-way handshake, connection states, resets and timeouts

Three users report three different errors: "connection refused", "connection timed out" and "connection reset by peer". They sound alike, but each points to a different place in the network. Once you know how a TCP connection starts, lives and ends, the error message alone tells you where to look.

A TCP connection is a phone call. You dial, the other side says "hello?", you say "hi, it's me", you talk, and both say goodbye. A refused call is a busy tone; a timeout is a phone that rings forever.

## Ports and connections

A **port** is a 16-bit number that identifies a program on a machine. Servers listen on well-known ports: 22 for SSH, 53 for DNS, 80 and 443 for HTTP and HTTPS, 5432 for PostgreSQL. A client uses a temporary **ephemeral port**; on Linux these come from 32768 to 60999 by default.

A TCP connection is identified by four values, the **4-tuple**: source address, source port, destination address and destination port. That is how one server tells thousands of clients on port 443 apart.

## The three-way handshake

1. The client sends **SYN** ("I'd like to talk; my sequence number starts here").
2. The server replies **SYN-ACK** ("fine; here is mine, and I got yours").
3. The client sends **ACK**. The connection is **established**.

Then both sides send data. Every byte has a **sequence number**, the receiver **acknowledges** what arrived, and anything not acknowledged in time is **retransmitted**. That is how TCP delivers reliably and in order over a network that loses packets.

To close, each side sends **FIN** and acknowledges the other's FIN.

## Connection states you will see

`ss -tan` lists TCP connections with their state:

| State | Meaning | A pile of them usually means |
|---|---|---|
| `LISTEN` | A server is waiting on a port | Normal |
| `SYN-SENT` | A client sent SYN, no answer yet | Something is dropping packets |
| `ESTAB` | Connected (established) | Normal; count them for load |
| `TIME-WAIT` | Closed by this side, waiting a short while | Many short connections; reuse connections |
| `CLOSE-WAIT` | The other side closed; this program hasn't | A bug: the application isn't closing sockets |

## Refused, timed out, reset

- **Connection refused**: the SYN reached the machine, but nothing listens on the port, so the machine answers at once with **RST** (reset). The network path is fine; the program is missing, stopped or on another port or address. (A host firewall set to reject, rather than drop, can also answer with a reset, but cloud security groups and most firewalls drop silently.)
- **Connection timed out**: the SYN got no answer at all. Something on the way, usually a firewall or a missing route, dropped it silently. The client retries a few times and gives up.
- **Connection reset by peer**: the connection was working and then received an RST. Common causes are an idle timeout on a load balancer, NAT gateway or firewall, a proxy closing the connection, or the server process crashing.

## Idle timeouts

Middle boxes forget quiet connections. An AWS NAT gateway drops idle connections after 350 seconds, and an Azure load balancer or NAT Gateway defaults to 4 minutes (configurable). A database connection pool or a long-running API call that stays silent longer than that is cut, and the next packet gets an RST. **TCP keepalives** or application heartbeats shorter than the timeout fix it.

## Throughput and distance

TCP sends only so much unacknowledged data before waiting for acknowledgements (**flow control**), and it slows down when it sees loss (**congestion control**). So a long-distance transfer is slower than the link speed suggests: each round trip takes longer. Parallel connections, larger windows and moving data closer help.

## Worked example

```bash
$ curl -v http://10.0.2.20:8080
*   Trying 10.0.2.20:8080...
* connect to 10.0.2.20 port 8080 from 10.0.1.10 port 51834 failed: Connection refused

$ curl -v --connect-timeout 5 http://10.0.3.30:8080
*   Trying 10.0.3.30:8080...
* Connection timed out after 5001 milliseconds
```

The first server is reachable, but nothing listens on 8080: check the program. The second never answered: check routes and firewall rules on the path.

## Try it

1. Run `ss -tlnp` (with `sudo` to see program names) to list listening TCP ports.
2. Run `curl -v http://127.0.0.1:9` and read the refusal (nothing listens on port 9).
3. Run `sudo tcpdump -n -i any 'tcp[tcpflags] & (tcp-syn|tcp-rst) > 0'` in one terminal and the curl command in another to see the SYN and the RST.

Nothing is created, so there is nothing to clean up.

## Common mistakes

- Opening a firewall rule when the error is "refused": the packet already got through.
- Ignoring a growing number of `CLOSE-WAIT` connections; the fix is in the application code.
- Letting pooled connections sit idle longer than the NAT or load balancer timeout.
- Assuming a slow cross-region transfer means a slow link instead of a long round trip.

## Key terms

- **Port**: a number that identifies a program on a machine.
- **Ephemeral port**: the temporary client port of a connection.
- **Three-way handshake**: SYN, SYN-ACK, ACK.
- **RST**: a reset that ends or refuses a connection at once.
- **Keepalive**: a small periodic packet that keeps an idle connection alive through middle boxes.
