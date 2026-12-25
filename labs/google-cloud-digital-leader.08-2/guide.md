# Lab: Use pre-trained AI APIs for images and text

**Goal:** call Google's pre-trained Cloud Vision and Natural Language APIs from Cloud Shell, read what they return, and judge when a ready-made API is enough instead of building a model.

**Where and cost:** your own Google Cloud project with the free trial or billing, using Cloud Shell in the Google Cloud console. Cloud Vision gives the first 1,000 units of each feature free every month, and Natural Language gives 5,000 units a month free for sentiment and entity analysis and 30,000 for classification. This lab uses about 10 units of each. About 30 minutes.

**Before you start**

- You need a Google Cloud project with billing enabled (the free trial credit for new customers works). Check the current trial offer on the Google Cloud website, and the free tiers on the Cloud Vision and Natural Language pricing pages.
- **Warning:** using a billed project can cost money. Set the budget below first, and follow the clean-up steps when you finish.

## Create a project and a budget

This is the first course lab that uses a billed project; the next labs reuse this project and budget.

1. In the console (**console.cloud.google.com**), open the project picker at the top and select **New project**. Name it `cdl-labs` and select **Create**. Or use your existing trial project.
2. Open the navigation menu and go to **Billing** > **Budgets and alerts**. Select **Create budget**.
3. Name it `cdl-labs`. Under **Scope**, choose your project.
4. Under **Amount**, choose **Specified amount** and enter a small amount in your billing currency.
5. Under **Actions**, keep threshold rules at **50%**, **90%** and **100%** of actual spend, and keep email alerts turned on. Select **Finish**.

A budget sends alerts; it doesn't stop spending on its own. That is why the clean-up steps matter.

## Open Cloud Shell and turn on the APIs

1. In the console, select your project, then select **Activate Cloud Shell** (the `>_` icon at the top right). A terminal opens at the bottom of the page.
2. Turn on the two APIs:

   ```bash
   gcloud services enable vision.googleapis.com language.googleapis.com
   ```

   It finishes with `Operation ... finished successfully.` If Cloud Shell asks you to **Authorize**, select **Authorize**.

## Ask Cloud Vision what is in a picture

Google keeps sample images in a public bucket, `cloud-samples-data`. You can open each one in your browser at `https://storage.googleapis.com/cloud-samples-data/` followed by the path, to see what the API is looking at.

1. Detect labels (objects and concepts) in a photo of a cat:

   ```bash
   gcloud ml vision detect-labels gs://cloud-samples-data/vision/label/wakeupcat.jpg
   ```

   The output is JSON with `labelAnnotations`: each label has a `description` (for example `Cat`) and a `score` between 0 and 1, which is how confident the model is.

2. Read the text in a photo of a sign:

   ```bash
   gcloud ml vision detect-text gs://cloud-samples-data/vision/ocr/sign.jpg
   ```

   The first `textAnnotations` entry holds all the text found in the image.

3. Recognise a famous place:

   ```bash
   gcloud ml vision detect-landmarks gs://cloud-samples-data/vision/landmark/eiffel_tower.jpg
   ```

   Look for `landmarkAnnotations` with a `description` such as `Eiffel Tower` and its `latLng` location.

## Ask Natural Language about customer reviews

1. Score the sentiment of a review:

   ```bash
   gcloud ml language analyze-sentiment \
     --content="The delivery was two days late and the box was damaged, but the support team refunded me within an hour."
   ```

   Look at `documentSentiment` and at each sentence's `sentiment`. The `score` runs from -1 (negative) to 1 (positive); the `magnitude` shows how strong the feeling is. Notice that the two sentences of mixed feeling can score differently.

2. Find the people, places and products mentioned:

   ```bash
   gcloud ml language analyze-entities \
     --content="Priya ordered a Pixel phone from the Mumbai store and returned it to the Bengaluru branch."
   ```

   Each entry in `entities` has a `name` and a `type` such as `PERSON`, `LOCATION` or `CONSUMER_GOOD`.

3. Classify a longer piece of text into topics (it needs at least 20 words):

   ```bash
   gcloud ml language classify-text \
     --content="Our startup moved its customer database and web servers to the cloud last year. We now pay only for what we use, our team ships new features every week, and we use managed machine learning services to recommend products to shoppers."
   ```

   Look at `categories`: each has a `name` such as `/Computers & Electronics/...` and a `confidence`.

## Write three lines

1. One business task each API solves out of the box (for example sorting support tickets by sentiment, or reading text from scanned forms).
2. One case where a pre-trained API would **not** be enough, and the next step up the lesson describes (for example AutoML or a custom model on Agent Platform).
3. Why a company with no machine learning team might still use these APIs: no training data, no model to manage, and pay per use.

## Check your work

You enabled both APIs, ran three Vision calls and three Natural Language calls, read the scores and labels, and wrote the three lines.

## Clean up

Nothing keeps running, so nothing keeps costing money. If you won't use the APIs again, turn them off:

```bash
gcloud services disable vision.googleapis.com language.googleapis.com
```

Keep the project and its budget for the next labs, or shut it down (**IAM and Admin** > **Settings** > **Shut down**) if you made it only for this lab.

## Troubleshooting

- **`PERMISSION_DENIED` or "API has not been used in project":** the enable step hasn't finished or ran in another project. Run `gcloud config get-value project` and enable the APIs again; wait a minute.
- **"Billing account is not enabled":** these APIs need billing even inside the free tier. Link your trial billing account to the project (**Billing** > **Link a billing account**).
- **`classify-text` returns an error about too few tokens:** the text must be at least 20 words. Use the paragraph above exactly.
