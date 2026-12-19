# Network troubleshooting toolkit: ping, dig, curl, traceroute, ss

"The site is down" is one of the least useful bug reports, because a connection can fail in many places. The name may point to the wrong address, the network may not reach the machine, a firewall may block the port, or the program may have stopped. A short ladder of checks, each with its own tool, tells you exactly where the connection breaks.

Think of a letter that did not arrive. You check whether the post can reach that street at all, then the address on the envelope, then whether anyone is at the door, and finally whether the person inside opens it.

## Work from the bottom up

| Question | Tool | A good answer looks like |
|---|---|---|
| Is the machine up and reachable? | `ping`, `traceroute` / `tracepath` | Replies with times in milliseconds |
| Is the name right? | `dig`, `nslookup` | The address you expect |
| Is the port open? | `ss` on the server, `curl` from outside | `LISTEN` on the port; a connection opens |
| Does the application answer? | `curl -I`, `curl -v` | An HTTP status such as `200` |

Start at the top of the table and stop at the first check that fails: everything after it will fail too.

## ping: is the machine there?

`ping` sends small "echo request" packets using ICMP, a control protocol that sits alongside TCP and UDP, and waits for replies.

```bash
ping -c 3 example.com
```

`-c 3` stops after three packets on Linux and macOS (on Windows, use `-n 3`; without a count, Linux keeps going until you press Ctrl+C). Each reply line shows the time it took, and the summary shows how many packets were lost.

No reply does not always mean the machine is down. Many servers, cloud networks and firewalls block ICMP on purpose. Treat a reply as proof the machine is reachable, and treat silence as "unknown" and keep going down the ladder.

## traceroute and tracepath: where does the path stop?

`traceroute example.com` lists each router (each **hop**) between you and the target. `tracepath` does the same job without needing root, and many Linux systems have it already. On Windows the command is `tracert`. A line of `* * *` means one router did not answer, which is common and harmless. If every line after a certain hop shows only stars, the problem is probably around that hop.

## dig and nslookup: is the name right?

`dig` asks DNS a question and shows the full answer. `+short` prints only the result.

```text
$ dig +short example.com
203.0.113.10
```

Compare that address with the one you expect. If `dig` shows `status: NXDOMAIN` in its full output, the name does not exist. If it shows an old address, a record is wrong or a cache still holds the old answer. To ask one particular DNS server, add `@` and its address: `dig @<server address> example.com`.

`nslookup example.com` gives a simpler answer and also works on Windows and macOS. On Debian and Ubuntu, `dig` and `nslookup` come in the `bind9-dnsutils` package (also installable as `dnsutils`); on the RHEL family, the package is `bind-utils`.

## ss: is anything listening?

On the server, `sudo ss -tlnp` lists TCP ports that programs are listening on, with the program names. If the port you need is missing, the application is not running or is set to a different port. If it shows `127.0.0.1`, it only accepts connections from the same machine.

`ss -tn` (without `-l`) lists current TCP connections instead, which helps you see whether clients are actually connecting.

## curl: does the application answer?

`curl` speaks HTTP and HTTPS, so it tests the top of the ladder.

- `curl -I https://example.com` asks for the headers only. The first line is the **status code**: `200` means OK, `301` or `302` a redirect, `404` not found, `500` a server error, and `502` or `503` usually a proxy that cannot reach the application behind it.
- `curl -v https://example.com` prints every step: the address it tries, whether the connection opens, the TLS handshake for HTTPS, the request it sends (lines starting `>`) and the response (lines starting `<`).

curl's error messages are a map of the ladder:

| curl says | What it means |
|---|---|
| `Could not resolve host` | DNS: the name did not resolve |
| `Couldn't connect to server`, quickly | The machine is reachable but nothing listens on the port (connection refused) |
| `Connection timed out` | Something dropped the packets, often a firewall |
| `SSL certificate problem` | TLS: the certificate is expired, self-signed or for another name |
| An HTTP status like `502` | The network works; the application is the problem |

The difference between **refused** and **timed out** is worth remembering. Refused is a fast "no" from the machine itself. A timeout is silence, which usually means a firewall on the way threw the packets away.

## Worked example

Users say `https://app.example.com` does not load. Walk down the ladder:

```text
$ ping -c 3 app.example.com
PING app.example.com (203.0.113.10) 56(84) bytes of data.
--- app.example.com ping statistics ---
3 packets transmitted, 0 received, 100% packet loss

$ dig +short app.example.com
203.0.113.10

$ curl -I https://app.example.com
curl: (7) Failed to connect to app.example.com port 443 after 31 ms: Couldn't connect to server
```

Ping gets no replies, but this network blocks ICMP, so that proves nothing yet. Its first line already shows the address, and `dig` confirms it is the expected one, so the name is fine. curl fails in 31 milliseconds: a fast refusal, so the machine is reachable and nothing is listening on port 443. On the server, `sudo ss -tlnp` shows no line for port 443: the web server has stopped. After it is started again, `curl -I` returns `HTTP/2 200`, and `ss` shows the port listening again.

## Try it

You need a terminal with internet access. On Windows, use `curl.exe` instead of `curl` in Windows PowerShell, and `ping -n 3`.

1. Check reachability: `ping -c 3 example.com`. Note the times and the packet loss.
2. Check the name: `dig +short example.com` (or `nslookup example.com`). Write down the address.
3. Ask for headers only: `curl -I https://example.com`. Find the status code on the first line.
4. Watch the steps: `curl -v https://example.com -o /dev/null`. Find the `Connected to` line and the TLS lines. (On Windows, use `-o NUL`.)
5. Make DNS fail on purpose: `curl -I https://no-such-host.invalid` and read the `Could not resolve host` error.
6. Trace the path: `tracepath example.com` on Linux, `traceroute example.com` on macOS, `tracert example.com` on Windows.

Nothing was created, so there is nothing to clean up.

## Common mistakes

- Deciding a server is down because `ping` gets no reply. Many networks block ICMP.
- Testing the application first, then chasing an HTTP problem that is really DNS.
- Treating "connection refused" and "timed out" as the same error. One points to the program, the other to a firewall.
- Reading `* * *` in traceroute output as a failure when later hops still answer.

## Key terms

- **ICMP**: the control protocol `ping` uses; often blocked.
- **Hop**: one router on the path between two machines.
- **NXDOMAIN**: the DNS answer for a name that does not exist.
- **Status code**: the three-digit number at the start of an HTTP response, such as `200` or `503`.
- **Connection refused**: a fast rejection because nothing listens on the port.
- **Timeout**: no answer at all, usually because something dropped the packets.
