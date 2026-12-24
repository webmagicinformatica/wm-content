# Lab: Read DNS like an engineer

**Goal:** follow a lookup from the root servers down, watch caching through the TTL, read every common record type, then run your own DNS server with a private zone and see split horizon and the two kinds of "not found".

**Where and cost:** your `network-lab` Codespace from the lab "Set up your network lab and look at a real network". About 25 minutes. Free within your monthly Codespaces allowance.

**Before you start:** open the Codespace and run `scripts/reset.sh`. Create a `dns-notes.md` file for your notes. Public DNS answers change over time, so your exact addresses and TTLs will differ from anyone else's.

## Follow a lookup with +trace

1. Run:

```bash
dig +trace www.wikipedia.org
```

`dig` stops using a resolver and does the walk itself. Write down each level:

- The first block lists the 13 root servers (`. IN NS a.root-servers.net.` to `m.root-servers.net.`), received from your resolver.
- The next block, received from one root server, lists the name servers for `org.`: the root doesn't know the answer, it **refers** you to the top-level domain.
- The next block, from an `org.` server, lists the name servers for `wikipedia.org.`.
- The last block comes from one of Wikipedia's own name servers and holds the answer for `www.wikipedia.org.`.

Each block ends with `;; Received <bytes> bytes from <server>#53(<name>)`, which tells you who answered at that level. If your network blocks direct queries to the root servers, `+trace` stops after the first block; in a Codespace it normally works.

## Watch the cache count down

1. Ask the same resolver twice, five seconds apart:

```bash
dig @1.1.1.1 wikipedia.org A +noall +answer
sleep 5
dig @1.1.1.1 wikipedia.org A +noall +answer
```

The second column is the TTL in seconds. In the second answer it is about five lower: the resolver is serving the record from its cache and counting down. When it reaches zero the resolver asks the authoritative server again.

2. Ask a second public resolver:

```bash
dig @8.8.8.8 wikipedia.org A +noall +answer
```

The TTL is different, because that resolver cached the record at a different moment. Large public resolvers run many separate caches behind one address, so a TTL can also jump up between two of your queries.

## Read every record type

1. Look up each type and note one record of each:

```bash
dig +short wikipedia.org A
dig +short wikipedia.org AAAA
dig +short wikipedia.org MX
dig +short wikipedia.org TXT
dig +short wikipedia.org NS
dig +short wikipedia.org SOA
dig +short google.com CAA
```

- **A** and **AAAA**: IPv4 and IPv6 addresses.
- **MX**: a priority number and a mail server name.
- **TXT**: free text, usually domain-verification strings and an SPF line starting `v=spf1`.
- **NS**: the zone's authoritative name servers.
- **SOA**: one line with the primary server, the admin mailbox (with `.` instead of `@`), the serial number and the timers.
- **CAA**: for example `0 issue "pki.goog"`: the certificate authorities allowed to issue certificates for the domain.

2. Find a CNAME chain:

```bash
dig www.wikipedia.org +noall +answer
```

The answer starts with `www.wikipedia.org. ... IN CNAME` and another name, followed by the A record of that name. The resolver followed the alias for you. If the name has no CNAME when you try it, `dig www.github.com +noall +answer` shows a CNAME to `github.com`.

## Run a private zone with CoreDNS

1. Create the CoreDNS configuration and the zone:

```bash
mkdir -p dns
cat > dns/Corefile <<'EOF'
lab.internal:53 {
    file /etc/coredns/db.lab.internal
    log
    errors
}

.:53 {
    forward . 1.1.1.1 8.8.8.8
    cache 30
    log
    errors
}
EOF
cat > dns/db.lab.internal <<'EOF'
$ORIGIN lab.internal.
$TTL 60
@     IN SOA  ns.lab.internal. admin.lab.internal. 2026010101 7200 3600 1209600 60
@     IN NS   ns.lab.internal.
ns    IN A    10.0.9.1
web   IN A    10.0.2.10
db    IN A    10.0.3.20
api   IN CNAME web
EOF
```

CoreDNS answers `lab.internal` from the zone file and forwards every other name to public resolvers.

2. Create a namespace `app` joined to the Codespace, and point its resolver at `10.0.9.1`:

```bash
sudo ip netns add app
sudo ip link add dns-host type veth peer name eth0 netns app
sudo ip addr add 10.0.9.1/24 dev dns-host
sudo ip link set dns-host up
sudo ip -n app addr add 10.0.9.10/24 dev eth0
sudo ip -n app link set eth0 up
sudo ip -n app link set lo up
sudo mkdir -p /etc/netns/app
echo "nameserver 10.0.9.1" | sudo tee /etc/netns/app/resolv.conf
```

3. Start CoreDNS, publishing port 53 only on `10.0.9.1`:

```bash
docker run -d --name coredns --label netlab=1 \
  -v "$PWD/dns:/etc/coredns:ro" \
  -p 10.0.9.1:53:53/udp -p 10.0.9.1:53:53/tcp \
  coredns/coredns:latest -conf /etc/coredns/Corefile
sleep 2
docker logs coredns
```

The log shows `.:53`, `lab.internal.:53` and the CoreDNS version.

4. Resolve the same name inside and outside the namespace:

```bash
sudo ip netns exec app dig web.lab.internal
dig @1.1.1.1 web.lab.internal
```

Inside, `status: NOERROR`, the answer `web.lab.internal. 60 IN A 10.0.2.10` and `SERVER: 10.0.9.1#53`. Outside, the public resolver returns `status: NXDOMAIN`: the name exists only for machines that use your server. That is **split horizon**. Public names still work inside: `sudo ip netns exec app dig +short example.com` returns addresses through the `forward` block.

5. Follow the alias: `sudo ip netns exec app dig api.lab.internal +noall +answer` shows the CNAME to `web.lab.internal` and then its A record.

## Break the zone and read the status codes

1. Make a typo in the `web` record and restart CoreDNS so it reads the file again:

```bash
sed -i 's/^web   IN A/wbe   IN A/' dns/db.lab.internal
docker restart coredns
sleep 2
sudo ip netns exec app dig web.lab.internal
sudo ip netns exec app dig api.lab.internal
```

`web.lab.internal` now returns `status: NXDOMAIN` with `ANSWER: 0` and the zone's SOA in the authority section: the name does not exist. `api.lab.internal` returns its CNAME and then `NXDOMAIN`: a dangling alias that points to a name that is gone.

2. Ask for a type that a name doesn't have:

```bash
sudo ip netns exec app dig db.lab.internal AAAA
```

This returns `status: NOERROR` with `ANSWER: 0`: the name exists, but it has no record of that type. Note the difference in your notes: NXDOMAIN means "check the name", NOERROR with no answer means "check the record type".

3. Fix the typo and check:

```bash
sed -i 's/^wbe   IN A/web   IN A/' dns/db.lab.internal
docker restart coredns
sleep 2
sudo ip netns exec app dig +short web.lab.internal
```

It prints `10.0.2.10` again.

## Check your work

Your notes list:

- Each level of the `+trace` (root, `org.`, `wikipedia.org.`, answer).
- A TTL counting down between two queries.
- One record of every type (A, AAAA, CNAME, MX, TXT, NS, SOA, CAA).
- `dig @10.0.9.1 web.lab.internal` (or the query from `app`) returning `10.0.2.10`, while the public resolver returns NXDOMAIN.

## Clean up

1. Stop the DNS server: `docker rm -f coredns`.
2. Run `scripts/reset.sh`. It deletes the `app` namespace, the `dns-host` link and `/etc/netns`.
3. Keep the `dns/` folder if you want to reuse the zone; it is only text. Stop the Codespace when you take a break; `scripts/reset.sh` removes every namespace and container the labs made.
