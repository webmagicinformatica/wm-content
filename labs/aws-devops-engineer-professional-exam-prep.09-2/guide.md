# Lab: Route 53 failover routing driven by a health check

## Goal

Build DNS failover: a **health check** watches a primary endpoint, and a pair of **failover records** answers with the primary address while it is healthy and the secondary address when it is not. You break the primary on purpose and watch Route 53 switch, without touching DNS.

## Where and cost

- Your own AWS account: AWS CloudShell and the Route 53 console (Route 53 is global; the endpoint runs in us-east-1).
- About 35 minutes.
- Cost: under US$1, most likely a few cents. A hosted zone is US$0.50 a month, but it is not charged if you delete it within 12 hours of creating it. A health check is charged by the month, prorated: about US$0.75 for a standard check on a non-AWS endpoint (an API Gateway hostname counts as one), plus US$2.00 a month for the HTTPS option; check the Route 53 pricing page. Delete the health check the same day. The test endpoint (Lambda and an HTTP API) stays in the free allowances.

## Before you start

- Watch the lessons "Multi-Region designs: Route 53 failover, DynamoDB global tables, Aurora Global Database, S3 replication and CloudFront" and "Amazon Route 53: hosted zones, records, alias, routing policies, health checks and query logging".
- Sign in as your admin identity in **us-east-1** and open CloudShell. Use one CloudShell tab for the whole lab: later steps use shell variables set in earlier ones.
- You do not need a registered domain: you query Route 53 directly with its DNS test tool.

## Step 1: A primary endpoint you can break

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
mkdir -p ~/dop-r53 && cd ~/dop-r53
cat > app.py <<'PY'
import os
def handler(event, context):
    ok = os.environ.get("HEALTHY", "true") == "true"
    return {"statusCode": 200 if ok else 503, "body": "ok" if ok else "down"}
PY
zip -q app.zip app.py
aws iam create-role --role-name dop-r53-lambda --assume-role-policy-document \
  '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"Service":"lambda.amazonaws.com"},"Action":"sts:AssumeRole"}]}' >/dev/null
aws iam attach-role-policy --role-name dop-r53-lambda --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
sleep 10
FN=$(aws lambda create-function --function-name dop-r53-primary --runtime python3.13 --handler app.handler \
  --zip-file fileb://app.zip --role arn:aws:iam::$ACCOUNT:role/dop-r53-lambda --query FunctionArn --output text)
API=$(aws apigatewayv2 create-api --name dop-r53-primary --protocol-type HTTP --target $FN --query ApiId --output text)
aws lambda add-permission --function-name dop-r53-primary --statement-id apigw --action lambda:InvokeFunction \
  --principal apigateway.amazonaws.com --source-arn "arn:aws:execute-api:us-east-1:$ACCOUNT:$API/*" >/dev/null
HOST=$API.execute-api.us-east-1.amazonaws.com
sleep 5; curl -s -w " %{http_code}\n" https://$HOST/health
```

Output: `ok 200`. In a real design this would be your primary Region's load balancer or API.

## Step 2: A health check on the primary

```bash
HC=$(aws route53 create-health-check --caller-reference dop-$(date +%s) --health-check-config \
  "{\"Type\":\"HTTPS\",\"FullyQualifiedDomainName\":\"$HOST\",\"ResourcePath\":\"/health\",\"Port\":443,\"RequestInterval\":30,\"FailureThreshold\":3}" \
  --query HealthCheck.Id --output text)
echo $HC
```

Route 53 health checkers in several locations call the endpoint every 30 seconds; after 3 failures in a row a checker considers it unhealthy, and the check is unhealthy when fewer than 18% of checkers see it healthy. After a minute or two, check:

```bash
aws route53 get-health-check-status --health-check-id $HC \
  --query 'HealthCheckObservations[].StatusReport.Status' --output text | tr '\t' '\n' | head -3
```

The lines start with `Success: HTTP Status Code 200`.

## Step 3: A hosted zone with failover records

```bash
ZONE_NAME=dop-failover-$RANDOM.com
ZONE=$(aws route53 create-hosted-zone --name $ZONE_NAME --caller-reference dop-zone-$(date +%s) \
  --query HostedZone.Id --output text | cut -d/ -f3)
cat > records.json <<JSON
{"Changes":[
 {"Action":"CREATE","ResourceRecordSet":{"Name":"app.$ZONE_NAME","Type":"A","SetIdentifier":"primary",
   "Failover":"PRIMARY","TTL":30,"HealthCheckId":"$HC","ResourceRecords":[{"Value":"192.0.2.10"}]}},
 {"Action":"CREATE","ResourceRecordSet":{"Name":"app.$ZONE_NAME","Type":"A","SetIdentifier":"secondary",
   "Failover":"SECONDARY","TTL":30,"ResourceRecords":[{"Value":"192.0.2.20"}]}}]}
JSON
aws route53 change-resource-record-sets --hosted-zone-id $ZONE --change-batch file://records.json --query ChangeInfo.Status --output text
```

Output: `PENDING` (it becomes `INSYNC` within a minute). The addresses `192.0.2.10` (primary) and `192.0.2.20` (secondary) are documentation addresses standing in for your two Regions. A short TTL (30 seconds) lets clients follow a failover quickly.

## Step 4: Ask Route 53, break the primary, ask again

```bash
ask() { aws route53 test-dns-answer --hosted-zone-id $ZONE --record-name app.$ZONE_NAME --record-type A \
  --query RecordData --output text; }
ask
aws lambda update-function-configuration --function-name dop-r53-primary \
  --environment 'Variables={HEALTHY=false}' --query LastUpdateStatus --output text
sleep 20; curl -s -w " %{http_code}\n" https://$HOST/health
```

The first `ask` returns `192.0.2.10`. The endpoint now answers `down 503`. Wait for the health check to notice (about two minutes) and ask again:

```bash
for i in $(seq 1 8); do echo "$(date +%T) $(ask)"; sleep 30; done
```

The answer changes to `192.0.2.20`: Route 53 now hands out the secondary. In the console, **Route 53 > Health checks** shows the check as **Unhealthy**, and its **Monitoring** tab shows the drop.

## Step 5: Fail back

```bash
aws lambda update-function-configuration --function-name dop-r53-primary \
  --environment 'Variables={HEALTHY=true}' --query LastUpdateStatus --output text
for i in $(seq 1 8); do echo "$(date +%T) $(ask)"; sleep 30; done
```

After the health check recovers, the answer returns to `192.0.2.10`. Failback is automatic here; for databases and other stateful tiers you usually want a controlled, manual failback instead (for example with Route 53 Application Recovery Controller routing controls).

## Check your work

- The health check was healthy with a 200 and unhealthy with a 503.
- `test-dns-answer` returned the primary, then the secondary, then the primary again.

## Clean up

```bash
sed 's/"CREATE"/"DELETE"/g' records.json > delete.json
aws route53 change-resource-record-sets --hosted-zone-id $ZONE --change-batch file://delete.json >/dev/null
aws route53 delete-hosted-zone --id $ZONE --query ChangeInfo.Status --output text
aws route53 delete-health-check --health-check-id $HC
aws apigatewayv2 delete-api --api-id $API
aws lambda delete-function --function-name dop-r53-primary
aws logs delete-log-group --log-group-name /aws/lambda/dop-r53-primary 2>/dev/null
aws iam detach-role-policy --role-name dop-r53-lambda --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
aws iam delete-role --role-name dop-r53-lambda
cd ~ && rm -rf ~/dop-r53
```

Delete the hosted zone the same day to avoid its monthly charge.

## Troubleshooting

- **The health check stays unhealthy from the start:** check the path `/health` answers 200 with `curl`, and that the type is `HTTPS` on port 443.
- **`test-dns-answer` never changes:** the health check is not attached to the primary record; look at the record in the console and its **Health check ID**.
- **You want to see a real DNS answer:** install `dig` with `sudo dnf install -y bind-utils`, find a name server with `aws route53 get-hosted-zone --id $ZONE --query 'DelegationSet.NameServers[0]' --output text`, and run `dig +short app.$ZONE_NAME @<that-name-server>`. It returns the same address as `test-dns-answer`.
- **`HostedZoneNotEmpty` when deleting the zone:** delete the two failover records first (the `delete.json` step).
