# Speech AI: transcription in, voice out (calls, meetings, voice bots)

TrailMart's support line records two hundred calls a day. Nobody has time to listen to them, so problems that customers mention on the phone never reach the product team. Meanwhile, some customers would rather speak than type, in Hindi, Tamil or English. Speech AI covers both directions: **speech-to-text** turns audio into text you can search, summarise and analyse, and **text-to-speech** turns answers into natural audio. Put them together with a language model and you have a voice bot.

## Speech-to-text

**Speech-to-text** (also called transcription or automatic speech recognition) turns audio into text. Useful outputs beyond the words themselves:

- **timestamps** for each word or segment, so you can jump to the moment something was said;
- **speaker labels** (diarisation): which parts were the customer and which the agent;
- **language detection**, for callers who switch languages.

Options include **hosted APIs** from the large cloud and AI providers, and **open models** such as the Whisper family and its variants, which you can run on your own hardware. Quality depends on audio quality, accents, background noise and domain words (product names, order ids), so test on your own recordings. Many services let you supply a list of domain words to improve recognition.

## Text-to-speech

**Text-to-speech** turns text into audio. Modern voices sound natural, with many voices and languages available, including **Indian languages**, from several providers and open models. Things to check: the languages and voices you need, how numbers, dates and order ids are read aloud, whether you can control pronunciation, and the licence terms for the voices.

## Two designs for voice bots

**1. The pipeline**: speech-to-text → language model → text-to-speech.

- Each stage is separate, so you can **log and check the text** in the middle, apply your guardrails, call tools and reuse your existing text assistant.
- You can choose the best model for each stage, including Indian-language speech models.
- It is easier to control and to debug.

**2. A speech-to-speech real-time model**: one model takes audio in and produces audio out, often over a streaming connection.

- It can feel **more natural**: faster turn-taking, tone of voice preserved, easier interruptions.
- It is harder to inspect and control, and fewer models and languages are available.

Start with the pipeline when you need control, tools and auditing; consider a real-time model when natural conversation matters most and you can still meet your checks.

## Latency is the whole experience

In a text chat, a two-second wait is fine. In a voice call, silence feels broken. Every stage adds delay: hearing that the caller has stopped speaking, transcribing, thinking, and speaking the reply. To keep it short:

- **stream every stage**: send audio to transcription as it arrives, stream the model's tokens, and send text to speech synthesis sentence by sentence;
- **start speaking early**: play the first sentence while the rest is still being generated;
- **handle interruptions** (sometimes called barge-in): when the caller starts talking, stop playback and listen;
- **measure each stage** separately so you know where the time goes.

## Uses

- **Call summaries**: transcribe, then summarise into reason for call, outcome and follow-up.
- **Meeting notes**: action items with owners.
- **Voice ordering** and order status by phone.
- **Accessibility**: spoken answers for people who can't easily read a screen, and transcripts for people who can't hear audio.

## Consent and privacy

Voice is personal data, and recordings often contain more: names, addresses, card numbers read aloud.

- **Tell people they are being recorded** and why, at the start of the call.
- **Redact** personal data in transcripts before storing or sending them to other services.
- **Set retention**: how long audio and transcripts are kept, and delete them after.
- Check what your local data protection law requires, such as India's DPDP rules, with your legal team.

## A worked example

A recorded call is transcribed with speaker labels: "Agent: TrailMart support... Customer: my tent pole snapped on the first trip." A language model turns the transcript into a summary: reason (damaged tent pole), order id (TM-48213), outcome (replacement pole sent), follow-up (none). The card number the customer read out is redacted before the transcript is stored.

## Try it

1. Record yourself reading a short support question, including an order id.
2. Transcribe it with an open speech-to-text model or a hosted API.
3. Check how the order id and product names came out, and add them as domain words if the tool allows.
4. Send the transcript to a language model for a three-line summary.
5. Delete the recording and transcript when you're done.

## Common mistakes

- Choosing a speech model from a demo instead of testing on your own recordings and accents.
- Building a voice bot without streaming, so every turn has a long silence.
- Ignoring interruptions.
- Storing raw recordings forever, with personal data in them.
- Recording without telling the caller.

## Key terms

- **Speech-to-text**: turning audio into text, with timestamps and speakers.
- **Text-to-speech**: turning text into natural audio.
- **Diarisation**: labelling which speaker said what.
- **Speech-to-speech model**: one model that takes audio in and produces audio out in real time.
- **Barge-in**: the caller interrupting the bot while it speaks.
