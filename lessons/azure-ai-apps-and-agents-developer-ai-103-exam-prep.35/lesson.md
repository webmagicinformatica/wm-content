# Reasoning over audio with multimodal models

The bike shop records its support calls. A manager wants to know, for each call: what the customer wanted, whether it was resolved, how the customer sounded, and what happens next. A transcript alone answers some of that; "how the customer sounded" is in the voice, not the words. Microsoft Foundry gives you two ways to reason over audio: **audio-capable models** that take sound as input, and **Azure Content Understanding** audio analyzers that turn recordings into structured call records.

## Audio-capable models

Some models accept audio directly and reason over it, without a separate speech-to-text step you manage:

- **gpt-audio**: audio in and audio or text out, for request-and-response tasks over a clip.
- **gpt-realtime**: low-latency, streaming speech conversations, the model behind many live voice experiences.
- **Transcription models** such as **gpt-4o-transcribe**: audio in, accurate text out, for when you need the words.

Check the model catalog for the current audio models and their regions, and the model's documentation for how to send audio and which formats it accepts.

## Transcribe first, or send the audio?

| Transcribe first | Send audio to the model |
|---|---|
| You need **searchable text** for an index or a knowledge base | The **tone of voice** matters: hesitation, anger, relief |
| **Compliance records** must keep a written transcript | **Quick voice questions** answered straight away |
| **Long recordings**, processed in batch | Short clips, where one call is simpler |
| You want to redact PII from the text before anything else sees it | The meaning depends on how something was said |

A common pattern does both: transcribe every call for the record and the search index, and send short clips to an audio model when tone is the question.

## Content Understanding audio analyzers for call analytics

**Azure Content Understanding** analyses audio as well as documents. Its audio analyzers transcribe the recording, with speakers and timestamps, and then fill the **fields** you define using generative models:

- **generate** fields write a value, such as a summary or next steps;
- **classify** fields pick from your categories, such as sentiment or resolution status.

A custom analyzer for support calls, built on `prebuilt-audio`, might define:

```json
{
  "baseAnalyzerId": "prebuilt-audio",
  "fieldSchema": {
    "fields": {
      "summary": {"type": "string", "method": "generate", "description": "Two sentences on the customer's issue and the outcome"},
      "sentiment": {"type": "string", "method": "classify", "enum": ["positive", "neutral", "negative"]},
      "resolution_status": {"type": "string", "method": "classify", "enum": ["resolved", "unresolved", "escalated"]},
      "next_steps": {"type": "string", "method": "generate", "description": "Actions the shop promised"}
    }
  }
}
```

Analysis is asynchronous: you start a job and poll for the result, which holds the transcript and the fields. For search over many recordings there is also a RAG-ready analyzer, `prebuilt-audioSearch`. Check the current documentation for the exact analyzer definition format.

## Diarisation and timestamps

**Diarisation** answers "who spoke when": the transcript is split into turns labelled by speaker, such as Agent and Customer. **Timestamps** mark where each turn starts. Together they let a reviewer jump straight to the moment the customer asked for a refund, and let you check a summary's claim against the exact turn it came from. For stored recordings, Azure Speech batch transcription also offers diarisation.

## Privacy

Call recordings are **personal data**: voices, names, phone numbers, sometimes payment details.

- **Consent**: tell callers they are recorded and why, as your local law requires.
- **Retention**: keep recordings only as long as you need them, then delete them; keep the redacted transcript and fields if they are enough.
- **Redaction**: run PII detection on the transcript before it goes to logs, search indexes or other teams.
- **Access**: limit who can play recordings, with role-based access on the storage.

## Evaluate both stages

- **Transcripts**: measure **word error rate** against human transcripts of a sample of calls. High WER on product names suggests a phrase list or custom speech.
- **Summaries and fields**: check **groundedness**, meaning every statement is supported by the transcript, and compare classify fields with labels a person assigned.

A summary that says "refund issued" when the transcript says "refund requested" is a groundedness failure, and exactly the kind of error that misleads managers.

## Worked example

A four-minute call goes to the support-call analyzer. The result has a diarised transcript (Agent, Customer) with timestamps, the summary "Customer's E-Ride 2 battery stopped charging after two months; agent confirmed warranty cover and booked a replacement", sentiment `negative`, resolution status `resolved`, and next steps "Send replacement battery; email tracking number". The manager questions the sentiment, plays the clip from the customer's first turn, and hears relief by the end of the call. For a question about tone over the whole call, the team sends that clip to gpt-audio and asks how the customer's mood changed.

## Try it

1. Record or synthesise a short two-person conversation as a WAV file with invented details.
2. In the Foundry portal, open Content Understanding and try an audio analyzer on it.
3. Add a generate field for a summary and a classify field for resolution status.
4. Check the summary against the transcript, statement by statement.
5. Delete the recording and any custom analyzer you created.

## Exam tips

- "Tone of voice matters" points to sending **audio to an audio-capable model**; "searchable record of long calls" points to **transcribing first**.
- "Structured call records with summary, sentiment and resolution" points to **Content Understanding audio analyzers** with generate and classify fields.
- "Who said what, and when" points to **diarisation** and **timestamps**.
- Evaluate transcripts with **word error rate** and summaries with **groundedness**.

## Key terms

- **Audio-capable model**: a model that accepts audio as input.
- **Diarisation**: splitting a transcript by speaker.
- **Generate field**: a Content Understanding field whose value a model writes.
- **Classify field**: a field whose value is one of your categories.
- **Groundedness**: whether every statement is supported by the source.
