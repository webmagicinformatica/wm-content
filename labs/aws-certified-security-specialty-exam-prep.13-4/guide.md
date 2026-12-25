# Lab: Rotate a secret with a custom Lambda function and read its version stages

**Goal:** turn on **automatic rotation** for a Secrets Manager secret with your own rotation Lambda function. Follow the four rotation steps (`createSecret`, `setSecret`, `testSecret`, `finishSecret`), watch the **staging labels** `AWSPENDING`, `AWSCURRENT` and `AWSPREVIOUS` move between versions, and see how applications keep working during a rotation and can roll back.

**Where and cost:** your own AWS account, in AWS CloudShell and the Secrets Manager console, Region us-east-1. About 25 minutes. A secret costs US$0.40 a month, prorated by the hour, so about a cent for the time this lab takes, or nothing while your account is in the Secrets Manager free trial for new secrets; API calls cost US$0.05 per 10,000. A few Lambda invocations are within the Lambda always-free allowance. You delete the secret at the end with no recovery window, so it stops costing at once.

**Before you start:** sign in as your admin identity (not root), switch the console to **US East (N. Virginia) us-east-1**, and open **CloudShell**. Use one CloudShell tab for the whole lab.

## Part 1: A secret

```bash
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
SECRET_ARN=$(aws secretsmanager create-secret --name scs-lab/partner-api-key \
  --description "API key for the partner integration" \
  --secret-string "$(aws secretsmanager get-random-password --password-length 32 --exclude-punctuation --query RandomPassword --output text)" \
  --query ARN --output text)
aws secretsmanager list-secret-version-ids --secret-id $SECRET_ARN --query 'Versions[].[VersionId, join(`,`, VersionStages)]' --output text
```

One version, labelled `AWSCURRENT`. Applications always ask for `AWSCURRENT` (the default for `get-secret-value`), never for a fixed version ID.

## Part 2: The rotation function

```bash
cat > rotate.py <<'EOF'
import boto3

sm = boto3.client("secretsmanager")


def lambda_handler(event, context):
    arn, token, step = event["SecretId"], event["ClientRequestToken"], event["Step"]
    print(f"step={step} token={token}")
    if step == "createSecret":
        try:  # already created on an earlier attempt?
            sm.get_secret_value(SecretId=arn, VersionId=token, VersionStage="AWSPENDING")
        except sm.exceptions.ResourceNotFoundException:
            new = sm.get_random_password(PasswordLength=32, ExcludePunctuation=True)["RandomPassword"]
            sm.put_secret_value(SecretId=arn, ClientRequestToken=token, SecretString=new, VersionStages=["AWSPENDING"])
    elif step == "setSecret":
        pass  # a real function would register the new key with the partner, or set the new database password
    elif step == "testSecret":
        pass  # a real function would sign in with the AWSPENDING value to prove it works
    elif step == "finishSecret":
        versions = sm.describe_secret(SecretId=arn)["VersionIdsToStages"]
        current = next(v for v, stages in versions.items() if "AWSCURRENT" in stages)
        if current != token:
            sm.update_secret_version_stage(SecretId=arn, VersionStage="AWSCURRENT",
                                           MoveToVersionId=token, RemoveFromVersionId=current)
EOF
zip -q rotate.zip rotate.py
cat > lambda-trust.json <<'EOF'
{"Version": "2012-10-17", "Statement": [{"Effect": "Allow", "Principal": {"Service": "lambda.amazonaws.com"}, "Action": "sts:AssumeRole"}]}
EOF
aws iam create-role --role-name scs-lab-rotation --assume-role-policy-document file://lambda-trust.json --query Role.Arn --output text
aws iam attach-role-policy --role-name scs-lab-rotation --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
aws iam put-role-policy --role-name scs-lab-rotation --policy-name rotate-one-secret --policy-document "{\"Version\":\"2012-10-17\",\"Statement\":[
 {\"Effect\":\"Allow\",\"Action\":[\"secretsmanager:DescribeSecret\",\"secretsmanager:GetSecretValue\",\"secretsmanager:PutSecretValue\",\"secretsmanager:UpdateSecretVersionStage\"],\"Resource\":\"$SECRET_ARN\"},
 {\"Effect\":\"Allow\",\"Action\":\"secretsmanager:GetRandomPassword\",\"Resource\":\"*\"}]}"
sleep 10
FN_ARN=$(aws lambda create-function --function-name scs-lab-rotate --runtime python3.13 --handler rotate.lambda_handler \
  --role arn:aws:iam::$ACCOUNT_ID:role/scs-lab-rotation --zip-file fileb://rotate.zip --timeout 30 \
  --query FunctionArn --output text)
aws lambda add-permission --function-name scs-lab-rotate --statement-id secretsmanager \
  --action lambda:InvokeFunction --principal secretsmanager.amazonaws.com \
  --source-arn $SECRET_ARN --source-account $ACCOUNT_ID --query Statement --output text > /dev/null
aws lambda wait function-active-v2 --function-name scs-lab-rotate
```

The function's role can rotate **this one secret** and nothing else. The function's resource policy lets Secrets Manager invoke it, but only for this secret (`--source-arn`), which also protects against the confused deputy.

Secrets Manager calls the function four times per rotation, once per step:

1. **`createSecret`**: create a new version labelled `AWSPENDING`.
2. **`setSecret`**: change the credential in the service it protects (the database or the partner).
3. **`testSecret`**: check the new credential works.
4. **`finishSecret`**: move `AWSCURRENT` to the new version; the old one becomes `AWSPREVIOUS`.

## Part 3: Turn on rotation

```bash
aws secretsmanager rotate-secret --secret-id $SECRET_ARN --rotation-lambda-arn $FN_ARN \
  --rotation-rules AutomaticallyAfterDays=30 --query VersionId --output text
sleep 20
aws secretsmanager list-secret-version-ids --secret-id $SECRET_ARN --query 'Versions[].[VersionId, join(`,`, VersionStages)]' --output text
```

`rotate-secret` sets the schedule (every 30 days) and, by default, **rotates immediately**. Twenty seconds later there are two versions: the new one is `AWSCURRENT` (it may also still show `AWSPENDING`, which is normal), and the original is `AWSPREVIOUS`.

Read the four steps in the function's log:

```bash
aws logs filter-log-events --log-group-name /aws/lambda/scs-lab-rotate --filter-pattern '"step="' \
  --query 'events[].message' --output text | tr '\t' '\n'
```

You see `step=createSecret`, `step=setSecret`, `step=testSecret` and `step=finishSecret`, all with the same token, which is the new version's ID.

## Part 4: Rotate again and roll back

```bash
OLD=$(aws secretsmanager get-secret-value --secret-id $SECRET_ARN --query SecretString --output text)
aws secretsmanager rotate-secret --secret-id $SECRET_ARN --query VersionId --output text
sleep 20
NEW=$(aws secretsmanager get-secret-value --secret-id $SECRET_ARN --query SecretString --output text)
PREV=$(aws secretsmanager get-secret-value --secret-id $SECRET_ARN --version-stage AWSPREVIOUS --query SecretString --output text)
[ "$OLD" != "$NEW" ] && [ "$OLD" = "$PREV" ] && echo "rotated: the old value is now AWSPREVIOUS"
```

Output: `rotated: the old value is now AWSPREVIOUS`. Applications that read `AWSCURRENT` get the new value on their next read. If they cache it, they should refresh it when a call fails with an authentication error. If a rotation breaks something, you can move `AWSCURRENT` back:

```bash
CUR_ID=$(aws secretsmanager describe-secret --secret-id $SECRET_ARN --query 'VersionIdsToStages' --output json | \
  python3 -c "import sys, json; print([v for v, s in json.load(sys.stdin).items() if 'AWSCURRENT' in s][0])")
PREV_ID=$(aws secretsmanager describe-secret --secret-id $SECRET_ARN --query 'VersionIdsToStages' --output json | \
  python3 -c "import sys, json; print([v for v, s in json.load(sys.stdin).items() if 'AWSPREVIOUS' in s][0])")
aws secretsmanager update-secret-version-stage --secret-id $SECRET_ARN --version-stage AWSCURRENT \
  --move-to-version-id $PREV_ID --remove-from-version-id $CUR_ID --query Name --output text
[ "$(aws secretsmanager get-secret-value --secret-id $SECRET_ARN --query SecretString --output text)" = "$OLD" ] && echo "rolled back"
```

Output: `rolled back`. If a rollback leaves `AWSPENDING` on a version that isn't `AWSCURRENT`, the next rotation fails with "A previous rotation isn't complete"; remove the label first with `update-secret-version-stage --version-stage AWSPENDING --remove-from-version-id <id>`.

In the console, open **Secrets Manager**, `scs-lab/partner-api-key`, the **Rotation** tab: rotation is **Enabled**, with the schedule, the Lambda function and the last and next rotation dates. For Amazon RDS, Aurora, Redshift and DocumentDB, **managed rotation** and AWS-provided rotation functions do the same without your own code.

## Check your work

- After the first rotation, the secret had an `AWSCURRENT` and an `AWSPREVIOUS` version.
- The log showed all four steps.
- The second rotation changed the value, and moving `AWSCURRENT` back restored the old value.

## Clean up

```bash
aws secretsmanager delete-secret --secret-id $SECRET_ARN --force-delete-without-recovery --query Name --output text
aws lambda delete-function --function-name scs-lab-rotate
aws logs delete-log-group --log-group-name /aws/lambda/scs-lab-rotate
aws iam delete-role-policy --role-name scs-lab-rotation --policy-name rotate-one-secret
aws iam detach-role-policy --role-name scs-lab-rotation --policy-arn arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole
aws iam delete-role --role-name scs-lab-rotation
unset OLD NEW PREV
rm -f rotate.py rotate.zip lambda-trust.json
```

Without `--force-delete-without-recovery`, a deleted secret waits 7 to 30 days (default 30) before it is really deleted, and can be restored in that time.

## Troubleshooting

- **Only one version after `rotate-secret`**: the rotation failed. Read the function's log with the `filter-log-events` command (without the filter pattern), and look in CloudTrail for `RotationFailed`.
- **`AccessDeniedException` in the log**: the role policy must name the secret's full ARN; check `echo $SECRET_ARN`.
- **`InvalidRequestException: A previous rotation isn't complete`**: a version is still labelled `AWSPENDING`; wait a minute and run `rotate-secret` again. The function reuses the pending version on a retry.
- **`rotate-secret` fails saying Secrets Manager can't invoke the function**: run the `add-permission` command again.
