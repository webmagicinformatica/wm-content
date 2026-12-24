# Lab: Find and mask personal data with Sensitive Data Protection

**Goal:** use Sensitive Data Protection to find personal data in text and return it masked, the way a pipeline would protect customer data before storing or logging it.

**Where and cost:** your `pca-lab` project, in Cloud Shell. About 20 minutes. A few small requests fall within the free monthly allowance for content inspection.

**Before you start:** continue in the project from the earlier labs. All data in this lab is made up; never paste real personal data into a lab.

```bash
export PROJECT=$(gcloud config get-value project)
```

## Enable the API

1. Enable the Sensitive Data Protection API (its service name is still `dlp`):

   ```bash
   gcloud services enable dlp.googleapis.com
   ```

## Write some test text

2. Create a short text with a made-up name, email address and a test card number:

   ```bash
   export TEXT="Customer Priya Sharma (priya.sharma@example.com) paid with card 4111 1111 1111 1111 on 3 March."
   ```

   `4111 1111 1111 1111` is a well-known test number, not a real card.

## Inspect the text

3. Call `content:inspect` for three infoTypes, asking for the matched text in the results:

   ```bash
   curl -s -X POST \
     -H "Authorization: Bearer $(gcloud auth print-access-token)" \
     -H "x-goog-user-project: $PROJECT" \
     -H "Content-Type: application/json" \
     "https://dlp.googleapis.com/v2/projects/$PROJECT/locations/global/content:inspect" \
     -d "{\"item\":{\"value\":\"$TEXT\"},\"inspectConfig\":{\"infoTypes\":[{\"name\":\"EMAIL_ADDRESS\"},{\"name\":\"PERSON_NAME\"},{\"name\":\"CREDIT_CARD_NUMBER\"}],\"includeQuote\":true}}" \
     | python3 -c "import sys,json; [print(f['infoType']['name'], f['likelihood'], f.get('quote')) for f in json.load(sys.stdin)['result'].get('findings',[])]"
   ```

   You'll see one line per finding: `EMAIL_ADDRESS`, `PERSON_NAME` and `CREDIT_CARD_NUMBER`, each with a likelihood such as `LIKELY` or `VERY_LIKELY` and the quoted text. The likelihood is how confident the detector is; pipelines often act only on `LIKELY` and above.

## Mask the sensitive values

4. Call `content:deidentify` with a character mask for the email address and card number:

   ```bash
   curl -s -X POST \
     -H "Authorization: Bearer $(gcloud auth print-access-token)" \
     -H "x-goog-user-project: $PROJECT" \
     -H "Content-Type: application/json" \
     "https://dlp.googleapis.com/v2/projects/$PROJECT/locations/global/content:deidentify" \
     -d "{\"item\":{\"value\":\"$TEXT\"},\"inspectConfig\":{\"infoTypes\":[{\"name\":\"EMAIL_ADDRESS\"},{\"name\":\"CREDIT_CARD_NUMBER\"}]},\"deidentifyConfig\":{\"infoTypeTransformations\":{\"transformations\":[{\"primitiveTransformation\":{\"characterMaskConfig\":{\"maskingCharacter\":\"#\"}}}]}}}" \
     | python3 -c "import sys,json; print(json.load(sys.stdin)['item']['value'])"
   ```

   The text comes back with the email address and card number replaced by `#` characters, while the rest of the sentence is unchanged. In a real design, this step runs before data is written to logs or an analytics table.

## Look for the audit trail

5. In the console, go to **Logging > Logs Explorer** and run this query:

   ```
   protoPayload.serviceName=("dlp.googleapis.com" OR "serviceusage.googleapis.com")
   ```

   - Enabling the API in step 1 is an administrative change, so you'll see an **Admin Activity** entry under the Service Usage API (`serviceusage.googleapis.com`).
   - The inspect and de-identify calls read data, so they'd be recorded as **Data Access** audit logs. Those are off by default for most services, so you'll probably see no entries for them. To record them, you'd turn them on in **IAM & Admin > Audit Logs** for the Sensitive Data Protection API. Note the difference; it comes up in compliance questions.

## Check your work

- The inspect call returned findings for `EMAIL_ADDRESS`, `PERSON_NAME` and `CREDIT_CARD_NUMBER`.
- The de-identify call returned the text with the email address and card number masked.

## Clean up

Nothing was stored. Disable the API if you won't use it again:

```bash
gcloud services disable dlp.googleapis.com
```
