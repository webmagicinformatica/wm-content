# Packet captures: tcpdump and Wireshark for cloud engineers

The app team says the database closes their connections. The database team says the app never finishes its requests. Both have logs that prove their point. When logs disagree, a **packet capture** settles it, because it records what actually crossed the wire.

Logs are witness statements. A packet capture is the CCTV footage: it shows exactly who said what, and when.

## When to capture

- When **logs disagree** about what happened.
- To prove **which side stopped talking** or sent a reset.
- To see a **TLS handshake** fail, and at which step.
- To spot **retransmissions** and **resets**, the signs of loss or a closed port.

Captures hold real data: addresses, headers and, for unencrypted traffic, the contents. **Capture only what you need**, keep the files short-lived and store them like any sensitive data.

## tcpdump

`tcpdump` captures on Linux and macOS. Build the command piece by piece:

```bash
sudo tcpdump -i eth0 -n

sudo tcpdump -i eth0 -n host 203.0.113.10 and port 443

sudo tcpdump -i eth0 -n 'tcp[tcpflags] & tcp-rst > 0'

sudo tcpdump -i eth0 -n -c 500 -w web.pcap port 443
```

- `-i eth0` picks the interface (`ip link` lists them; `-i any` captures on all).
- `-n` shows numbers instead of looking up names, which is faster and avoids extra DNS traffic.
- A **filter** narrows the capture: `host`, `port`, `net 10.0.0.0/16`, combined with `and`, `or` and `not`.
- `tcp[tcpflags] & tcp-rst > 0` keeps only packets with the reset flag.
- `-c 500` stops after 500 packets, and `-w web.pcap` writes them to a file you can open in Wireshark.

## Reading the output

```
10:15:02.101 IP 10.0.1.5.51834 > 203.0.113.10.443: Flags [S], seq 1000
10:15:02.103 IP 203.0.113.10.443 > 10.0.1.5.51834: Flags [S.], seq 5000, ack 1001
10:15:02.103 IP 10.0.1.5.51834 > 203.0.113.10.443: Flags [.], ack 5001
```

| Flag | Meaning |
|---|---|
| `S` | SYN: open a connection |
| `S.` | SYN-ACK: the server agrees |
| `.` | ACK only |
| `P.` | Data pushed, with an ACK |
| `F.` | FIN: this side is finished |
| `R` or `R.` | Reset: the connection is refused or killed (`R.` when it also carries an ACK, as a reset in answer to a SYN does) |

The three lines above are a complete TCP handshake. If you see `S` repeated with no `S.` back, the packets are being dropped on the way, often by a firewall. If you see `S` answered by `R.`, the host is reachable but nothing listens on that port.

**Sequence numbers** count the bytes sent. The same sequence number sent twice is a **retransmission**; the receiver repeating the same ACK (**duplicate ACKs**) means it is missing a segment. Both are signs of packet loss.

## Wireshark

**Wireshark** opens the `.pcap` file and decodes every protocol. Useful features:

- **Display filters**: `tcp.flags.reset==1` for resets, `dns` for name lookups, `tls.handshake` for TLS handshakes, `ip.addr==10.0.1.5` for one host.
- **Follow TCP Stream**: shows one conversation from start to end.
- **Expert Information**: lists retransmissions, duplicate ACKs, resets and other warnings in one place.

Encrypted payloads stay encrypted, but the TLS handshake, the server name, certificate problems, alerts and resets are all visible.

## Capturing in the cloud and in Kubernetes

- **On the VM itself**: run `tcpdump` on the instance; the simplest option when you can log in.
- **Traffic mirroring** copies a machine's traffic to a capture appliance without touching it: **AWS VPC Traffic Mirroring**, **Azure virtual network TAP** and **Google Cloud Packet Mirroring**.
- **Azure Network Watcher** can start a packet capture on a VM from the portal or CLI.
- **Kubernetes**: containers are usually small images without `tcpdump`. `kubectl debug` adds an ephemeral tools container that shares the pod's network:

```bash
kubectl debug -it pod/web-7d9f8 --image=nicolaka/netshoot --target=web -- tcpdump -i any -n port 8080
```

## Flow logs are not captures

**Flow logs** record who talked to whom, on which ports, how many bytes, and whether it was **accepted or rejected**. They don't record the contents, the flags or the timing of each packet. Use flow logs to find *which* flow fails, and a capture to see *why*.

## Try it

1. Run `sudo tcpdump -i any -n -c 20 port 443` in one terminal.
2. In another, run `curl -sI https://example.com`.
3. Find the `S`, `S.` and `.` lines of the handshake, then the `F.` lines at the end.
4. Repeat with `-w test.pcap`, open the file in Wireshark and apply the filter `tls.handshake`.
5. Clean up: `rm test.pcap`.

## Common mistakes

- Capturing everything on a busy server and filling the disk; use filters and `-c`.
- Forgetting `-n` and adding DNS traffic of your own to the capture.
- Capturing on the wrong interface, such as `eth0` when traffic uses a tunnel or a container bridge.
- Leaving capture files with sensitive data on shared machines.

## Key terms

- **Packet capture (pcap)**: a recording of packets as they crossed an interface.
- **Capture filter**: decides what tcpdump records.
- **Display filter**: decides what Wireshark shows from a capture.
- **Retransmission**: a segment sent again because it wasn't acknowledged.
- **Traffic mirroring**: copying traffic to another machine for capture.
