# DNS: how a name becomes an address, resolvers, caching and TTL

You moved `app.example.com` to a new load balancer an hour ago. Your laptop shows the new site, a colleague's still shows the old one, and a server in the cloud shows neither. Nothing is broken: each of them asked a different chain of DNS servers, and each chain is answering from its own cache. Knowing that chain turns "DNS is weird" into something you can check step by step.

DNS is like asking a librarian. They look in their own notes first. If the answer isn't there, they ask the national library, which sends them to the right shelf, and then they write the answer down for an hour.

## The chain of resolvers

1. The **application** asks the operating system's **stub resolver**. On Linux, `/etc/resolv.conf` (often pointing to systemd-resolved at `127.0.0.53`) says which server to ask.
2. The stub asks a **recursive resolver**: your network's, your internet provider's, a public one, or the cloud's.
3. If the recursive resolver doesn't have the answer cached, it walks the tree: a **root server** points it to the servers for `.com`, those point it to the **authoritative servers** for `example.com`, and those give the real answer.
4. The answer travels back, and every resolver on the way may cache it.

## Caching and TTL

Every record carries a **TTL (time to live)** in seconds. A resolver may reuse an answer until its TTL runs out. That is why "DNS propagation" takes time: nothing is being pushed anywhere; caches are simply expiring at different moments.

Two practical rules follow:

- **Lower the TTL before a planned change**, at least one old TTL in advance (for example from 3600 to 60 seconds a day before a migration). Lowering it during the change doesn't help, because caches already hold the long TTL.
- **Negative answers are cached too.** If a name didn't exist (**NXDOMAIN**) when someone asked, that "no" is cached for the time set in the zone's SOA record. Creating the record doesn't fix it for them at once.

## The cloud resolvers

Every cloud network comes with a recursive resolver that also knows private names inside the network:

| Cloud | Resolver address |
|---|---|
| AWS (Route 53 Resolver) | The VPC base address plus two (for example `10.0.0.2`) and `169.254.169.253` |
| Azure | `168.63.129.16` |
| Google Cloud | The metadata server, `169.254.169.254` |

Virtual machines get these automatically through DHCP. If you replace them with a public resolver, private names and private endpoints stop resolving.

## Transport and privacy

DNS normally uses **UDP port 53**, and **TCP port 53** for large answers and zone transfers. **DNS over HTTPS (DoH)** and **DNS over TLS (DoT)** encrypt queries between a client and its resolver; browsers and phones increasingly use them.

## Reading dig

```text
$ dig app.example.com

;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 4242
;; ANSWER SECTION:
app.example.com.   300   IN   A   203.0.113.10

;; SERVER: 10.0.0.2#53(10.0.0.2) (UDP)
```

- `status: NOERROR` means the name exists; `NXDOMAIN` means it doesn't; `SERVFAIL` means the resolver couldn't get an answer.
- `300` is the remaining TTL. Run it again and it counts down, because the answer comes from cache.
- `SERVER` tells you which resolver answered.
- `dig @203.0.113.53 app.example.com` asks one particular server, for example the authoritative one, which bypasses caches.
- `dig +trace app.example.com` does the walk from the root itself and shows every step.

## Worked example

After the migration, the authoritative server already answers with the new address:

```bash
dig @ns1.example.com app.example.com +short   # new address: the record is right
dig app.example.com +short                    # old address: your resolver's cache
```

The record is correct; the resolver will pick up the change when its cached copy expires.

## Try it

1. Run `cat /etc/resolv.conf` to see which resolver your machine uses.
2. Run `dig example.com` twice, a few seconds apart, and watch the TTL count down.
3. Run `dig +trace example.com` and name each level: root, `.com`, then the domain's servers.
4. Run `dig doesnotexist.example.com` and find `NXDOMAIN`.

Nothing is created, so there is nothing to clean up.

## Common mistakes

- Lowering the TTL at the moment of a migration instead of well before it.
- Creating a record after users already got NXDOMAIN, and expecting them to see it at once.
- Pointing cloud VMs at a public resolver and losing private DNS.
- Testing from your laptop when the problem is on a server that uses a different resolver.

## Key terms

- **Stub resolver**: the small resolver in the operating system that forwards questions.
- **Recursive resolver**: a server that finds answers by walking the DNS tree and caches them.
- **Authoritative server**: a server that holds the real records for a zone.
- **TTL**: how long, in seconds, an answer may be cached.
- **NXDOMAIN**: the answer "this name doesn't exist".
