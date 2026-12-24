# DNS records and zones: A, AAAA, CNAME, alias, MX, TXT, NS, SOA and CAA, and delegation

You need `example.com` itself, not `www.example.com`, to point at a cloud load balancer whose addresses change. You try a CNAME and the DNS console refuses. A colleague asks for `dev.example.com` to be managed in their own cloud account. Both requests are routine once you know the record types and how delegation works.

A zone is a company phone directory. A records are desk numbers, a CNAME says "see Priya's number", NS records say which directory is the official one, and MX is the post room.

## Zones

A **zone** is the set of records one DNS service is authoritative for, such as `example.com`. Two records describe the zone itself:

- **NS** records name the zone's authoritative name servers.
- The **SOA** (start of authority) record holds the zone's serial number, timers and the TTL used for negative answers.

The **apex** (or root) of the zone is the bare name, `example.com`.

## The records you use every day

| Type | Maps | Example |
|---|---|---|
| `A` | Name to IPv4 address | `www` to `203.0.113.10` |
| `AAAA` | Name to IPv6 address | `www` to `2001:db8::10` |
| `CNAME` | Name to another name | `shop` to `shop-lb.example.net` |
| `MX` | Domain to mail servers, with priorities | `10 mail.example.com` |
| `TXT` | Name to free text | Domain verification, SPF, DKIM, DMARC |
| `CAA` | Which certificate authorities may issue certificates | `0 issue "letsencrypt.org"` |
| `SRV` | A service to a host and port | Used by some service discovery |
| `NS` | Zone or subdomain to name servers | Delegation |

## CNAME rules and the apex problem

A **CNAME** says "this name is another name; ask about that one instead". Two rules follow from the standard:

- A name with a CNAME can't have **any other records**.
- So a CNAME can't sit at the **apex**, because the apex always has NS and SOA records.

But cloud load balancers and CDNs give you a **name**, not fixed addresses. The answer is a provider feature:

- **Amazon Route 53 alias records** point a name, including the apex, at AWS resources such as an Application Load Balancer or a CloudFront distribution, and Route 53 answers with the current addresses.
- **Azure DNS alias record sets** do the same for Azure resources such as a public IP or Azure Front Door.
- Other DNS providers offer **CNAME flattening** or `ALIAS`/`ANAME` records that work the same way.

## Delegation

To hand a subdomain to another DNS service, add **NS records for the subdomain in the parent zone**, pointing at the other service's name servers. For example, in the `example.com` zone:

```text
dev.example.com.   3600   IN   NS   ns-1234.awsdns-12.org.
dev.example.com.   3600   IN   NS   ns-567.awsdns-34.com.
```

Now resolvers asking about anything under `dev.example.com` are sent to that team's own hosted zone, which they manage in their own account. The domain's registrar does the same for the whole domain: its NS records point the world at your DNS provider.

## Dangling records

When you delete a cloud resource but leave a record pointing at it (for example a CNAME to a storage website endpoint or an app hostname you no longer own), someone else may create a resource with that name and receive your traffic. This is called a **subdomain takeover**. Delete DNS records together with the resources they point to.

## Worked example

```text
example.com.        300   IN  A      (Route 53 alias to the load balancer)
www.example.com.    300   IN  CNAME  example.com.
example.com.        3600  IN  MX     10 mail.example.com.
example.com.        3600  IN  TXT    "v=spf1 include:_spf.example.net -all"
example.com.        3600  IN  CAA    0 issue "letsencrypt.org"
dev.example.com.    3600  IN  NS     ns-1234.awsdns-12.org.
```

The apex uses an alias, `www` is a CNAME to the apex, mail goes to `mail.example.com`, a TXT record holds the SPF policy, only Let's Encrypt may issue certificates, and `dev` is delegated. Records that rarely change (mail, name servers) keep long TTLs; the apex keeps a short one so changes reach users quickly.

## Try it

1. Run `dig example.com NS +short` and `dig example.com SOA +short`.
2. Run `dig www.github.com +short` and follow the CNAME chain to the final address.
3. Run `dig gmail.com MX +short` and `dig google.com CAA +short`.

Nothing is created, so there is nothing to clean up.

## Common mistakes

- Trying to put a CNAME at the apex instead of an alias record.
- Adding other records next to a CNAME.
- Forgetting the delegation NS records in the parent zone, so a new subdomain zone is never used.
- Leaving dangling records after deleting cloud resources.

## Key terms

- **Zone**: the records one DNS service is authoritative for.
- **Apex**: the bare domain name at the top of a zone.
- **Alias record**: a provider feature that answers with a resource's current addresses, even at the apex.
- **Delegation**: NS records in a parent zone that hand a subdomain to other name servers.
- **Subdomain takeover**: someone claiming the resource a dangling record still points to.
