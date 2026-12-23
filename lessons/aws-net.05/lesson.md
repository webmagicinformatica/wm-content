# Amazon Route 53: hosted zones, records, alias, routing policies, health checks and query logging

Your main site runs in one Region and a standby copy waits in another. When the main site fails at night, users should reach the standby within minutes, with nobody editing DNS by hand. Amazon Route 53 does this with hosted zones, records, routing policies and health checks.

## Hosted zones

A **hosted zone** holds the DNS records for a domain.

- A **public hosted zone** answers queries from the internet. For it to work, the domain's registrar must list the zone's four **name servers** (its NS record).
- A **private hosted zone** answers only queries from the VPCs you **associate** with it, for names such as `db.internal.example.com`. The VPCs need the **DNS resolution** and **DNS hostnames** settings turned on.
- You can use the same name in a public and a private zone ("split-horizon"): VPC resources get the private answer, the internet gets the public one.

## Record types and alias records

| Type | Holds |
|---|---|
| A / AAAA | An IPv4 / IPv6 address |
| CNAME | Another name; **not allowed at the zone apex** (`example.com` itself) |
| MX | Mail servers |
| TXT | Text, such as domain verification |

An **alias record** is a Route 53 extension. It points a name to an AWS resource, such as a CloudFront distribution, a load balancer, an API Gateway API, an S3 website endpoint or another record in the zone. Alias records:

- **work at the zone apex**, where a CNAME cannot;
- follow the target's changing IP addresses automatically;
- have **no charge for queries** when the target is an AWS resource;
- take their TTL from the target.

## Routing policies

| Policy | What it does | Typical use |
|---|---|---|
| Simple | One answer (one or more values), no health checks | A single resource |
| Weighted | Splits traffic by weights you set | Canary releases, gradual migration |
| Latency | Answers with the Region that has the lowest latency for the user | Multi-Region applications |
| Failover | Primary while healthy, otherwise secondary | Active-passive disaster recovery |
| Geolocation | Answers by the user's continent, country or state | Legal or language requirements |
| Geoproximity | By distance between user and resource, adjustable with a bias | Shifting traffic between Regions |
| Multivalue answer | Up to eight healthy records, chosen at random | Simple client-side load spreading |
| IP-based | Answers by the client's IP range (CIDR collections) | Routing known networks |

**Latency** picks the fastest Region, which is not always the nearest. **Geolocation** picks by where the user is, and needs a **default** record for locations you did not list, or those users get no answer.

## Health checks

Route 53 **health checks** decide which records are healthy:

- **Endpoint health checks** test an IP address or domain over HTTP, HTTPS or TCP from health checkers around the world, optionally looking for a string in the response. The endpoint's security groups must allow the Route 53 health checker address ranges.
- **Calculated health checks** combine other health checks, for example healthy when at least two of three are healthy.
- **CloudWatch alarm health checks** follow the state of an alarm. Use them for **private resources**, which the internet-based health checkers cannot reach.

For alias records that point to load balancers, set **Evaluate target health** to Yes, so Route 53 uses the load balancer's own health instead of a separate check.

## TTL and why changes take time

Every record has a **TTL** in seconds. Resolvers cache the answer for that long, so after a change, some users keep the old answer until it expires. For records that fail over, use a short TTL such as 60 seconds. Lower a TTL a day before a planned migration, so caches pick up the change quickly.

## Query logging

- **Public DNS query logging** records queries that reach Route 53 for a public hosted zone. Logs go to a **CloudWatch Logs log group in US East (N. Virginia) us-east-1**, whatever Region you work in, and the log group needs a resource policy that lets Route 53 write to it.
- **Resolver query logging** records queries made from inside your VPCs, to CloudWatch Logs, S3 or Amazon Data Firehose.

## Worked example: failover

1. Create a health check on `https://www.example.com/health` in the primary Region.
2. Create a **failover** record `www.example.com`, type A, alias to the primary load balancer, **Primary**, with the health check (or Evaluate target health).
3. Create a second failover record with the same name, alias to the standby load balancer in the other Region, **Secondary**.
4. When the primary health check fails, Route 53 answers with the secondary.

```bash
aws route53 list-hosted-zones
aws route53 list-resource-record-sets --hosted-zone-id Z0EXAMPLE123
aws route53 get-health-check-status --health-check-id <health-check-id>
dig www.example.com +short
```

## Troubleshooting

- **The domain does not resolve at all**: the registrar's name servers do not match the hosted zone's NS record, often after a zone was deleted and recreated with new name servers.
- **A private name does not resolve from an instance**: the private hosted zone is not associated with that VPC, or the VPC's DNS settings are off.
- **Users still reach the old address**: the TTL has not expired yet.
- **Failover never happens**: the record has no health check, or the health checkers are blocked by a security group.

## Try it

1. Open **Route 53 > Hosted zones > Create hosted zone**, name `lab.internal`, type **Private hosted zone**, and associate your default VPC in us-east-1.
2. Create an A record `app.lab.internal` with value `10.0.0.10` and TTL 60.
3. From an instance or CloudShell in that VPC, run `dig app.lab.internal` (CloudShell is not in your VPC, so use an instance if you have one).
4. Clean up: delete the record, then the hosted zone. Hosted zones have a monthly charge, so do not leave them.

## Exam tips

- Use an alias record, not a CNAME, at the zone apex and for AWS resources.
- Failover routing needs health checks; private resources need CloudWatch alarm health checks.
- Latency routing picks the fastest Region; geolocation picks by the user's location and needs a default record.
- Public query logs go to CloudWatch Logs in us-east-1.
- A domain that stops resolving after a zone is recreated usually has mismatched NS records at the registrar.

## Key terms

- **Hosted zone**: a container for a domain's DNS records.
- **Alias record**: a Route 53 record that points to an AWS resource and works at the apex.
- **Routing policy**: the rule Route 53 uses to choose an answer.
- **Health check**: a test that marks an endpoint healthy or unhealthy.
- **TTL**: how long resolvers may cache an answer.
