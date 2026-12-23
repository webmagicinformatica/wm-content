# Linux and networking questions: what happens when you open a website

"What happens when you type a web address into a browser and press Enter?" It is one of the most common questions in cloud, DevOps and SRE interviews. It sounds simple, but it lets the interviewer test DNS, networking, security and Linux in a single question, and keep asking "and then?" until they find the edge of what you know.

## The answer in four steps

Keep the order in your head:

1. **DNS** turns the name into an IP address.
2. **TCP** opens a connection to that address, on port 443 for HTTPS.
3. **TLS** checks the server's certificate and sets up encryption.
4. **HTTP** sends the request; the server answers with a status code, headers and a body. The browser then fetches the page's images, styles and scripts in the same way, often over the same connection.

Say the four steps first, in one breath. Then go into whichever step the interviewer asks about.

## Step 1: DNS

- The browser checks its own cache. The operating system then checks its cache and the hosts file (`/etc/hosts` on Linux).
- If there is no answer, the query goes to a **recursive resolver**, usually run by your network, your internet provider or a public DNS service.
- If the resolver has no cached answer, it asks a **root server**, which points it to the **top-level domain (TLD)** servers for `.com`, which point it to the **authoritative server** for the domain. The authoritative server holds the real records.
- Every answer carries a **TTL** (time to live): how many seconds caches may reuse it.

Records to name: an **A** record holds an IPv4 address, an **AAAA** ("quad A") record holds an IPv6 address, and a **CNAME** points one name to another name, which the resolver then looks up.

```bash
dig example.com A +short
```

## Step 2: TCP

The client sends a **SYN**, the server replies with a **SYN-ACK**, and the client answers with an **ACK**. This three-way handshake opens a reliable connection to the server's IP address and port.

## Step 3: TLS

- The client sends a hello listing the TLS versions and ciphers it supports and the name of the site it wants (Server Name Indication).
- The server sends its **certificate**. The client checks that it chains to a trusted certificate authority, that the name matches the site, and that it hasn't expired.
- Both sides agree on session keys, and everything after that is encrypted. TLS 1.3 completes this in one round trip.

A good depth point: HTTP/3 runs over QUIC on UDP instead of TCP, and QUIC combines the transport and TLS setup.

## Step 4: HTTP request and response

The request has a method (such as `GET`), a path and headers, including `Host`. The response starts with a status code.

| Code | Meaning |
|---|---|
| 2xx | Success, such as 200 OK |
| 3xx | Redirect, such as 301 Moved Permanently |
| 4xx | Client error: 401 not authenticated, 403 forbidden, 404 not found |
| 500 | The server hit an error while handling the request |
| 502 Bad Gateway | A proxy or load balancer got an invalid answer, or no answer, from the server behind it |
| 503 Service Unavailable | The service can't take the request right now: overloaded, in maintenance, or no healthy servers behind it |
| 504 Gateway Timeout | A proxy or load balancer waited too long for the server behind it |

`curl -v` shows every step: the address it connects to, the TLS handshake and certificate, the request headers and the response.

```bash
curl -v https://example.com/
```

## Addresses, ports and subnets in one line each

- **IP address:** identifies a network interface; IPv4 is 32 bits, IPv6 is 128 bits.
- **Port:** a number from 0 to 65535 that picks a service on a host, such as 22 for SSH, 80 for HTTP and 443 for HTTPS.
- **Subnet and CIDR:** a range of addresses sharing a prefix; `/24` fixes the first 24 bits and leaves 256 addresses.
- **Private vs public:** private ranges (`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`) are not routed on the internet; machines using them reach it through NAT (network address translation).

## The Linux questions that come with it

- **Processes and signals:** every process has a PID; see them with `ps aux` or `top`. `kill PID` sends SIGTERM, which lets the process shut down cleanly. `kill -9 PID` sends SIGKILL, which can't be caught or ignored, so use it last.
- **File permissions:** read (4), write (2) and execute (1) for the owner, the group and others. `chmod 640 app.conf` gives the owner read and write, the group read, and others nothing.
- **Services with systemd:** `systemctl status nginx`, `systemctl restart nginx`, and `systemctl enable nginx` to start it at boot.
- **Logs:** `journalctl -u nginx --since "10 min ago"`, or files under `/var/log`.
- **Disk and memory:** `df -h` for disk use per file system, `du -sh *` for folder sizes, `free -h` for memory. Read the "available" column, because Linux uses spare memory for cache.

## Tools to name

| Tool | What it shows |
|---|---|
| `dig` | DNS answers and their TTL |
| `curl -v` | Connection, TLS handshake, request and response headers |
| `ss -tlnp` | Listening TCP ports and the process on each (use `sudo` to see other users' processes) |
| `ping` | Whether a host answers ICMP; firewalls often block it, so no reply doesn't prove the host is down |
| `traceroute` | The path packets take, hop by hop |
| `top` | CPU and memory per process |
| `df` | Disk use per file system |
| `journalctl` | Logs from systemd services |

## How deep to go for each role

- **Cloud support and operations:** the four steps in order, the tools, and the common status codes.
- **Cloud and DevOps engineers:** add certificates and expiry, load balancers, DNS TTLs when you change a record, and firewall rules.
- **SRE and platform roles:** add where the time goes at each step, caching and connection reuse, and how traffic enters a cluster.

This is a guide, not a rule. Follow the interviewer's questions.

## Try it

1. Open a terminal, such as a Codespace on your `devops-portfolio-app` repository.
2. Run `dig example.com A +short` and note the address. If `dig` is missing, install it first with `sudo apt-get update && sudo apt-get install -y dnsutils`.
3. Run `curl -v https://example.com/ -o /dev/null`. Find the line where it connects, the TLS lines and certificate, and the `HTTP/` status line.
4. Run `sudo ss -tlnp` and `df -h`, and say out loud what each column means.
5. Nothing to clean up; stop the Codespace if you opened one.

## Common mistakes

- Starting with HTTP and forgetting DNS and the connection steps.
- Saying "the DNS server" without separating the resolver from the authoritative server.
- Mixing up 502 and 503, or blaming the load balancer for a 502 when the backend is the usual cause.
- Using `kill -9` as the first option instead of SIGTERM.
- Treating a failed `ping` as proof that a server is down.

## Key terms

- **Recursive resolver:** the DNS server that looks up answers on your behalf and caches them.
- **Authoritative server:** the DNS server that holds a domain's real records.
- **Three-way handshake:** SYN, SYN-ACK, ACK; how TCP opens a connection.
- **Certificate authority:** an organisation that signs certificates that browsers trust.
- **CIDR:** notation that writes a network's prefix length, such as `/24`.
- **SIGTERM / SIGKILL:** the polite stop signal and the forced one.
