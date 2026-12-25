# Lab: Use a Google API like a customer: keys, restrictions and metrics

**Goal:** call a Google Cloud API over the internet with an API key, restrict the key to one API, see a blocked call, and read the API's traffic and quota pages: the same building blocks a company uses when it offers its own APIs to customers.

**Where and cost:** your own Google Cloud project with the free trial or billing, using Cloud Shell and the Google Cloud console. API keys are free, and the few Natural Language calls here stay inside its free tier of 5,000 units a month. About 25 minutes.

**Before you start**

- Use the trial project and `cdl-labs` budget from the lab "Use pre-trained AI APIs for images and text". If you don't have them yet, follow its **Create a project and a budget** steps first.
- Treat an API key like a password. Don't paste it into chats, documents or code you share, and delete it at the end of the lab.

## Turn on the APIs

You turn on the Vision API too, so that the refused call later in the lab is refused by your key's restriction, not because the API is off. Open Cloud Shell (the `>_` icon at the top of the console) and run:

```bash
gcloud services enable language.googleapis.com apikeys.googleapis.com vision.googleapis.com
```

## Create a key that only works for one API

1. Create the key, restricted to the Natural Language API:

   ```bash
   gcloud services api-keys create --display-name=cdl-language-key \
     --api-target=service=language.googleapis.com
   ```

   The command waits for the operation to finish and prints the new key's details. The output may include the key itself; don't share or screenshot it.

2. Save the key's name and its value in shell variables (they are not printed):

   ```bash
   KEY_NAME=$(gcloud services api-keys list --filter="displayName=cdl-language-key" --format="value(name)")
   API_KEY=$(gcloud services api-keys get-key-string "$KEY_NAME" --format="value(keyString)")
   echo "${#API_KEY} characters"
   ```

   You should see `39 characters`, the usual length of a Google API key.

3. In the console, open **APIs and Services** > **Credentials**. Your key `cdl-language-key` is listed. Open it and note **API restrictions: Restrict key** with only the Cloud Natural Language API selected.

## Call the API the way a customer's app would

A customer's app sends an HTTPS request with the key. Do the same with `curl`:

```bash
curl -s -X POST "https://language.googleapis.com/v2/documents:analyzeSentiment?key=${API_KEY}" \
  -H "Content-Type: application/json" \
  -d '{"document": {"type": "PLAIN_TEXT", "content": "The new app is fast and the checkout is much easier."}}'
```

You get JSON with `documentSentiment` and a positive `score`. No Google sign-in was needed: the key identified your project, so the call is counted and billed there.

## See the restriction block another API

Try the same key on the Cloud Vision API:

```bash
curl -s -X POST "https://vision.googleapis.com/v1/images:annotate?key=${API_KEY}" \
  -H "Content-Type: application/json" \
  -d '{"requests": [{"image": {"source": {"imageUri": "gs://cloud-samples-data/vision/label/wakeupcat.jpg"}}, "features": [{"type": "LABEL_DETECTION"}]}]}'
```

You get an `error` with code `403` and `PERMISSION_DENIED`, with a message saying requests to this API are blocked for this key. The Vision API is on in your project, but this key can't be used for anything except Natural Language. That limits the damage if a key leaks.

## Read the traffic and quotas

1. In the console, open **APIs and Services** > **Enabled APIs and services** and select **Cloud Natural Language API**.
2. On the **Metrics** tab, look at **Traffic** and **Errors** (allow a few minutes for your calls to appear). Filter by **Credentials** to see the calls made with your key.
3. On the **Quotas and system limits** tab (or **Quotas**), note the request limits per minute. Quotas protect both the provider and the customer from runaway use.

## Write four lines

1. What an API key does (identifies the calling project for metering and billing) and what it does not do (it is not a user sign-in).
2. Why the restriction matters if the key is leaked.
3. Which of these a company would need to sell its own API to partners, and which product the lesson names for it: keys, quotas, usage analytics, a developer portal and billing (Apigee).
4. One business in your country that could earn money from an API (for example a logistics company offering shipment tracking).

## Check your work

You created a restricted key, called Natural Language with it, saw the Vision call refused, read the metrics and quotas pages and wrote the four lines.

## Clean up

Delete the key and clear the variables. A deleted key stops working at once and is removed for good after 30 days (until then it could be restored). Turn off the Vision API again if you don't need it:

```bash
gcloud services api-keys delete "$KEY_NAME"
unset API_KEY KEY_NAME
gcloud services disable vision.googleapis.com
```

Check on **APIs and Services** > **Credentials** that the key is gone. Keep the project for the next labs, or shut it down if you made it only for this lab.

## Troubleshooting

- **`KEY_NAME` is empty:** the key wasn't created, or has another display name. Run `gcloud services api-keys list` and copy the `name` value.
- **The Natural Language call also returns 403:** the API may still be turning on, or the key restriction may take a minute to apply. Wait a minute and try again.
- **"Billing account is not enabled":** link your trial billing account to the project.
