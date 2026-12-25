# Lab: S3 from code: multipart uploads, event notifications to Lambda and a clean-up rule

**Goal:** upload a large file with the AWS SDK for Python and see it go up as a **multipart upload**, trigger a Lambda function from an **S3 event notification** filtered by prefix and suffix, have the function read and tag each new object, and add a lifecycle rule that removes abandoned multipart uploads.

**Where and cost:** your own AWS account, in AWS CloudShell (us-east-1). About 25 minutes. Storing about 25 MB for under an hour, a few dozen requests and a few Lambda invocations cost a fraction of a cent on your credits. Delete the bucket at the end.

**Before you start:** sign in as your admin identity (not root), set the Region to **US East (N. Virginia) us-east-1** and open **AWS CloudShell**. Use one CloudShell tab for the whole lab.

## 1. A bucket

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
BUCKET=dva-uploads-$ACCOUNT
aws s3api create-bucket --bucket $BUCKET --query Location --output text
```

Output: `/dva-uploads-...`. In `us-east-1`, `create-bucket` needs no location constraint.

## 2. Upload a large file with multipart

Create a 20 MB file and upload it with boto3, with a multipart threshold of 8 MB and parts of 8 MB:

```bash
head -c 20971520 /dev/urandom > big.bin
python3 - "$BUCKET" <<'EOF'
import sys
import boto3
from boto3.s3.transfer import TransferConfig

bucket = sys.argv[1]
cfg = TransferConfig(multipart_threshold=8 * 1024 * 1024, multipart_chunksize=8 * 1024 * 1024, max_concurrency=4)
boto3.client("s3").upload_file("big.bin", bucket, "raw/big.bin", Config=cfg)
print("uploaded")
EOF
aws s3api head-object --bucket $BUCKET --key raw/big.bin --query '[ContentLength, ETag]' --output text
```

The `ETag` ends in `-3`: the object was uploaded in three parts (8 + 8 + 4 MB), sent in parallel. `upload_file` chooses multipart by itself above the threshold, retries failed parts and completes the upload. AWS recommends multipart for objects over 100 MB; it is required above 5 GB. A single-part object's ETag has no `-N` suffix.

## 3. A function that reacts to new objects

```bash
cat > lambda-trust.json <<'EOF'
{"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Principal": {"Service": "lambda.amazonaws.com"}, "Action": "sts:AssumeRole"}]}
EOF
aws iam create-role --role-name dva-uploads-fn-role --assume-role-policy-document file://lambda-trust.json --query Role.Arn --output text
aws iam attach-role-policy --role-name dva-uploads-fn-role \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
aws iam put-role-policy --role-name dva-uploads-fn-role --policy-name read-and-tag --policy-document \
  "{\"Version\":\"2012-10-17\",\"Statement\":[{\"Effect\":\"Allow\",\"Action\":[\"s3:GetObject\",\"s3:PutObjectTagging\"],\"Resource\":\"arn:aws:s3:::$BUCKET/incoming/*\"}]}"
cat > app.py <<'EOF'
import json
import urllib.parse

import boto3

s3 = boto3.client("s3")


def lambda_handler(event, context):
    for record in event["Records"]:
        bucket = record["s3"]["bucket"]["name"]
        key = urllib.parse.unquote_plus(record["s3"]["object"]["key"])  # keys arrive URL-encoded
        body = s3.get_object(Bucket=bucket, Key=key)["Body"].read()
        lines = body.count(b"\n")
        s3.put_object_tagging(Bucket=bucket, Key=key,
                              Tagging={"TagSet": [{"Key": "lines", "Value": str(lines)}]})
        print(json.dumps({"event": record["eventName"], "key": key, "lines": lines}))
EOF
zip -q fn.zip app.py
sleep 10
FN_ARN=$(aws lambda create-function --function-name dva-uploads --runtime python3.13 --handler app.lambda_handler \
  --role arn:aws:iam::$ACCOUNT:role/dva-uploads-fn-role --zip-file fileb://fn.zip --timeout 10 \
  --query FunctionArn --output text)
aws lambda wait function-active-v2 --function-name dva-uploads
```

The function's permissions cover only `incoming/` objects in this bucket. Object keys in S3 events are URL-encoded (a space arrives as `+`), so the code decodes them.

## 4. Connect the bucket to the function

S3 must be allowed to invoke the function, and only for this bucket in your account:

```bash
aws lambda add-permission --function-name dva-uploads --statement-id s3-invoke \
  --action lambda:InvokeFunction --principal s3.amazonaws.com \
  --source-arn arn:aws:s3:::$BUCKET --source-account $ACCOUNT --query Statement --output text > /dev/null
cat > notif.json <<EOF
{"LambdaFunctionConfigurations": [{
  "Id": "csv-in-incoming",
  "LambdaFunctionArn": "$FN_ARN",
  "Events": ["s3:ObjectCreated:*"],
  "Filter": {"Key": {"FilterRules": [{"Name": "prefix", "Value": "incoming/"}, {"Name": "suffix", "Value": ".csv"}]}}
}]}
EOF
aws s3api put-bucket-notification-configuration --bucket $BUCKET --notification-configuration file://notif.json
```

No output means it worked. S3 checks it can invoke the function when you save the configuration, which is why the permission comes first.

## 5. Test the filter

```bash
printf 'id,name\n1,Ana\n2,Ben\n3,Chen\n' > people.csv
aws s3 cp people.csv s3://$BUCKET/incoming/people.csv
aws s3 cp people.csv s3://$BUCKET/incoming/people.txt
aws s3 cp people.csv s3://$BUCKET/archive/people.csv
sleep 15
aws logs filter-log-events --log-group-name /aws/lambda/dva-uploads --filter-pattern '{ $.key = "*" }' \
  --query 'events[].message' --output text
aws s3api get-object-tagging --bucket $BUCKET --key incoming/people.csv --query TagSet --output text
```

Only one log line appears, for `incoming/people.csv` with `"lines": 4`, and the object has the tag `lines 4`. The `.txt` file and the `archive/` file didn't match the prefix and suffix filter, so the function was never invoked for them.

A trap to avoid: if a function writes back into the same prefix and suffix that triggers it, it triggers itself in a loop. Here it only adds a tag, which isn't an `ObjectCreated` event. Write outputs to another prefix or bucket.

## 6. Clean up abandoned multipart uploads automatically

A multipart upload that is started and never completed or aborted keeps its parts, and you pay for them, but they don't show up as objects. A lifecycle rule removes them:

```bash
aws s3api put-bucket-lifecycle-configuration --bucket $BUCKET --lifecycle-configuration \
  '{"Rules":[{"ID":"abort-incomplete-mpu","Status":"Enabled","Filter":{},"AbortIncompleteMultipartUpload":{"DaysAfterInitiation":7}}]}'
aws s3api list-multipart-uploads --bucket $BUCKET --query 'length(Uploads || `[]`)'
```

The last command prints `0`: your upload completed, so nothing is left over. With the rule, any upload left unfinished for 7 days is removed. This rule belongs on every bucket that receives multipart uploads.

## Check your work

- `raw/big.bin` has an ETag ending in `-3`.
- The function ran once, for `incoming/people.csv` only, and tagged it `lines=4`.
- The bucket has the `abort-incomplete-mpu` lifecycle rule.

## Clean up

```bash
aws s3 rb s3://$BUCKET --force
aws lambda delete-function --function-name dva-uploads
aws iam delete-role-policy --role-name dva-uploads-fn-role --policy-name read-and-tag
aws iam detach-role-policy --role-name dva-uploads-fn-role --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
aws iam delete-role --role-name dva-uploads-fn-role
aws logs delete-log-group --log-group-name /aws/lambda/dva-uploads
rm -f big.bin people.csv lambda-trust.json app.py fn.zip notif.json
```

## Troubleshooting

- **`put-bucket-notification-configuration` fails with `Unable to validate the following destination configurations`**: the `add-permission` step is missing or names another bucket; run it again and retry.
- **No log line after the upload**: wait 30 seconds; check the key starts with `incoming/` and ends with `.csv` exactly (filters are case-sensitive).
- **`AccessDenied` in the function's log**: the inline policy covers `incoming/*` only, and only `GetObject` and `PutObjectTagging`.
- **The ETag has no `-3`**: the file was below the threshold; check `big.bin` is 20 MB with `ls -l big.bin`.
