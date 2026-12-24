# Lab: Create a hosted zone and test routing policies in Route 53

**Goal**: create a public hosted zone, add a simple record and two weighted records, and use Route 53's **Test record** tool to see the answers each one gives.

**Where and cost**: your own AWS account (the Free plan works), in the AWS Management Console and AWS CloudShell. About 25 minutes. A hosted zone has a monthly fee, but a hosted zone you delete within 12 hours of creating it is not charged. Queries from the Test record tool are not charged. Do the clean-up the same day.

**Before you start**

- You do not need to own a domain. The zone is never delegated from the real DNS, so no one on the internet can query it; the Test record tool asks Route 53's own name servers directly.
- The addresses `192.0.2.10`, `192.0.2.20` and `192.0.2.21` come from a block reserved for documentation, so they never point at a real server.

## Create the hosted zone

1. Open the **Route 53** console and choose **Hosted zones > Create hosted zone**.
2. Set:
   - Domain name: `lab.example.com` (if Route 53 refuses this name, use any made-up name you don't own, such as `lab-yourname-practice.com`, and use it wherever this guide says `lab.example.com`)
   - Description: `Routing policy lab`
   - Type: **Public hosted zone**
3. Choose **Create hosted zone**.
4. Read the two records Route 53 created for you:
   - **NS**: four name servers in different top-level domains (for example `ns-123.awsdns-45.com`). If you owned the domain, you would enter these at your registrar to delegate it.
   - **SOA**: the start of authority record, naming the primary name server and timing values for the zone.
5. Open **Hosted zone details** and copy the **Hosted zone ID** (it starts with `Z`). You need it for the CLI.

## Add a simple record for www

6. Choose **Create record**. If the page shows the step-by-step wizard, choose **Switch to quick create**.
7. Set:
   - Record name: `www` (the console shows `.lab.example.com` after it)
   - Record type: **A – Routes traffic to an IPv4 address and some AWS resources**
   - Alias: off
   - Value: `192.0.2.10`
   - TTL (seconds): `300`
   - Routing policy: **Simple routing**
8. Choose **Create records**.

## Add two weighted records for app

9. Choose **Create record** again and set the first record:
   - Record name: `app`
   - Record type: **A**
   - Value: `192.0.2.20`
   - TTL (seconds): `60`
   - Routing policy: **Weighted**
   - Weight: `80`
   - Health check ID: leave empty
   - Record ID: `app-80`
10. Choose **Add another record** and set the second one: Record name `app`, type **A**, Value `192.0.2.21`, TTL `60`, Routing policy **Weighted**, Weight `20`, Record ID `app-20`.
11. Choose **Create records**. The zone now lists two `app.lab.example.com` rows, each with its weight and record ID.

Route 53 sends each weighted record in proportion to its weight divided by the total: 80 out of 100 answers for `.20` and 20 out of 100 for `.21`.

## Test the records

12. On the hosted zone page, choose **Test record** (top right).
13. Record name `www`, Type **A**, leave the resolver and EDNS0 fields empty, and choose **Get response**. The result shows the DNS response code `NOERROR` and, as the response returned by Route 53, `192.0.2.10`, every time.
14. Change the record name to `app` and choose **Get response** ten times. Most answers are `192.0.2.20`, and roughly one in five is `192.0.2.21`. Ten tries is a small sample, so your split will not be exactly 8 and 2.

CLI fallback in CloudShell (replace the zone ID with yours):

```bash
ZONE=Z0123456789ABCDEFGHIJ
aws route53 list-resource-record-sets --hosted-zone-id "$ZONE" --query "ResourceRecordSets[].[Name,Type,Weight,ResourceRecords[0].Value]" --output table
for i in $(seq 1 20); do aws route53 test-dns-answer --hosted-zone-id "$ZONE" --record-name app.lab.example.com --record-type A --query "RecordData[0]" --output text; done | sort | uniq -c
```

The first command lists the NS, SOA, `www` and both `app` records. The loop asks for `app` twenty times and counts the answers, for example `16 192.0.2.20` and `4 192.0.2.21`.

## When to use an alias record

15. Write down two or three sentences on alias records:
    - Use an **alias** record when the target is an AWS resource whose IP addresses change, such as an Application Load Balancer, a CloudFront distribution or an S3 website endpoint. Route 53 follows the resource's current addresses for you, and alias queries to AWS resources are not charged.
    - At the zone apex (`lab.example.com` itself) DNS does not allow a CNAME, because the apex already has NS and SOA records and a CNAME cannot sit beside other records. An alias is an A or AAAA record inside Route 53, so it can sit at the apex next to them.

## Check your work

- The Test record tool returns `192.0.2.10` for `www` every time.
- For `app` it returns `192.0.2.20` most of the time and `192.0.2.21` some of the time.
- You have written when to use an alias record and why it works at the apex.

## Clean up

This is the only lab with DNS, so delete everything.

1. In the hosted zone, select the `www` record and both `app` records (not NS or SOA) and choose **Delete records**, then **Delete**.
2. Go back to **Hosted zones**, select `lab.example.com`, choose **Delete**, type `delete` and confirm. Route 53 deletes a zone only when it holds nothing but its NS and SOA records.

Deleted within 12 hours of creation, the zone is not charged.
