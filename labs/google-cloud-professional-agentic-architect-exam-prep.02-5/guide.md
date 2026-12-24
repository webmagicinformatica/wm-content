# Lab: Bring images, audio and video into an agent's data

**Goal:** Make media searchable for an agent. You will put an image, a short audio clip and a short video in your own bucket, ask Gemini to turn each one into text (a description or a transcript), save that text as documents, and index them in Agent Search. Then you will check that an answer about the video and the audio is grounded in those documents, with citations.

**Where and cost:** Your lab project, in Cloud Shell and the console. Allow about 30 minutes, plus indexing time.

- **Gemini calls:** three calls, one per file. Media is billed as input tokens, and a one-minute video is the largest of the three. Together they cost a few cents at most. Check the current Gemini pricing page on Agent Platform (Vertex AI).
- **Cloud Storage:** about 7 MB of files costs almost nothing.
- **Agent Search:** it charges for indexed data and queries, and generative answers can add cost. Three short text files and a few queries cost very little, and a free trial may cover them. Check the current Agent Search pricing page. The clean-up step deletes everything this lab creates.

**Before you start**

- You have your `agent-lab-<your initials>` project with its budget alert, and the Vertex AI API (`aiplatform.googleapis.com`) enabled, from the first lab.
- You have read the lesson "Multimodal data in agent workflows: video, audio and images".
- You have done the Agent Search lab, so the app and data store steps will look familiar.
- You know a current Gemini Flash model ID from Model Garden, for example `gemini-3.8-flash`. Model names change, so look it up.

## Step 1: Put three media files in your bucket

1. Open Cloud Shell and check the project:

   ```bash
   gcloud config get-value project
   ```

   The output is your lab project ID.

2. Create a bucket in `us-central1`, in the same project as your Gemini calls:

   ```bash
   PROJECT_ID=$(gcloud config get-value project)
   BUCKET="${PROJECT_ID}-media"
   gcloud storage buckets create "gs://${BUCKET}" --location=us-central1 --uniform-bucket-level-access
   ```

   You should see a "Creating" line.

3. Copy three small files from Google's public sample bucket, `cloud-samples-data`, into a `media/` folder:

   ```bash
   SAMPLES="gs://cloud-samples-data/generative-ai"
   gcloud storage cp "${SAMPLES}/image/scones.jpg" "gs://${BUCKET}/media/scones.jpg"
   gcloud storage cp "${SAMPLES}/audio/audio_summary_clean_energy.mp3" "gs://${BUCKET}/media/clean-energy.mp3"
   gcloud storage cp "${SAMPLES}/video/pixel8.mp4" "gs://${BUCKET}/media/night-shoot.mp4"
   gcloud storage ls -l "gs://${BUCKET}/media/"
   ```

   The list shows three objects: an image of about 0.4 MB, an audio clip of about 1.6 MB (just under two minutes), and a video of about 5 MB (just under one minute).

   **Using your own files instead?** Upload a photo, a short voice memo and a short phone clip with **More (⋮) > Upload** in the Cloud Shell toolbar, then copy them to `gs://${BUCKET}/media/`. Keep them short, and don't use anything with personal data. Change the file names and MIME types in Step 2 to match.

## Step 2: Turn each file into text with Gemini

You send each file by its Cloud Storage URI, not as inline bytes. The file stays in your bucket and the request stays tiny. That is the right choice for audio and video.

1. Set the model ID you copied from Model Garden, then paste the helper function. It builds the request with `jq`, calls Gemini at the `global` location, and saves the answer as a text document with a short header.

   ```bash
   MODEL_ID="REPLACE_WITH_MODEL_ID"
   mkdir -p ~/media-notes && cd ~/media-notes

   describe_media() {
     local uri="$1" mime="$2" prompt="$3" out="$4"
     local body text
     body=$(jq -n --arg uri "$uri" --arg mime "$mime" --arg prompt "$prompt" \
       '{contents:[{role:"user",parts:[{fileData:{fileUri:$uri,mimeType:$mime}},{text:$prompt}]}],
         generationConfig:{temperature:0.2}}')
     text=$(curl -s -X POST \
       -H "Authorization: Bearer $(gcloud auth print-access-token)" \
       -H "Content-Type: application/json" \
       "https://aiplatform.googleapis.com/v1/projects/${PROJECT_ID}/locations/global/publishers/google/models/${MODEL_ID}:generateContent" \
       -d "$body" \
       | jq -r '.candidates[0].content.parts[0].text // ("ERROR: " + (.error.message // "no text returned"))')
     { echo "Source file: ${uri}"; echo "Media type: ${mime}"; echo; echo "${text}"; } > "${out}"
     echo "Wrote ${out}: $(wc -w < "${out}") words"
   }
   ```

   Nothing is printed yet. The function is now defined in this Cloud Shell session.

2. Describe the image:

   ```bash
   describe_media "gs://${BUCKET}/media/scones.jpg" "image/jpeg" \
     "Describe this photo for a searchable knowledge base. Start with a one-line title. Then list the main objects, colours and setting in short bullet points. Do not guess anything you cannot see." \
     image-scones.txt
   ```

   Expected: `Wrote image-scones.txt: ... words`. Run `cat image-scones.txt`. You should see a title and bullet points about scones, fruit and a drink on a table.

3. Transcribe and summarise the audio clip:

   ```bash
   describe_media "gs://${BUCKET}/media/clean-energy.mp3" "audio/mpeg" \
     "This is an audio recording. Give a one-line title, a three-sentence summary, five keywords, and then a full transcript with a timestamp in [mm:ss] form at the start of each paragraph." \
     audio-clean-energy.txt
   cat audio-clean-energy.txt
   ```

   Expected: a title, a summary about clean energy, keywords, and a transcript with `[00:00]`-style timestamps.

4. Describe the video, including what is said and the on-screen text:

   ```bash
   describe_media "gs://${BUCKET}/media/night-shoot.mp4" "video/mp4" \
     "This is a short video. Give a one-line title and a two-sentence summary. Then list the scenes with a [mm:ss] timestamp each, describing the place and what happens. Then give a transcript of any speech or on-screen subtitles. Name any product or feature that is mentioned." \
     video-night-shoot.txt
   cat video-night-shoot.txt
   ```

   Expected: scenes of a city at night, a transcript of the subtitles, and a mention of a phone feature called Video Boost. The video call takes the longest, often 10 to 30 seconds.

   If any file starts its answer with `ERROR:`, read the message and see Troubleshooting.

5. Read one transcript line against the source if you want to check accuracy. The model can mishear words, which is why a person spot-checks a sample before you index a large batch.

## Step 3: Save the notes and index them in Agent Search

1. Upload the three notes to a separate `notes/` folder. Agent Search will index only this folder, so it reads text, not the raw media.

   ```bash
   gcloud storage cp ~/media-notes/*.txt "gs://${BUCKET}/notes/"
   gcloud storage ls "gs://${BUCKET}/notes/"
   ```

   The list shows `audio-clean-energy.txt`, `image-scones.txt` and `video-night-shoot.txt`. Each note starts with `Source file:`, so an answer can lead a person back to the original media.

**Cost warning:** the next steps create Agent Search resources that bill while they exist. Complete the clean-up when you finish.

2. In the console search bar, type **Agent Search** and open it. If it asks you to enable an API, click **Enable**.

   *CLI alternative:* `gcloud services enable discoveryengine.googleapis.com`

3. Go to **Apps > Create app**. Choose the **Custom search** (or **Search**) app type and click **Create**.
   - **App name:** `media-search`
   - **Company or organisation name:** `Example Ltd`
   - **Location:** `global`
   - Turn on the options for generative answers with citations, such as **Enterprise edition features** and **Advanced LLM features**. These can add cost.

   Click **Continue**.

4. On the data store step, click **Create data store**:
   - **Source:** **Cloud Storage**
   - **Data kind:** **Unstructured documents**
   - **Sync frequency:** one-time import
   - **Folder:** browse to your bucket and select `notes`

   Click **Continue**, set **Data store name** to `media-notes`, and click **Create**. Back on the app page, select `media-notes` and click **Create**.

5. Open **Data stores > media-notes** and wait until the **Activity** tab shows the import as complete and the **Documents** tab lists three documents. This usually takes a few minutes.

## Step 4: Ask questions grounded in the audio and video

1. Open **Apps > media-search > Preview**. Ask these one at a time:

   | Question | Expected answer | Expected citation |
   |---|---|---|
   | `Which phone feature is shown in the night-time city video, and where was it filmed?` | Video Boost, filmed at night in Tokyo (for example Shibuya) | `video-night-shoot.txt` |
   | `What is the audio recording about?` | A short summary about clean energy | `audio-clean-energy.txt` |
   | `What food is in the photo?` | Scones with fruit | `image-scones.txt` |

   Click each citation to check that it opens the right note. The answers come from text that Gemini extracted, not from the media at question time. You processed each file once.

2. Pick one specific fact from your audio transcript (a number, a name or a phrase), and ask about it in your own words. The answer should match the transcript and cite `audio-clean-energy.txt`.
3. Ask something none of the files cover: `What is the price of the phone in the video?` The app should say it can't find an answer, or show no summary. It should not invent a price.

## Check your work

- `gcloud storage ls "gs://${BUCKET}/notes/"` lists three `.txt` notes, and none of them starts with `ERROR:`.
- The video question gets an answer about Video Boost that cites `video-night-shoot.txt`.
- The audio questions get answers that cite `audio-clean-energy.txt` and match your transcript.
- The price question gets no invented answer.

## Clean up

Delete the resources in this order. You must delete the app before the data store it uses.

1. **Agent Search > Apps:** open the menu for `media-search`, choose **Delete** and confirm.
2. **Agent Search > Data stores:** open the menu for `media-notes`, choose **Delete** and confirm.
3. Delete the bucket, which holds both the media and the notes, and the local folder:

   ```bash
   gcloud storage rm --recursive "gs://$(gcloud config get-value project)-media"
   rm -r ~/media-notes
   ```

Keep the lab project and its budget alert for the next labs.

## Troubleshooting

- **A note starts with `ERROR: ... not found`.** The model ID is wrong, or the model is not offered at `global`. Check the ID in Model Garden and the locations on the model's page, set `MODEL_ID` again, and re-run that one `describe_media` command.
- **`ERROR: ... permission` or "cannot access" the `gs://` file.** Check that the bucket is in your lab project and the object path is right with `gcloud storage ls "gs://${BUCKET}/media/"`. Also check that the MIME type matches the file (`image/jpeg`, `audio/mpeg`, `video/mp4`).
- **`describe_media: command not found` or `PROJECT_ID` is empty.** Cloud Shell forgets functions and variables when it reconnects. Run the `PROJECT_ID=`, `BUCKET=` and `MODEL_ID=` lines and the function block again.
- **The preview answers without citations, or from the wrong note.** Check that the data store points at the `notes` folder (not `media`), that the import finished with three documents, and that the generative answer options were turned on for the app.
- **The video answer misses Video Boost.** Open `video-night-shoot.txt`. If the feature name isn't there, Gemini missed it. Re-run the video command with a prompt that asks for "a transcript of all on-screen subtitles", upload the new note, and import again from the data store's **Documents** page.
