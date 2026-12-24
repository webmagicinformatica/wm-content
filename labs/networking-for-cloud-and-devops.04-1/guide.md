# Lab: Watch TCP and UDP on the wire

**Goal:** capture a full TCP connection (handshake, data and close), read its states with `ss`, see the difference between a refused and a timed-out connection, and compare all of that with UDP and a DNS query.

**Where and cost:** your `network-lab` Codespace from the lab "Set up your network lab and look at a real network". About 25 minutes. Free within your monthly Codespaces allowance.

**Before you start:** open the Codespace and build the client, router and server namespaces:

```bash
scripts/reset.sh
scripts/topology.sh
```

The script prints `Topology ready: client 10.0.1.10 -> router 10.0.1.1 / 10.0.2.1 -> server 10.0.2.10`. You need three terminals side by side: in the terminal panel, click **+** twice (or use **Terminal > Split Terminal**). They are called T1, T2 and T3 below.

## Capture a handshake, a message and the close

1. In **T1**, capture on the router's client-side interface:

```bash
sudo ip netns exec router tcpdump -n -i eth1 'tcp port 9000'
```

2. In **T2**, start a listener in `server`:

```bash
sudo ip netns exec server nc -l 9000
```

3. In **T3**, connect from `client`. `-N` makes `nc` close its side of the connection when you press Ctrl+D:

```bash
sudo ip netns exec client nc -N 10.0.2.10 9000
```

Type `hello server` and press Enter; the text appears in T2. Leave the connection open for the next part.

4. In T1, mark the first three lines in your notes:
   - `10.0.1.10.<port> > 10.0.2.10.9000: Flags [S]` is the **SYN**.
   - `10.0.2.10.9000 > 10.0.1.10.<port>: Flags [S.]` is the **SYN-ACK** (the `.` means ACK).
   - `Flags [.], ack 1` is the final **ACK**. The connection is open.
   - Then `Flags [P.], seq 1:14 ... length 13` carries your 13 bytes (`P` is push), and the server answers with an ACK.

## Read the connection states

1. Open a fourth terminal (or use T1 after Ctrl+C later) and list TCP connections on both sides while the connection is open:

```bash
sudo ip netns exec client ss -tn
sudo ip netns exec server ss -tn
```

Both show one line with state `ESTAB`: the client side `10.0.1.10:<port>` to `10.0.2.10:9000`, and the mirror image on the server.

2. In T3, press **Ctrl+D**. In T1 you see `Flags [F.]` from the client, `Flags [F.]` from the server and a last `Flags [.]` from the client: the close.
3. Look at the client again within a minute:

```bash
sudo ip netns exec client ss -tan
```

The line now says `TIME-WAIT`. The side that closes first keeps the connection in TIME-WAIT for a while so that late packets can't be mistaken for a new connection. The server side has no entry left.

## A refused connection and a timed-out one

1. Connect to a port where nothing listens (T1 still capturing; change its filter to `'tcp port 9000 or tcp port 9001'` if you like):

```bash
sudo ip netns exec client nc -v -w 5 10.0.2.10 9001
```

The error comes at once: `nc: connect to 10.0.2.10 port 9001 (tcp) failed: Connection refused`. A capture on port 9001 shows the SYN and an answer with `Flags [R.]`: the server's kernel sent a **reset (RST)**.

2. Start a listener again in T2 (`sudo ip netns exec server nc -lk 9000`), then add an nftables rule in `server` that silently drops new connections to port 9000:

```bash
sudo ip netns exec server nft add table inet lab-drop
sudo ip netns exec server nft add chain inet lab-drop input '{ type filter hook input priority 0; policy accept; }'
sudo ip netns exec server nft add rule inet lab-drop input tcp dport 9000 tcp flags syn counter drop
time sudo ip netns exec client nc -v -w 5 10.0.2.10 9000
```

This time `nc` waits five seconds and prints `nc: connect to 10.0.2.10 port 9000 (tcp) timed out: Operation now in progress`. T1 shows the same SYN sent again several times and no reply at all. Record both client errors in your notes: **refused** means something answered "no"; **timed out** means nothing answered, which usually points to a firewall or a routing problem.

3. See the dropped packets counted:

```bash
sudo ip netns exec server nft list ruleset
```

The rule reads `tcp dport 9000 tcp flags syn counter packets 5 bytes 300 drop` (your numbers depend on the retries). Stop the listener in T2 with Ctrl+C.

## UDP: no handshake, no confirmation

1. In T1, press Ctrl+C and capture UDP and ICMP instead:

```bash
sudo ip netns exec router tcpdump -n -i eth1 'udp port 9999 or udp port 9998 or icmp'
```

2. In T2, listen for UDP:

```bash
sudo ip netns exec server nc -u -l 9999
```

3. In T3, send one datagram to the listener and one to a port with no listener:

```bash
echo "hello over udp" | sudo ip netns exec client nc -u -w 1 10.0.2.10 9999
echo "to nobody" | sudo ip netns exec client nc -u -w 1 10.0.2.10 9998
echo "exit code $?"
```

T2 prints `hello over udp`. T1 shows `10.0.1.10.<port> > 10.0.2.10.9999: UDP, length 15` with no SYN before it and nothing after it. For port 9998 the server sends back an ICMP `port 9998 unreachable` message, yet the sender prints `exit code 0`: UDP itself never confirms delivery. Applications that need confirmation build it themselves, as DNS and QUIC do.

## DNS over UDP from the Codespace

1. In T1, press Ctrl+C and capture DNS on every interface of the Codespace:

```bash
sudo tcpdump -n -i any 'udp port 53'
```

2. In T3, ask a public resolver:

```bash
dig @1.1.1.1 example.com A
```

T1 shows two lines: the query `<codespace address>.<port> > 1.1.1.1.53: <id>+ [1au] A? example.com.` and the answer `1.1.1.1.53 > ...: <id> 2/0/1 A ...` with the same ID. One datagram out, one back, no handshake. `dig` reports `;; SERVER: 1.1.1.1#53(1.1.1.1) (UDP)`.

## Check your work

Your notes show:

- A full handshake (SYN, SYN-ACK, ACK) and close (FIN, FIN, ACK), and the ESTAB and TIME-WAIT states.
- A refused connection (RST, `Connection refused`) and a timed-out one (repeated SYNs, `timed out`), with the client error for each.
- A UDP exchange with no handshake and no confirmation, and the DNS query and answer on port 53.

## Clean up

Press Ctrl+C in each terminal, then run `scripts/reset.sh`. It deletes the namespaces and, with them, the `lab-drop` table. Stop the Codespace when you take a break; `scripts/reset.sh` removes every namespace and container the labs made.
