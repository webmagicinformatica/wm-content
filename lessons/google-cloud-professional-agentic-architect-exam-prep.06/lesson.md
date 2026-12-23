# Multimodal data in agent workflows: video, audio and images

A customer spends twelve minutes on a support call describing a fault. The recording sits in a Cloud Storage bucket. A week later another customer reports the same fault, and your support agent finds nothing, because it can only search text. The knowledge exists, but it is locked inside audio.

The rest of this page shows how to bring video, audio and images into an agent workflow. It also shows how to choose a way to process them.

## What multimodal input means

Gemini models are **multimodal**. One model can take text, images, audio and video as input and reason over them together. On a support desk, useful inputs include:

- a photo of a damaged product
- a screenshot of an error message
- a recorded support call
- a short screen recording of a bug

A request to Gemini is made of **parts**. You can send a recording and a written instruction in the same request, and the model reads both. Each file part carries a **MIME type**. This is a short label such as `audio/mpeg`, `image/png` or `video/mp4` that tells the model what kind of file it is reading.

What comes back is text. You can also ask for that text to be JSON with fields you define.

## Two ways to pass a file

| | Cloud Storage URI | Inline data |
|---|---|---|
| What you send | A path such as `gs://bucket/file` | The file's bytes, encoded as base64 text |
| Best for | Large files and video | Small images |
| Where the file lives | Stays in your bucket | Inside the request itself |
| Request size | The path is tiny | Counts against the request size limit |

A **Cloud Storage URI** points to an object in your bucket. It is the better choice for large files and video, and the file stays where it is. Keep the bucket in the same project as your Agent Platform calls. If it is in another project, check the documentation for the access the service needs.

**Inline data** works well for a small image, such as a screenshot a user pastes into a chat.

Size and duration limits differ by model and change over time. Don't memorise numbers. Check the current Agent Platform (Vertex AI) documentation for the model you use.

## Extracting structure

Raw media is hard for the next step in a workflow to use. So ask the model to extract structure:

- **transcripts** of calls and meetings
- **captions** or scene descriptions for video
- **tables** read from images of forms or receipts
- **fields** such as product, error code or sentiment, as JSON

To get reliable JSON, set `responseMimeType` to `application/json` and give a `responseSchema` in the generation config. Because the shape is fixed, the next step can read the fields directly. It does not need to parse free text.

## Making the results searchable

An agent can't search inside audio. It can search text. A typical pipeline looks like this:

1. The call recording lands in a Cloud Storage bucket.
2. You send its Cloud Storage URI to Gemini with an instruction and a schema.
3. Gemini returns a transcript, a short summary and fields such as product and sentiment, as JSON.
4. You write that result back to Cloud Storage as a small text document. Keep the call id, the date and a link to the original recording.
5. Agent Search imports the document into a **data store** and indexes it, like any other document.
6. When a support agent searches for the fault, it finds the earlier call and can cite it.

You process each recording **once** and store the result. You don't send media with every user question.

## Cost and latency of long media

Media is converted into **tokens**, the units a model reads and bills by. A longer recording or video means more input tokens. More tokens mean a higher cost and a slower response. Check the current pricing page for the rates.

When processing video, Gemini looks at frames sampled from it, along with its audio, rather than every frame. Ways to process less:

- **Clip first.** If only the first five minutes of a call matter, cut the file before you send it. With ffmpeg installed: `ffmpeg -i call-0142.mp3 -t 300 -c copy call-0142-first5.mp3`
- **Sample less or downscale.** If you don't need fine detail, sample frames less often or use smaller images. Then check that the result is still good enough.
- **Store results.** Reuse the stored transcript instead of reprocessing the media.

## Worked example

This request body asks Gemini to transcribe and summarise a recorded call and return fixed fields:

```json
{
  "contents": [{ "role": "user", "parts": [
    { "fileData": { "fileUri": "gs://my-org-support-calls/call-0142.mp3", "mimeType": "audio/mpeg" } },
    { "text": "Transcribe and summarise this support call." }
  ]}],
  "generationConfig": {
    "responseMimeType": "application/json",
    "responseSchema": {
      "type": "OBJECT",
      "properties": {
        "summary": { "type": "STRING" },
        "product": { "type": "STRING" },
        "sentiment": { "type": "STRING", "enum": ["positive", "neutral", "negative"] },
        "transcript": { "type": "STRING" }
      },
      "required": ["summary", "product", "sentiment", "transcript"]
    }
  }
}
```

The first part points to the recording by URI and MIME type. The second part is the instruction. The generation config forces a JSON answer with four fields. That answer becomes the document you index in Agent Search.

## Try it

This uses your lab project with the Agent Platform (Vertex AI) API enabled. One small model call costs very little; check the current pricing page.

1. Take a screenshot of any error message on your own computer and save it as `error.png`. In Cloud Shell, use **More > Upload** to upload it.
2. Create a bucket and copy the file:

```bash
export PROJECT_ID=$(gcloud config get-value project)
export BUCKET="agent-lab-media-$(date +%s)"
gcloud storage buckets create gs://$BUCKET --location=us-central1
gcloud storage cp error.png gs://$BUCKET/
```

3. Set `MODEL` to a current Gemini model ID from Model Garden, for example `gemini-3.8-flash` (model names change, so check the list), then write the request:

```bash
export MODEL="gemini-model-id-from-model-garden"
cat > request.json <<EOF
{
  "contents": [{ "role": "user", "parts": [
    { "fileData": { "fileUri": "gs://$BUCKET/error.png", "mimeType": "image/png" } },
    { "text": "Read this screenshot and describe the error." }
  ]}],
  "generationConfig": {
    "responseMimeType": "application/json",
    "responseSchema": { "type": "OBJECT", "properties": {
      "error_message": { "type": "STRING" },
      "application": { "type": "STRING" },
      "suggested_next_step": { "type": "STRING" } } }
  }
}
EOF
```

4. Send it:

```bash
curl -s -X POST \
  -H "Authorization: Bearer $(gcloud auth print-access-token)" \
  -H "Content-Type: application/json" \
  "https://aiplatform.googleapis.com/v1/projects/${PROJECT_ID}/locations/global/publishers/google/models/${MODEL}:generateContent" \
  -d @request.json
```

5. In the response, find `candidates[0].content.parts[0].text`. It should hold a JSON string with your three fields. If you see `NOT_FOUND`, check the model ID and that the model is offered at the `global` location.
6. Clean up: `gcloud storage rm --recursive gs://$BUCKET`, then `rm request.json error.png`.

## Exam tips

- Large files or video in a scenario point to a Cloud Storage URI, not inline data.
- To make media searchable by agents, extract text and fields first, then index them in an Agent Search data store.
- When a downstream step needs fields, the answer is structured output with a response schema, not parsing free text.
- Long recordings raise cost and latency. Clip or sample to the part that matters, and process once.
- Limits change. Know the trade-offs, not the numbers.

## Key terms

- **Multimodal**: a model that takes more than one kind of input, such as text, images, audio and video.
- **Part**: one piece of a request, such as a file or an instruction.
- **MIME type**: a label for a file's format, such as `audio/mpeg`.
- **Cloud Storage URI**: a `gs://` path to an object in a bucket.
- **Inline data**: file bytes sent base64-encoded inside the request.
- **Response schema**: the JSON shape you require the model to return.
- **Data store**: the Agent Search index that agents query.
