# Lab: Mask sensitive data in CloudWatch Logs with a data protection policy

**Goal:** add a **data protection policy** to a CloudWatch Logs log group so that email addresses and card numbers written by an application are masked when anyone reads the logs, see who can still read the original with the `logs:Unmask` permission, and query masked logs with CloudWatch Logs Insights.

**Where and cost:** your own AWS account, in AWS CloudShell and the CloudWatch console (us-east-1). About 20 minutes. Data protection is charged per GB of log data scanned (US$0.12 per GB at the time of writing); this lab writes a few KB, so the cost is far under a cent.

**Before you start:** sign in as your admin identity (not root), set the Region to **US East (N. Virginia) us-east-1** and open **AWS CloudShell**. Use one CloudShell tab for the whole lab. The email address and card number below are made-up values.

## 1. A log group with a data protection policy

```bash
LG=/dva/checkout
aws logs create-log-group --log-group-name $LG
aws logs put-retention-policy --log-group-name $LG --retention-in-days 1
cat > dp-policy.json <<'EOF'
{
  "Name": "checkout-data-protection",
  "Description": "Mask emails and card numbers",
  "Version": "2021-06-01",
  "Statement": [
    {
      "Sid": "audit",
      "DataIdentifier": ["arn:aws:dataprotection::aws:data-identifier/EmailAddress",
                         "arn:aws:dataprotection::aws:data-identifier/CreditCardNumber"],
      "Operation": {"Audit": {"FindingsDestination": {}}}
    },
    {
      "Sid": "mask",
      "DataIdentifier": ["arn:aws:dataprotection::aws:data-identifier/EmailAddress",
                         "arn:aws:dataprotection::aws:data-identifier/CreditCardNumber"],
      "Operation": {"Deidentify": {"MaskConfig": {}}}
    }
  ]
}
EOF
aws logs put-data-protection-policy --log-group-identifier $LG --policy-document file://dp-policy.json \
  --query logGroupIdentifier --output text
```

A policy has exactly two statements: an **Audit** statement that counts what it finds (and can send findings to a log group, Firehose or S3), and a **Deidentify** statement that masks the same data identifiers. The identifiers are AWS managed patterns; there are many more, such as `AwsSecretKey`, `IpAddress` and country-specific ones.

## 2. An application writes sensitive data

```bash
aws logs create-log-stream --log-group-name $LG --log-stream-name app-1
python3 - "$LG" <<'EOF'
import json, sys, time
import boto3

logs = boto3.client("logs")
now = int(time.time() * 1000)
lines = [
    {"level": "INFO", "msg": "order placed", "order": 1001, "customer": "ana.silva@example.com"},
    {"level": "ERROR", "msg": "payment failed", "order": 1002, "credit card number": "4532015112830366"},
    {"level": "INFO", "msg": "order shipped", "order": 1001},
]
logs.put_log_events(logGroupName=sys.argv[1], logStreamName="app-1",
                    logEvents=[{"timestamp": now + i, "message": json.dumps(l)} for i, l in enumerate(lines)])
print("written")
EOF
sleep 5
aws logs get-log-events --log-group-name $LG --log-stream-name app-1 --query 'events[].message' --output text | tr '\t' '\n'
```

You see the three events, with the email and the card number replaced by asterisks. The data is masked **when it arrives**: events written before the policy existed stay unmasked. The application's logging bug (writing personal data) is still a bug, but the policy limits who sees the result.

## 3. Unmask with the right permission

```bash
aws logs get-log-events --log-group-name $LG --log-stream-name app-1 --unmask \
  --query 'events[].message' --output text | tr '\t' '\n'
```

Now you see the original values. `--unmask` works only for a caller with the `logs:Unmask` permission; your admin identity has it. A developer role that should read logs without seeing personal data gets `logs:GetLogEvents`, `logs:FilterLogEvents` and `logs:StartQuery` but **not** `logs:Unmask`: for them, `--unmask` fails with `AccessDeniedException`.

## 4. Query masked logs with Logs Insights

1. Open **CloudWatch**, **Logs**, **Logs Insights**, and select the log group `/dva/checkout`.
2. Run this query:

   ```
   fields @timestamp, @message
   | sort @timestamp desc
   ```

   The messages are masked.
3. Run it again with the `unmask` function:

   ```
   fields @timestamp, unmask(@message)
   | sort @timestamp desc
   ```

   With `logs:Unmask`, the original values appear.
4. Open **Logs**, **Log groups**, `/dva/checkout`, then the **Data protection** tab. It shows the policy and, after a few minutes, the count of sensitive data found by the audit statement, by identifier.

You can also set one data protection policy for **all** log groups in the account with `aws logs put-account-policy --policy-type DATA_PROTECTION_POLICY`; a log group policy adds to the account policy.

## Check your work

- `get-log-events` shows asterisks in place of the email address and the card number.
- The same command with `--unmask` shows the original values.
- Logs Insights shows masked messages, and original ones with `unmask(@message)`.

## Clean up

```bash
aws logs delete-data-protection-policy --log-group-identifier $LG
aws logs delete-log-group --log-group-name $LG
rm -f dp-policy.json
```

## Troubleshooting

- **The card number isn't masked**: some identifiers, card numbers among them, also look for a nearby keyword such as "credit card"; keep the key `credit card number` as in the lab, and use a number that passes the Luhn check but isn't a well-known public test number (CloudWatch ignores those, such as `4111111111111111`).
- **Nothing is masked at all**: the events were written before the policy; write them again with the step 2 script (as a new stream, for example `app-2`).
- **`InvalidParameterException` on `put-data-protection-policy`**: the document needs exactly one Audit and one Deidentify statement, listing the same identifiers.
- **The Data protection tab shows no findings**: the counts appear after a few minutes.
