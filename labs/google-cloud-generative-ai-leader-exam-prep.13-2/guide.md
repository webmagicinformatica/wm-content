# Lab: Anonymise and pseudonymise customer data before it reaches a model

**Goal:** take a customer support log, remove personal data in two ways (anonymising it with labels, and pseudonymising it with consistent tokens) using Sensitive Data Protection, and decide which one fits which business purpose.

**Where and cost:** your `genai-leader-lab` Google Cloud project (with its budget alert), in Cloud Shell. Inspecting and transforming content is free for the first 1 GB each month; each request is billed as at least 1 KB, far inside the free allowance. About 25 minutes.

**Before you start:**

- Do the lab "Look around Agent Platform in a Google Cloud trial project" first, or create a project with billing and a budget alert the same way.
- Use only the made-up data below. The phone number is from a range reserved for fiction.

## Turn on the API

Open Cloud Shell and run, with your project ID:

```bash
gcloud config set project PROJECT_ID
PROJECT_ID=$(gcloud config get-value project)
gcloud services enable dlp.googleapis.com
```

(Sensitive Data Protection's API is still called the DLP API.)

## The data

Imagine your team wants to send support chats to a model to find the top complaints. Two chats come from the same customer:

```text
Chat 1: Customer meera.k@example.com says the app crashes at checkout. Call back on +44 7700 900123.
Chat 2: Customer meera.k@example.com again: checkout still crashes after the update.
Chat 3: Customer john.d@example.com asks how to change his delivery address.
```

## Anonymise: replace personal data with labels

```bash
cat > anonymise.json <<'JSON'
{
  "item": {"value": "Chat 1: Customer meera.k@example.com says the app crashes at checkout. Call back on +44 7700 900123.\nChat 2: Customer meera.k@example.com again: checkout still crashes after the update.\nChat 3: Customer john.d@example.com asks how to change his delivery address."},
  "inspectConfig": {"infoTypes": [{"name": "EMAIL_ADDRESS"}, {"name": "PHONE_NUMBER"}]},
  "deidentifyConfig": {
    "infoTypeTransformations": {
      "transformations": [{"primitiveTransformation": {"replaceWithInfoTypeConfig": {}}}]
    }
  }
}
JSON
curl -s -X POST "https://dlp.googleapis.com/v2/projects/${PROJECT_ID}/locations/global/content:deidentify" \
  -H "Authorization: Bearer $(gcloud auth print-access-token)" \
  -H "x-goog-user-project: ${PROJECT_ID}" \
  -H "Content-Type: application/json" \
  -d @anonymise.json
```

In `item.value`, every email becomes `[EMAIL_ADDRESS]` and the phone number becomes `[PHONE_NUMBER]`. The complaints are still readable, but you can no longer tell that chats 1 and 2 came from the same person.

## Pseudonymise: replace personal data with consistent tokens

Now replace each email with a token made by a cryptographic key, so the same email always gets the same token:

```bash
cat > pseudonymise.json <<'JSON'
{
  "item": {"value": "Chat 1: Customer meera.k@example.com says the app crashes at checkout. Call back on +44 7700 900123.\nChat 2: Customer meera.k@example.com again: checkout still crashes after the update.\nChat 3: Customer john.d@example.com asks how to change his delivery address."},
  "inspectConfig": {"infoTypes": [{"name": "EMAIL_ADDRESS"}, {"name": "PHONE_NUMBER"}]},
  "deidentifyConfig": {
    "infoTypeTransformations": {
      "transformations": [
        {
          "infoTypes": [{"name": "EMAIL_ADDRESS"}],
          "primitiveTransformation": {
            "cryptoDeterministicConfig": {
              "cryptoKey": {"transient": {"name": "genai-lab-key"}},
              "surrogateInfoType": {"name": "CUSTOMER_TOKEN"}
            }
          }
        },
        {
          "infoTypes": [{"name": "PHONE_NUMBER"}],
          "primitiveTransformation": {"replaceWithInfoTypeConfig": {}}
        }
      ]
    }
  }
}
JSON
curl -s -X POST "https://dlp.googleapis.com/v2/projects/${PROJECT_ID}/locations/global/content:deidentify" \
  -H "Authorization: Bearer $(gcloud auth print-access-token)" \
  -H "x-goog-user-project: ${PROJECT_ID}" \
  -H "Content-Type: application/json" \
  -d @pseudonymise.json
```

Now each email becomes something like `CUSTOMER_TOKEN(nn):AWtt…`, where `nn` is the token's length. Chats 1 and 2 share the **same** token, and chat 3 has a different one. A model or an analyst can now count repeat complainers without ever seeing who they are. The phone number is simply labelled.

This lab uses a **transient** key that Sensitive Data Protection makes up for a single request and then throws away, so nobody can turn the tokens back into emails. In production, a company would use a key stored in Cloud KMS: then the tokens stay the same across requests, and authorised staff can reverse them (for example to call a customer back) with the `content:reidentify` method.

## Write four lines

1. The difference between anonymisation and pseudonymisation, using your two outputs.
2. Which one you'd use to find the top complaints with a model, and which to let a support lead follow up with repeat complainers, and why.
3. Why removing personal data before it reaches a model reduces risk, even if the model provider promises not to train on your data.
4. One data governance rule from the lesson that this supports (for example data minimisation, or who may hold the re-identification key).

## Check your work

You enabled the API, anonymised the chats with labels, pseudonymised them with tokens where chats 1 and 2 share a token, and wrote the four lines.

## Clean up

Remove the request files:

```bash
rm anonymise.json pseudonymise.json
```

Nothing else was created. Shut down the project (**IAM & Admin** > **Settings** > **Shut down**) if you are finished with the course labs.

## Troubleshooting

- **`403` with "has not been used in project" or "disabled":** wait a minute after enabling the API, check `echo $PROJECT_ID` isn't empty, and try again.
- **An error about the JSON:** the `cat > … <<'JSON'` block must be pasted whole, from `cat` to the closing `JSON` line.
- **The phone number isn't found:** phone detection depends on format. Try writing it as `+44-7700-900123`, or ignore it: the email tokens are the point of the lab.
