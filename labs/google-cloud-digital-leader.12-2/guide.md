# Lab: Find and mask personal data with Sensitive Data Protection

**Goal:** use Sensitive Data Protection to find personal data (names, email addresses, phone numbers and card numbers) in a piece of text, then mask it before it is shared or stored, as a company would before sending customer messages to analytics or an AI model.

**Where and cost:** your own Google Cloud project with the free trial or billing, using Cloud Shell. Inspecting and transforming content is free for the first 1 GB each month; this lab sends a few hundred bytes. About 25 minutes.

**Before you start**

- Use the trial project and `cdl-labs` budget from the lab "Use pre-trained AI APIs for images and text". If you don't have them yet, follow its **Create a project and a budget** steps first.
- Use only made-up data. The text below uses a fictional customer and the standard test card number `4111 1111 1111 1111`, which is not a real card.

## Turn on the API

Open Cloud Shell and run:

```bash
PROJECT_ID=$(gcloud config get-value project)
gcloud services enable dlp.googleapis.com
```

(Sensitive Data Protection's API is still called the DLP API.)

## Find sensitive data

Save a support message as a request file:

```bash
cat > inspect.json <<'JSON'
{
  "item": {"value": "Hi, I'm Asha Rao. Please refund order 5531 to my card 4111 1111 1111 1111. You can reach me at asha.rao@example.com or +91 98765 43210."},
  "inspectConfig": {
    "infoTypes": [{"name": "EMAIL_ADDRESS"}, {"name": "PHONE_NUMBER"}, {"name": "CREDIT_CARD_NUMBER"}, {"name": "PERSON_NAME"}],
    "includeQuote": true
  }
}
JSON
```

Send it to the API:

```bash
curl -s -X POST "https://dlp.googleapis.com/v2/projects/${PROJECT_ID}/locations/global/content:inspect" \
  -H "Authorization: Bearer $(gcloud auth print-access-token)" \
  -H "x-goog-user-project: ${PROJECT_ID}" \
  -H "Content-Type: application/json" \
  -d @inspect.json
```

The reply has a `findings` list. Each finding has an `infoType` (for example `EMAIL_ADDRESS`), a `likelihood` (from `VERY_UNLIKELY` to `VERY_LIKELY`) and the `quote` it matched. Note which items were found and how sure the service was about each one.

## Mask it

Now ask the service to replace every finding with `#` characters:

```bash
cat > deidentify.json <<'JSON'
{
  "item": {"value": "Hi, I'm Asha Rao. Please refund order 5531 to my card 4111 1111 1111 1111. You can reach me at asha.rao@example.com or +91 98765 43210."},
  "inspectConfig": {
    "infoTypes": [{"name": "EMAIL_ADDRESS"}, {"name": "PHONE_NUMBER"}, {"name": "CREDIT_CARD_NUMBER"}, {"name": "PERSON_NAME"}]
  },
  "deidentifyConfig": {
    "infoTypeTransformations": {
      "transformations": [{"primitiveTransformation": {"characterMaskConfig": {"maskingCharacter": "#"}}}]
    }
  }
}
JSON
curl -s -X POST "https://dlp.googleapis.com/v2/projects/${PROJECT_ID}/locations/global/content:deidentify" \
  -H "Authorization: Bearer $(gcloud auth print-access-token)" \
  -H "x-goog-user-project: ${PROJECT_ID}" \
  -H "Content-Type: application/json" \
  -d @deidentify.json
```

In the reply, `item.value` holds the message with the card number, email, phone and name (if it was found) replaced by `#`, while the order number and the request are still readable. `overview` counts how many items were transformed.

## Look at what else it can find

1. Open the **infoType detector reference** in the Sensitive Data Protection documentation (search for "infoTypes reference") and find two infoTypes for your country, for example `INDIA_PAN_INDIVIDUAL` or `INDIA_AADHAAR_INDIVIDUAL`.
2. In the console, search for **Sensitive Data Protection**, open it and look at the **Discovery** page and read what it offers: profiling BigQuery, Cloud SQL and Cloud Storage data to show where sensitive data lives. Don't turn discovery on; scanning stored data is billed.

## Write three lines

1. One place in a business where masking customer text first would reduce risk (for example before sending chats to an AI model or to an outside analytics firm).
2. Why the order number was left alone, and why that matters for the people who still need to use the data.
3. How this differs from encryption: encrypted data is unreadable without the key, while masked data stays useful but the sensitive parts are gone for good.

## Check your work

You enabled the API, found four kinds of personal data with their likelihoods, masked them in a copy of the text, looked at the infoTypes and Discovery pages and wrote the three lines.

## Clean up

Remove the request files:

```bash
rm inspect.json deidentify.json
```

Nothing else was created. Keep the project for the next labs, or shut it down if you made it only for this lab.

## Troubleshooting

- **`403` with "has not been used in project" or "disabled":** wait a minute after enabling the API and try again, and check `echo $PROJECT_ID` isn't empty.
- **`PERSON_NAME` isn't found:** names are hard to detect in short text, so a lower likelihood or no finding is normal. The other three should be found.
- **`curl: (26) Failed to open/read local data`:** run `curl` in the same folder where you created the JSON files.
