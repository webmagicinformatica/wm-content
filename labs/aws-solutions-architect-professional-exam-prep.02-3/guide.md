# Lab: A data perimeter on an S3 bucket, previewed with IAM Access Analyzer

## Goal

Write the resource side of a data perimeter: a bucket policy that refuses any principal outside your account and any request without TLS. Before applying it, use IAM Access Analyzer **access previews** to see what external access a proposed policy would grant, with and without the perimeter statement, then validate and apply it.

## Where and cost

- Your own AWS account: AWS CloudShell in us-east-1.
- About 30 minutes.
- Cost: nothing. An account analyzer for external access, access previews and policy validation have no charge; the bucket holds one tiny object.

## Before you start

- Watch the lesson "Data perimeters on AWS: trusted identities, trusted resources and expected networks".
- Sign in as your admin identity in **us-east-1** and open CloudShell.
- In an organization you would use `aws:PrincipalOrgID` (trusted identities in your organization) and attach the same idea as a resource control policy (RCP) to many accounts at once. This lab uses one account, so it uses `aws:PrincipalAccount`.

## Step 1: Create the bucket and an external access analyzer

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
B=sap-perimeter-$ACCOUNT
aws s3 mb s3://$B
echo "confidential" > data.txt; aws s3 cp data.txt s3://$B/data.txt
ANALYZER=$(aws accessanalyzer create-analyzer --analyzer-name sap-external \
  --type ACCOUNT --query arn --output text)
echo $ANALYZER
```

If you already have an account analyzer in us-east-1, the create call fails with `ConflictException` or a quota error; use the existing one instead: `ANALYZER=$(aws accessanalyzer list-analyzers --type ACCOUNT --query 'analyzers[0].arn' --output text)`.

## Step 2: Preview a policy that shares the bucket with another account

A partner team asks for read access from account `111122223333` (an example ID). Preview it before applying anything:

```bash
cat > share.json <<JSON
{"Version":"2012-10-17","Statement":[
 {"Sid":"PartnerRead","Effect":"Allow","Principal":{"AWS":"arn:aws:iam::111122223333:root"},
  "Action":"s3:GetObject","Resource":"arn:aws:s3:::$B/*"}]}
JSON
jq -n --arg arn "arn:aws:s3:::$B" --rawfile p share.json \
  '{($arn): {s3Bucket: {bucketPolicy: $p}}}' > preview1.json
P1=$(aws accessanalyzer create-access-preview --analyzer-arn $ANALYZER \
  --configurations file://preview1.json --query id --output text)
sleep 10
aws accessanalyzer list-access-preview-findings --access-preview-id $P1 --analyzer-arn $ANALYZER \
  --query 'findings[].[changeType,status,principal.AWS,action[0]]' --output table
```

The table shows one finding: change type `NEW`, status `ACTIVE`, principal `111122223333`, action `s3:GetObject`. The analyzer proved, from the policy text alone, that this policy would let a principal outside your zone of trust read the bucket. If the list is empty, wait a few seconds and run the last command again (`aws accessanalyzer get-access-preview --access-preview-id $P1 --analyzer-arn $ANALYZER --query accessPreview.status` should say `COMPLETED`).

## Step 3: Write the perimeter and preview again

Add two deny statements. The first is the identity perimeter: deny anyone whose account is not yours, unless an AWS service is acting for you. The second refuses plain HTTP.

```bash
cat > perimeter.json <<JSON
{"Version":"2012-10-17","Statement":[
 {"Sid":"PartnerRead","Effect":"Allow","Principal":{"AWS":"arn:aws:iam::111122223333:root"},
  "Action":"s3:GetObject","Resource":"arn:aws:s3:::$B/*"},
 {"Sid":"EnforceIdentityPerimeter","Effect":"Deny","Principal":"*","Action":"s3:*",
  "Resource":["arn:aws:s3:::$B","arn:aws:s3:::$B/*"],
  "Condition":{"StringNotEqualsIfExists":{"aws:PrincipalAccount":"$ACCOUNT"},
               "BoolIfExists":{"aws:PrincipalIsAWSService":"false"}}},
 {"Sid":"DenyInsecureTransport","Effect":"Deny","Principal":"*","Action":"s3:*",
  "Resource":["arn:aws:s3:::$B","arn:aws:s3:::$B/*"],
  "Condition":{"Bool":{"aws:SecureTransport":"false"}}}]}
JSON
jq -n --arg arn "arn:aws:s3:::$B" --rawfile p perimeter.json \
  '{($arn): {s3Bucket: {bucketPolicy: $p}}}' > preview2.json
P2=$(aws accessanalyzer create-access-preview --analyzer-arn $ANALYZER \
  --configurations file://preview2.json --query id --output text)
sleep 10
aws accessanalyzer list-access-preview-findings --access-preview-id $P2 --analyzer-arn $ANALYZER \
  --query 'findings[].[changeType,status,principal.AWS]' --output table
```

The output is empty (no findings). The allow statement is still in the policy, but the perimeter deny overrides it for every principal outside your account, so no external access remains. This is the point of a perimeter: a mistaken allow added later cannot open the data.

## Step 4: Validate and apply the perimeter (without the partner grant)

Drop the partner statement, validate the policy, check it is not public, and apply it:

```bash
jq '.Statement |= map(select(.Sid != "PartnerRead"))' perimeter.json > final.json
aws accessanalyzer validate-policy --policy-type RESOURCE_POLICY \
  --validate-policy-resource-type AWS::S3::Bucket --policy-document file://final.json \
  --query 'findings[].[findingType,issueCode]' --output table
aws accessanalyzer check-no-public-access --resource-type AWS::S3::Bucket \
  --policy-document file://final.json --query result --output text
aws s3api put-bucket-policy --bucket $B --policy file://final.json
```

- `validate-policy` returns no `ERROR` or `SECURITY_WARNING` rows (an empty table is a pass).
- `check-no-public-access` prints `PASS`.
- `put-bucket-policy` prints nothing.

## Step 5: Test from inside and outside

```bash
aws s3 cp s3://$B/data.txt -
curl -s -o /dev/null -w "%{http_code}\n" https://$B.s3.amazonaws.com/data.txt
curl -s -o /dev/null -w "%{http_code}\n" http://$B.s3.amazonaws.com/data.txt
```

- Your admin identity reads `confidential`: it is inside the perimeter and uses HTTPS.
- Both anonymous `curl` calls print `403`. The plain-HTTP request is refused by `DenyInsecureTransport` as well as by the lack of any allow.

## Check your work

- The first preview showed an active `NEW` finding for account `111122223333`.
- The second preview, with the perimeter deny, showed no findings.
- The applied policy passes validation and the public access check, your own reads still work and anonymous requests get `403`.

## Clean up

```bash
aws s3api delete-bucket-policy --bucket $B
aws s3 rb s3://$B --force
aws accessanalyzer delete-analyzer --analyzer-name sap-external
```

Skip the last command if you reused an analyzer you already had. Access previews need no clean-up.

## Troubleshooting

- **`ValidationException` on `create-access-preview`:** the analyzer must be of type `ACCOUNT` and in the same Region as the bucket (us-east-1). Organization analyzers cannot create previews.
- **The second preview still shows a finding:** check that `$ACCOUNT` was replaced by your 12-digit ID in `perimeter.json` (`grep PrincipalAccount perimeter.json`).
- **You locked yourself out:** a perimeter deny with the wrong account ID can block you. Sign in as the root user only if needed, and delete the bucket policy from **S3 > bucket > Permissions > Bucket policy > Delete**.
- **`jq: error` about `--rawfile`:** use CloudShell, whose `jq` supports it (version 1.6 or later).
