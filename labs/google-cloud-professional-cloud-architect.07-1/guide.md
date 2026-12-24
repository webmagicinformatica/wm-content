# Lab: Call a Gemini model and a pre-built AI API from Cloud Shell

**Goal:** call a Gemini foundation model on Gemini Enterprise Agent Platform and the pre-built Cloud Vision API from Cloud Shell, and see which kind of task fits each.

**Where and cost:** your `pca-lab` project, in Cloud Shell. About 25 minutes. A handful of requests costs a few cents at most; the Vision API includes a free monthly allowance.

**Before you start:** continue in the project from the earlier labs. Set two variables:

```bash
export PROJECT=$(gcloud config get-value project)
export MODEL=gemini-2.5-flash
```

Model IDs change as new Gemini versions ship. Open **Model Garden** in the console, open the current Gemini Flash model card, and if its ID differs, set `MODEL` to that ID.

## Enable the APIs

1. Enable the Agent Platform API and the Cloud Vision API:

   ```bash
   gcloud services enable aiplatform.googleapis.com vision.googleapis.com
   ```

## Send a prompt to Gemini

2. Send a simple prompt to the model's `generateContent` endpoint, using your own access token:

   ```bash
   curl -s -X POST \
     -H "Authorization: Bearer $(gcloud auth print-access-token)" \
     -H "Content-Type: application/json" \
     "https://aiplatform.googleapis.com/v1/projects/$PROJECT/locations/global/publishers/google/models/$MODEL:generateContent" \
     -d '{"contents":[{"role":"user","parts":[{"text":"In two sentences, what does a cloud architect do?"}]}]}' \
     | python3 -c "import sys,json; print(json.load(sys.stdin)['candidates'][0]['content']['parts'][0]['text'])"
   ```

   You'll see a two-sentence answer. If you get a `404` for the model, check the model ID in Model Garden.

## Ask for a summary and tags as JSON

3. Ask the model to summarise a paragraph and return three tags, with a JSON response type:

   ```bash
   cat > prompt.json <<'JSON'
   {
     "contents": [{"role": "user", "parts": [{"text":
       "Summarise this in one sentence and give three topic tags. Reply as JSON with keys summary and tags. Text: A media company stores thousands of hours of interviews in Cloud Storage. It wants short summaries and searchable tags for every file, created automatically when a file is uploaded, with a person reviewing anything flagged as sensitive."}]}],
     "generationConfig": {"responseMimeType": "application/json", "temperature": 0.2}
   }
   JSON
   curl -s -X POST \
     -H "Authorization: Bearer $(gcloud auth print-access-token)" \
     -H "Content-Type: application/json" \
     "https://aiplatform.googleapis.com/v1/projects/$PROJECT/locations/global/publishers/google/models/$MODEL:generateContent" \
     -d @prompt.json \
     | python3 -c "import sys,json; print(json.load(sys.stdin)['candidates'][0]['content']['parts'][0]['text'])"
   ```

   The output is a JSON object with a `summary` string and a `tags` list of three items. Structured output like this is what an app would store in BigQuery.

## Label an image with the Vision API

4. Send a public sample image to the Vision API's `images:annotate` endpoint with label detection:

   ```bash
   curl -s -X POST \
     -H "Authorization: Bearer $(gcloud auth print-access-token)" \
     -H "x-goog-user-project: $PROJECT" \
     -H "Content-Type: application/json" \
     https://vision.googleapis.com/v1/images:annotate \
     -d '{"requests":[{"image":{"source":{"imageUri":"gs://cloud-samples-data/vision/label/wakeupcat.jpg"}},"features":[{"type":"LABEL_DETECTION","maxResults":5}]}]}' \
     | python3 -c "import sys,json; [print(l['description'], round(l['score'],2)) for l in json.load(sys.stdin)['responses'][0]['labelAnnotations']]"
   ```

   You'll see five labels with scores, such as `Cat` with a high score. The image shows a cat waking up, and the labels should match what you would expect.

## Compare the two

5. Write two lines in your notes:
   - **Foundation model (Gemini):** flexible tasks from instructions: summaries, tags in your own format, reasoning. Output can vary, so you add review for anything customers see.
   - **Pre-built API (Vision):** one standard task, no prompt, predictable output with scores. Best for labelling, text detection and safe-search at scale.

## Check your work

- You have a JSON response from Gemini with a `summary` and `tags`.
- You have a Vision API response with labels and scores for the sample image.

## Clean up

Nothing was created that costs money while idle. Delete the prompt file, and disable the two APIs if you won't use them again:

```bash
rm -f prompt.json
gcloud services disable vision.googleapis.com
```

Keep `aiplatform.googleapis.com` enabled if you plan to explore Model Garden further.
