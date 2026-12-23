# Sensitive data in logs: redacting PII and PHI

A developer adds one debug line to find a payment bug: it logs the whole request. A week later, a support engineer searching the logs finds customers' email addresses, phone numbers and card numbers, readable by everyone with log access and kept for 30 days or more. Logs are one of the most common places personal data leaks.

**PII** (personally identifiable information) is data that identifies a person, such as a name, email address or national ID number. **PHI** (protected health information) is health data linked to a person, regulated by laws such as HIPAA in the United States. Many countries, including India with its Digital Personal Data Protection Act, also regulate how personal data is stored and kept.

## Why logs leak data

- **Request and response bodies** logged "just for debugging".
- **Headers** such as `Authorization` and cookies, which carry tokens.
- **Stack traces and error messages** that include the values that failed validation.
- **URLs and query strings**, for example `?email=...` in a request log.
- **Third-party libraries** that log more than you expect at debug level.

Once a sensitive value is stored, it is copied to every sink that matches, and it stays until retention removes it. Cloud Logging doesn't let you edit or delete a single stored entry, so prevention matters most.

## Prevent at the source

The best redaction is never writing the value. Use structured logging with an explicit list of fields:

```python
import json

def log_order(order, message, severity="INFO"):
    print(json.dumps({
        "severity": severity,
        "message": message,
        "orderId": order["id"],
        "customerId": order["customer_id"],   # an internal ID, not an email
        "amount": order["amount"],
    }), flush=True)
```

Good habits:

- **Allow-list fields** instead of logging whole objects.
- Log **internal IDs**, not names, emails or card numbers.
- **Mask** in code when you must show part of a value (`****1234`).
- Keep debug logging off in production, and review logging changes in code review.
- Add a test or lint rule that fails when sensitive field names appear in log calls.

## Redact in a processing pipeline

When you can't change the source, such as a vendor application, or you need a safety net, process logs before they are stored:

1. A **sink** routes the risky logs to a **Pub/Sub** topic.
2. An **exclusion** on the `_Default` sink stops the raw copy from being stored there.
3. A **Dataflow** pipeline reads from Pub/Sub and calls **Sensitive Data Protection** (the service formerly called Cloud Data Loss Prevention) to inspect each entry.
4. Sensitive Data Protection **de-identifies** the values it finds: redaction (remove), masking (`****`), replacement with the type name (`[EMAIL_ADDRESS]`), or **tokenisation** with a key from Cloud KMS, which replaces a value with a consistent token so you can still count or join on it.
5. The pipeline writes the cleaned entries to a log bucket, BigQuery or Cloud Storage.

This adds cost and delay, so use it for the logs that need it, not for everything. Check the current documentation for the Dataflow templates that call Sensitive Data Protection.

## Restrict who can read

Even clean logs deserve least privilege:

- **Log views** expose only a subset of a log bucket. Grant `roles/logging.viewAccessor` on a view so a team sees only its own service's logs.
- **Separate buckets**: route regulated logs to their own bucket, with its own access.
- **Field-level access control** can hide chosen fields of a bucket's entries from users who lack an extra permission. Check the current documentation for setup.
- **CMEK** (customer-managed encryption keys) on log buckets lets you control the key in Cloud KMS that protects stored logs, and revoke it.
- **Data Access audit logs** on Cloud Logging record who read the logs.

## Retention and deletion

- Set the regulated bucket's **retention** to what the rules require, and no longer.
- Logs age out at the end of retention; you can't delete single entries, so a leak stays until it expires or you delete the bucket.
- A **locked** bucket's retention can't be shortened, which suits audit evidence but not data you may need to remove.
- Write your retention decision down with the legal or compliance owner.

## Worked example

A clinic's booking service logged patient names and phone numbers in error messages. The team fixes the code to log booking IDs only, adds a test that fails on `phone` or `name` in log calls, and routes the old service's logs through Pub/Sub and Dataflow with Sensitive Data Protection while the fix rolls out. The cleaned logs go to a dedicated bucket with a log view for support staff, CMEK, and a retention set by the compliance team.

## Try it

1. In **Logging > Logs Explorer**, search your own project for `jsonPayload.email:*` or `textPayload:"@"` to see whether emails appear.
2. In the console, open **Security > Sensitive Data Protection** and look at the built-in infoTypes (such as `EMAIL_ADDRESS` and `CREDIT_CARD_NUMBER`).
3. Clean up: nothing was created.

## Exam tips

- Best answer first: don't log the data. Redaction pipelines are for sources you can't change.
- PII redaction in logs points to Pub/Sub, Dataflow and Sensitive Data Protection, with an exclusion so the raw copy isn't stored.
- Restricting who sees which logs points to log views and separate buckets, not to deleting entries.
- CMEK on log buckets gives you control of the encryption key.

## Key terms

- **PII / PHI**: personal and health data that identifies a person.
- **Sensitive Data Protection**: Google Cloud's service for finding and de-identifying sensitive data.
- **De-identification**: redaction, masking, replacement or tokenisation of sensitive values.
- **Log view**: a restricted subset of a log bucket you can grant access to.
- **CMEK**: encryption with a key you manage in Cloud KMS.
