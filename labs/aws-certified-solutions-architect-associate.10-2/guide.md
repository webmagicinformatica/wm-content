# Lab: Compare Route 53 routing policies: weighted, geolocation and alias records

**Goal:** create a public hosted zone and build three kinds of records: **weighted** records that send about 90% of answers to one address and 10% to another, **geolocation** records that answer differently for Germany, Japan and everyone else, and an **alias** record at the zone apex. You test them all with Route 53's DNS test tool, without owning a domain.

**Where and cost:** your own AWS account, in AWS CloudShell and the Route 53 console (Route 53 is global). About 25 minutes. A hosted zone costs US$0.50 a month, but **it isn't charged if you delete it within 12 hours** of creating it, so delete it the same day. DNS test queries are free, and there are no health checks in this lab.

**Before you start:** sign in as your admin identity (not root), open **CloudShell** from the top bar, and use one CloudShell tab for the whole lab. You don't need a registered domain: the zone uses a made-up name, so nobody on the internet will query it, and `test-dns-answer` asks Route 53 directly. The addresses `192.0.2.x`, `198.51.100.x` and `203.0.113.x` are reserved documentation addresses that stand in for real servers.

## Part 1: A hosted zone

```bash
ZONE_NAME=saa-routing-$RANDOM.com
ZONE=$(aws route53 create-hosted-zone --name $ZONE_NAME --caller-reference saa-$(date +%s) \
  --query HostedZone.Id --output text | cut -d/ -f3)
echo "$ZONE_NAME $ZONE"
ask() {  # $1 record name, optional $2 client IP to pretend to be
  aws route53 test-dns-answer --hosted-zone-id $ZONE --record-name $1.$ZONE_NAME --record-type A \
    ${2:+--edns0-client-subnet-ip $2 --edns0-client-subnet-mask 24} --query RecordData --output text
}
```

The zone comes with an NS record and an SOA record. `ask` asks Route 53 what it would answer for a name, optionally as if the query came from a given client address.

## Part 2: Weighted records for a canary release

```bash
cat > weighted.json <<EOF
{"Changes": [
 {"Action": "CREATE", "ResourceRecordSet": {"Name": "shop.$ZONE_NAME", "Type": "A", "SetIdentifier": "v1",
   "Weight": 90, "TTL": 60, "ResourceRecords": [{"Value": "192.0.2.10"}]}},
 {"Action": "CREATE", "ResourceRecordSet": {"Name": "shop.$ZONE_NAME", "Type": "A", "SetIdentifier": "v2",
   "Weight": 10, "TTL": 60, "ResourceRecords": [{"Value": "192.0.2.20"}]}}]}
EOF
aws route53 change-resource-record-sets --hosted-zone-id $ZONE --change-batch file://weighted.json --query ChangeInfo.Status --output text
sleep 30
for i in $(seq 1 40); do ask shop; done | sort | uniq -c
```

About 36 answers are `192.0.2.10` and about 4 are `192.0.2.20`; the exact split varies. Each record gets its **weight divided by the total weight** of the answers. That's how you send a small share of users to a new version (v2), then raise its weight step by step. A weight of 0 takes a record out of rotation. The `SetIdentifier` tells records with the same name and type apart.

## Part 3: Geolocation records

```bash
cat > geo.json <<EOF
{"Changes": [
 {"Action": "CREATE", "ResourceRecordSet": {"Name": "geo.$ZONE_NAME", "Type": "A", "SetIdentifier": "germany",
   "GeoLocation": {"CountryCode": "DE"}, "TTL": 60, "ResourceRecords": [{"Value": "198.51.100.1"}]}},
 {"Action": "CREATE", "ResourceRecordSet": {"Name": "geo.$ZONE_NAME", "Type": "A", "SetIdentifier": "japan",
   "GeoLocation": {"CountryCode": "JP"}, "TTL": 60, "ResourceRecords": [{"Value": "198.51.100.2"}]}},
 {"Action": "CREATE", "ResourceRecordSet": {"Name": "geo.$ZONE_NAME", "Type": "A", "SetIdentifier": "everyone-else",
   "GeoLocation": {"CountryCode": "*"}, "TTL": 60, "ResourceRecords": [{"Value": "198.51.100.9"}]}}]}
EOF
aws route53 change-resource-record-sets --hosted-zone-id $ZONE --change-batch file://geo.json --query ChangeInfo.Status --output text
sleep 30
echo "Germany: $(ask geo 141.20.1.1)"
echo "Japan:   $(ask geo 133.11.1.1)"
echo "Brazil:  $(ask geo 200.160.2.3)"
```

The client addresses belong to networks in Germany, Japan and Brazil. You get `198.51.100.1`, `198.51.100.2` and the default `198.51.100.9`. Route 53 looks up where the query comes from: it uses the client subnet if the resolver sends one (EDNS client subnet), otherwise the resolver's address. Then it picks the most specific matching record.

The **default** record (`CountryCode` `*`) matters: without it, users from countries with no matching record get **no answer**. Use geolocation for legal or content reasons, for example keeping EU users on EU servers. Use **latency** routing when you want the fastest Region, and **geoproximity** (with a bias) when you want to shift traffic between Regions by distance.

## Part 4: An alias record at the zone apex

The bare domain (`saa-routing-....com`, the **apex**) can't be a CNAME. An **alias** record can point there to an AWS resource, such as a load balancer, a CloudFront distribution, an S3 website or another record in the same zone:

```bash
cat > alias.json <<EOF
{"Changes": [
 {"Action": "CREATE", "ResourceRecordSet": {"Name": "www.$ZONE_NAME", "Type": "A", "TTL": 300,
   "ResourceRecords": [{"Value": "203.0.113.50"}]}},
 {"Action": "CREATE", "ResourceRecordSet": {"Name": "$ZONE_NAME", "Type": "A",
   "AliasTarget": {"HostedZoneId": "$ZONE", "DNSName": "www.$ZONE_NAME", "EvaluateTargetHealth": false}}}]}
EOF
aws route53 change-resource-record-sets --hosted-zone-id $ZONE --change-batch file://alias.json --query ChangeInfo.Status --output text
sleep 30
aws route53 test-dns-answer --hosted-zone-id $ZONE --record-name $ZONE_NAME --record-type A --query RecordData --output text
```

Output: `203.0.113.50`. The apex answers with the target's address directly, not with a CNAME. An alias has no TTL of its own: it uses the target's. Queries to alias records that point to AWS resources are free, while CNAME queries are charged.

## Part 5: Look at the zone in the console

Open **Route 53**, **Hosted zones**, and choose your zone. The records list shows:

- the two `shop` records with **Routing policy** Weighted and their weights,
- the three `geo` records with Geolocation and their locations,
- the apex record with **Alias** Yes.

Choose **Test record** at the top right: the console's version of `test-dns-answer`. Try `shop` a few times.

| Policy | Answers based on | Typical use |
|---|---|---|
| Simple | one record | a single resource |
| Weighted | relative weights | canary and blue/green releases |
| Latency | lowest latency Region for the user | multi-Region apps |
| Failover | health check of the primary | active-passive DR |
| Geolocation | user's country or continent | compliance, localized content |
| Geoproximity | distance, with a bias | shifting traffic between Regions |
| Multivalue answer | up to 8 healthy records | simple client-side load spreading |
| IP-based | the user's IP range (CIDR) | routing by ISP or network |

## Check your work

- The `shop` answers split roughly 90:10.
- `geo` answered differently for the German and Japanese addresses, and with the default for Brazil.
- The apex returned `203.0.113.50` through the alias.

## Clean up

A hosted zone can only be deleted when it holds nothing but its NS and SOA records:

```bash
for f in alias weighted geo; do
  sed 's/"CREATE"/"DELETE"/g' $f.json > del-$f.json
  aws route53 change-resource-record-sets --hosted-zone-id $ZONE --change-batch file://del-$f.json --query ChangeInfo.Status --output text
done
aws route53 delete-hosted-zone --id $ZONE --query ChangeInfo.Status --output text
rm -f weighted.json geo.json alias.json del-*.json
```

The alias goes first, because it points at `www`. Delete the zone within 12 hours to avoid the monthly charge.

## Troubleshooting

- **`test-dns-answer` returns nothing or an error right after a change**: changes take a few seconds to reach all Route 53 servers; wait 30 seconds and ask again.
- **All `shop` answers are the same**: run the loop again, or with 100 queries; 10% can be rare in a small sample.
- **Germany or Japan gets the default answer**: Route 53's location data for that address may differ; try another address from a network in that country.
- **`InvalidChangeBatch` when deleting**: the record values must match exactly what was created; delete from the `.json` files as in the clean-up commands, alias first.
- **`HostedZoneNotEmpty`**: a record is left; list them with `aws route53 list-resource-record-sets --hosted-zone-id $ZONE --query 'ResourceRecordSets[].[Name,Type]'`.
- **Variables are empty after a CloudShell restart**: find the zone with `aws route53 list-hosted-zones --query 'HostedZones[].[Name,Id]'` and set `ZONE` and `ZONE_NAME` again (the JSON files are still in your home directory).
