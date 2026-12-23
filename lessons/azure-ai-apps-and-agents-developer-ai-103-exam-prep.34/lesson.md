# Speech as an agent modality: speech workflows, voice agents and custom speech

The bike shop's `bike-support` agent answers typed questions well. Now customers want to ring the shop and ask out loud: "Can I still return the Trailblazer helmet I bought three weeks ago?" The agent's knowledge and tools stay the same; what changes is the way in and out. You can add speech in two ways: a **cascade** you assemble from Azure Speech and the agent, or a **voice-based prompt agent** that uses Voice Live. Then you make recognition reliable for your own product names with phrase lists and custom speech.

## Option 1: the cascade workflow

A cascade chains three stages:

1. **Speech to text** with Azure Speech: the caller's audio becomes text.
2. **The agent's text turn**: the same Responses call you already use.
3. **Text to speech** with Azure Speech: the answer becomes audio, in a neural voice, shaped with SSML.

```python
question = transcribe("question.wav", phrases=["Trailblazer", "City Glide", "E-Ride"])
answer = ask_agent(question)      # responses.create through the agent client
speak(answer)                     # SSML with a neural voice and prosody
```

**Strengths:** full control over each stage. You choose the recognition language, add phrase lists, log the transcript, filter or rewrite the answer before it is spoken, and swap any stage. **Cost:** more latency, because each stage waits for the one before it, and you build turn taking yourself. A cascade suits stored audio, call-centre back ends, and apps where you must inspect every transcript. For recognition, `recognize_once_async` stops at the first pause, which suits one question; a long call needs continuous recognition.

## Option 2: a voice-based prompt agent with Voice Live

In Foundry Agent Service, a **voice-based prompt agent** uses **Voice Live**, a managed speech-to-speech service. Voice Live runs recognition, turn taking, the model and synthesis together over a **real-time WebSocket** connection, so the conversation feels natural and responses start quickly. It can use a **native speech-to-speech model**, which listens and speaks directly, or a **cascaded text model** behind its own recognition and synthesis. Your agent's instructions and tools, including function calling, still apply.

### Voice settings

| Setting | What it controls |
|---|---|
| Voice | the synthesised voice the caller hears |
| Language | the recognition and response language |
| Greeting | what the agent says first |
| Turn detection | how the service decides the caller has finished speaking |
| Noise suppression and echo cancellation | cleaner input in cars, shops and streets |
| Interruption | whether the caller can cut in and stop the agent mid-answer |

For phone calls, voice agents can connect to telephony channels such as Teams Phone or Twilio; check the current documentation for the supported channels and setup.

## Cascade or voice agent?

| Cascade | Voice-based prompt agent |
|---|---|
| You control every stage | Managed by Voice Live |
| More latency | Low latency, natural turn taking |
| You build turn taking | Turn detection and interruption built in |
| Good for files and inspection | Good for live conversations |

## Better recognition for your domain

Generic recognition struggles with product names, accents and noisy rooms. The measure is **word error rate (WER)**: the substitutions, deletions and insertions in a transcript, divided by the number of words in a correct reference transcript. Lower is better.

- **Phrase lists**: add words such as "Trailblazer" and "E-Ride" at run time. No training, applied immediately, a quick win for names and jargon.
- **Custom speech**: train a model on your own audio with matching human transcripts, and related text, to lower WER for domain vocabulary, accents and noisy environments. Test it against the base model on held-out recordings, then deploy it to a custom endpoint and point your recognizer at it.

```python
phrase_list = speechsdk.PhraseListGrammar.from_recognizer(recognizer)
for p in ["Trailblazer", "City Glide", "E-Ride"]:
    phrase_list.addPhrase(p)
```

Start with a phrase list. Move to custom speech when WER stays too high across many terms or strong accents.

## A brand voice: custom neural voice

**Custom neural voice** creates a synthetic voice from recordings of a real voice talent. It is a **limited access** feature: you apply to Microsoft, and you need the voice talent's recorded consent and must follow the responsible use rules. Most apps use a prebuilt neural voice instead.

## Design for speech

Listening is harder than reading, so design answers for the ear:

- **Short answers**: one or two sentences, then offer more.
- **Confirm before acting**: "You want to cancel order A1003. Shall I go ahead?"
- **Hand off to a person** when the caller asks, when recognition keeps failing, or when the topic is sensitive.
- Avoid reading out long lists, URLs or tables; send them by message instead.

## Worked example

The returns question arrives as audio. In the cascade, Azure Speech transcribes it with a phrase list, so "Trailblazer" is spelled correctly; the agent answers from the returns policy ("30 days with a receipt"); Azure Speech reads the answer in a neural voice at a slightly slower rate. As a voice agent, the same agent is configured with a greeting, turn detection and interruption, and the caller can cut in with "Sorry, it was the City Glide helmet" without waiting for the answer to finish.

## Try it

1. In Cloud Shell, set `SPEECH_KEY` and `SPEECH_REGION` as shell variables only, from your Foundry resource.
2. Synthesise a short question to a WAV file, transcribe it with `recognize_once_async`, and print the text.
3. Send the text to your agent and synthesise the answer with SSML.
4. Add a phrase list and compare the transcripts.
5. Nothing new was created in Azure; run `unset SPEECH_KEY` when you finish.

## Exam tips

- "Full control and inspection of each stage" points to the **cascade**: speech to text, the agent, text to speech.
- "Natural, low-latency conversation with interruption" points to a **voice-based prompt agent** with **Voice Live**.
- "Product names misrecognised, quick fix" points to a **phrase list**; "many terms, accents or noise" points to **custom speech**.
- **Word error rate** measures recognition quality; lower is better.
- **Custom neural voice** is limited access and needs the voice talent's consent.

## Key terms

- **Cascade**: speech to text, then a text model, then text to speech.
- **Voice Live**: a managed real-time speech-to-speech service for voice agents.
- **Turn detection**: deciding when the speaker has finished.
- **Word error rate (WER)**: the share of words a transcript gets wrong against a reference.
- **Custom speech**: a recognition model trained on your own audio and transcripts.
