# Masking sensitive data: CloudWatch Logs data protection and SNS message data protection

A developer adds a debug line that logs the whole sign-up request. Now every customer's email address, and sometimes a card number, sits in CloudWatch Logs, readable by everyone who can read the log group. The same data flows into an SNS topic that emails the support team. Nobody meant to leak anything, and that is the point: sensitive data ends up in logs and messages by accident, so the protection has to be automatic.

## Start with data classification

You can only protect what you have named. A **data classification** scheme (for example public, internal, confidential, restricted) says which data types are sensitive: personal data such as names and email addresses, financial data such as card numbers, and credentials such as access keys. Those types become the **data identifiers** your policies look for.

## CloudWatch Logs data protection policies

A **data protection policy** on a log group (or one account-level policy for all log groups) scans log events as they arrive.

- **Managed data identifiers** detect common types: email addresses, credit card numbers, AWS secret access keys, many national ID and health data formats, and more. Check the documentation for the current list.
- **Custom data identifiers** use your own regular expression, for example an internal customer ID.
- **Audit** operation: records findings and can send audit reports to another log group, an S3 bucket or Amazon Data Firehose.
- **De-identify** operation: **masks** matching values. Data is masked by default for everyone viewing the log events.
- **Unmask**: only principals with the `logs:Unmask` permission can see the original values, in the console or through API calls such as `GetLogEvents` with the unmask option. Grant it to very few roles.

Points to remember:

- The policy applies to events ingested **after** it is set. It does not mask data that was already there.
- CloudWatch publishes a metric for log events with findings, so you can alarm on new leaks.
- Data protection is charged by the amount of data scanned; check the CloudWatch pricing page.

A policy document looks like this:

```json
{
  "Name": "mask-emails",
  "Version": "2021-06-01",
  "Statement": [
    {"Sid": "audit", "DataIdentifier": ["arn:aws:dataprotection::aws:data-identifier/EmailAddress"],
     "Operation": {"Audit": {"FindingsDestination": {}}}},
    {"Sid": "mask", "DataIdentifier": ["arn:aws:dataprotection::aws:data-identifier/EmailAddress"],
     "Operation": {"Deidentify": {"MaskConfig": {}}}}
  ]
}
```

Every policy needs an audit statement and a de-identify statement for the same identifiers.

## SNS message data protection

Amazon SNS can apply a **message data protection policy** to a topic. It inspects messages and can:

- **Audit**: record findings for sensitive data, with no change to the message.
- **De-identify**: **mask** (replace characters) or **redact** (remove) the sensitive data.
- **Deny**: block the message.

Each statement says whether it applies on **inbound** (when a publisher sends to the topic) or **outbound** (when SNS delivers to a subscription) traffic, and to which principals. For example, deny publishing of card numbers from every application except the payments service, and mask email addresses on delivery to the support team's email endpoint.

## Other places sensitive data hides

| Where | Control |
|---|---|
| Objects in S3 | Amazon Macie finds sensitive data; then you fix access or delete |
| Prompts and responses of a generative AI app | Amazon Bedrock Guardrails sensitive information filters (block or mask) |
| Logs | CloudWatch Logs data protection policies |
| Notifications and messages | SNS message data protection |

The best fix is still at the source: don't log whole requests. Masking is the safety net for when someone does.

## Worked example

A shop's sign-up service logs requests to the log group `/shop/signup`.

1. Classification names email addresses and card numbers as restricted.
2. A data protection policy on `/shop/signup` audits and masks `EmailAddress` and `CreditCardNumber`, sending findings to an S3 bucket in the security account.
3. Only the incident responder role has `logs:Unmask`.
4. A CloudWatch alarm on the findings metric tells the team when a new leak starts, so they fix the code.
5. The SNS topic that alerts support has a policy that masks email addresses outbound and denies any inbound message with a card number.

## Try it

A log group with a few events costs very little; check the CloudWatch pricing page. In AWS CloudShell, us-east-1:

1. Create a log group and stream, and save the policy above as `policy.json`:
```bash
aws logs create-log-group --log-group-name /demo/masking
aws logs put-retention-policy --log-group-name /demo/masking --retention-in-days 1
aws logs create-log-stream --log-group-name /demo/masking --log-stream-name s1
aws logs put-data-protection-policy --log-group-identifier /demo/masking --policy-document file://policy.json
```
2. Send an event with an email address and read it back:
```bash
aws logs put-log-events --log-group-name /demo/masking --log-stream-name s1 \
  --log-events timestamp=$(date +%s000),message="signup from asha@example.com"
aws logs get-log-events --log-group-name /demo/masking --log-stream-name s1 --query 'events[].message'
```
After a few seconds you should see the address replaced by asterisks.
3. Run the same `get-log-events` command with `--unmask`. As an admin with `logs:Unmask` you see the address; a role without that permission can't.
4. Clean up: `aws logs delete-log-group --log-group-name /demo/masking` and `rm policy.json`.

## Exam tips

- "Mask sensitive data in logs with no code change" means a CloudWatch Logs data protection policy.
- Masked data is hidden from everyone except principals with `logs:Unmask`.
- Policies don't mask events ingested before the policy existed.
- SNS message data protection can audit, de-identify or deny, inbound or outbound.
- Sensitive data in S3 points to Macie; in model prompts and responses, to Bedrock Guardrails.

## Key terms

- **Data identifier**: a pattern for a sensitive data type, managed or custom.
- **De-identify**: mask or redact sensitive values.
- **logs:Unmask**: the permission to see masked log data.
- **Data classification**: labelling data by sensitivity.
