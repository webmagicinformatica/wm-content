# Lab: Turn speech into insight with pre-built AI APIs

**Goal:** transcribe a short recording with Speech-to-Text, then find the people, places and feelings in the transcript with Natural Language: two pre-built APIs chained into a small pipeline, with no model to train.

**Where and cost:** your `genai-leader-lab` Google Cloud project (with its budget alert), in Cloud Shell. Speech-to-Text gives the first 60 minutes of audio a month free, and Natural Language gives 5,000 units a month free for sentiment and entities; this lab uses a few seconds of audio and a handful of units. About 20 minutes.

**Before you start:**

- Do the lab "Look around Agent Platform in a Google Cloud trial project" first, or create a project with billing and a budget alert the same way.
- Check the current free tiers on the Speech-to-Text and Natural Language pricing pages.

## Turn on the APIs

Open Cloud Shell (the `>_` icon at the top of the console), make sure the right project is selected, and run:

```bash
gcloud config set project PROJECT_ID
gcloud services enable speech.googleapis.com language.googleapis.com
```

Replace `PROJECT_ID` with your project ID (for example `genai-leader-lab` plus any numbers Google added).

## Transcribe a recording

Google keeps a short sample recording in a public bucket. You can listen to it in your browser at `https://storage.googleapis.com/cloud-samples-data/speech/brooklyn_bridge.flac`.

```bash
gcloud ml speech recognize gs://cloud-samples-data/speech/brooklyn_bridge.flac \
  --language-code=en-US --enable-automatic-punctuation
```

The output is JSON. Under `results`, each `alternatives` entry has a `transcript` (a sentence about the Brooklyn Bridge) and a `confidence` between 0 and 1.

Save just the transcript in a shell variable:

```bash
TEXT=$(gcloud ml speech recognize gs://cloud-samples-data/speech/brooklyn_bridge.flac \
  --language-code=en-US --enable-automatic-punctuation \
  --format="value(results[0].alternatives[0].transcript)")
echo "$TEXT"
```

## Analyse the transcript

1. Find the entities (people, places, things) it mentions:

   ```bash
   gcloud ml language analyze-entities --content="$TEXT"
   ```

   Look for an entity such as `Brooklyn Bridge` with a `type` like `LOCATION`, and its `metadata`, which may include a Wikipedia link.

2. Now try a customer call. Analyse the sentiment of a typical support transcript:

   ```bash
   gcloud ml language analyze-sentiment \
     --content="I've called three times about my broken washing machine. The engineer finally came today and fixed it in ten minutes. Thank you, but this should not have taken two weeks."
   ```

   Read `documentSentiment` (`score` from -1 to 1, and `magnitude`) and each sentence's score. The call ends politely but the customer is unhappy overall.

## Map it to the business

In a contact centre, this chain runs on thousands of calls: speech to text, then entities and sentiment, then dashboards and alerts. Google packages the same ideas (transcription, Agent Assist and conversation insights) as a product: the Customer Engagement Suite, the name the exam guide uses, now sold as Gemini Enterprise for Customer Experience.

## Write three lines

1. One business process that this two-API chain improves, and the measurable result you'd expect (for example hours of call review saved a week).
2. Why a pre-built API fits here better than a custom model or a prompt to a large model (cost per call, speed, no training data).
3. One case where you'd move to Gemini instead (for example summarising the whole call and drafting a reply), and one privacy step you'd add before storing transcripts.

## Check your work

You enabled both APIs, transcribed the sample recording, found its entities, scored the sentiment of a support transcript and wrote the three lines.

## Clean up

Nothing keeps running. If you won't use the APIs again, turn them off:

```bash
gcloud services disable speech.googleapis.com language.googleapis.com
```

Keep the project for the next labs, or shut it down (**IAM & Admin** > **Settings** > **Shut down**) if you are finished with the course labs.

## Troubleshooting

- **`PERMISSION_DENIED` or "API has not been used in project":** the enable step hasn't finished or ran in another project. Check with `gcloud config get-value project`, enable again and wait a minute.
- **`TEXT` is empty:** run the first `recognize` command and check it returns a transcript; copy the command exactly, including `--language-code`.
- **"Billing account is not enabled":** these APIs need billing even inside the free tier. Link your trial billing account to the project.
