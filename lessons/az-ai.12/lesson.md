# Azure Speech in Foundry Tools: speech to text, text to speech and SSML

A support team wants searchable transcripts of its recorded calls. A training team wants its course scripts read aloud in three languages. A language school wants to score how well students pronounce English words. All three can use the same service: **Azure Speech in Foundry Tools**.

## What Azure Speech is

**Azure Speech** is one of the **Foundry Tools** (the services formerly called Azure AI services, and before that Cognitive Services). It runs on your **Microsoft Foundry** resource, so you don't need a separate Speech resource: the Foundry resource's endpoint and credentials give you access. It covers four groups of capability.

## Speech to text

| Option | How it works | Good for |
|---|---|---|
| **Real-time transcription** | You stream audio and get text back as the person speaks | live captions, voice commands, voice assistants |
| **Fast transcription** | You send a recorded file and get the transcript back quickly, faster than the audio's own length; it includes newer LLM-powered speech models | one recording you need now, such as a voicemail or a short meeting |
| **Batch transcription** | You submit many recordings as an asynchronous job and collect results later | large archives of calls, overnight processing |

When a general model keeps getting your words wrong (product names, medical terms, local place names), **custom speech** lets you improve recognition with your own example data.

## Text to speech

- **Neural voices**: hundreds of natural-sounding voices across many languages and locales. Some are **multilingual** voices that can speak several languages.
- **HD voices**: higher-quality neural voices that adapt their tone to the content.
- **SSML** (Speech Synthesis Markup Language): an XML format that controls pronunciation, pauses, speaking rate, pitch and volume.
- **Custom voice**: a voice trained on recordings of a specific person, for example a brand voice. It is **limited access**.
- **Text to speech avatars**: a photorealistic digital person that speaks your text on video. Custom avatars, built from a real person, are also **limited access**.

A short SSML example that slows down one phrase and adds a pause:

```xml
<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="en-US">
  <voice name="en-US-AvaMultilingualNeural">
    Your verification code is
    <break time="400ms"/>
    <prosody rate="-30%">four, seven, two, nine</prosody>.
  </voice>
</speak>
```

## Translation, identification and assessment

- **Speech translation**: recognise speech in one language and return text, or synthesised speech, in another.
- **Language identification**: detect which language is being spoken, so the right recognition model is used.
- **Pronunciation assessment**: score how accurately and fluently someone speaks, word by word. Useful for language learning and reading practice.

## Where you use it

| Tool | What you do with it |
|---|---|
| **Microsoft Foundry portal** | Open **Build** > **Services** > **Speech** to reach the Speech playground: record or upload audio to transcribe, or type text, pick a voice and listen |
| **Speech SDK** | Call Azure Speech from code, for example in **Python** with the `azure-cognitiveservices-speech` package |
| **Speech CLI** | Try recognition and synthesis from a terminal without writing code |
| **REST APIs** | Call it from any language over HTTPS, for example to submit batch transcription jobs |

Portal labels change from time to time. If the menu has moved, look for **Speech** among the Foundry Tools services.

## Authentication

Your app authenticates against the **Foundry resource's endpoint** in one of two ways:

- an **API key** from the resource, kept out of code (in an environment variable or **Azure Key Vault**) and rotated when needed;
- **Microsoft Entra ID**, where the app signs in as a user or a managed identity and receives a token. No key is stored at all.

## Responsible use

A synthetic voice that sounds exactly like a real person could be used to impersonate them. That's why **custom voice** and **custom avatars** are **limited access**: you apply, describe your use case, and must have the voice talent's consent. Microsoft also expects you to tell listeners when a voice is synthetic.

## A worked example

A travel company records customer calls and wants three things:

1. **Transcripts of every call, ready next morning**: batch transcription, because nobody waits for the text.
2. **Spoken booking confirmations in English and French**: text to speech with a multilingual neural voice, with SSML slowing down the booking reference.
3. **A brand voice that sounds like their well-known presenter**: custom voice. They must apply for limited access and get the presenter's written consent.

They try each step in the Speech playground first, then move to the Speech SDK with Microsoft Entra ID authentication.

## Try it

1. Sign in to the Microsoft Foundry portal (ai.azure.com) and open a project.
2. Go to **Build** > **Services** > **Speech** and open the speech to text playground. Upload or record a short clip and read the transcript.
3. Open the text to speech playground, type a sentence, and listen to it in two different voices.
4. Nothing is created by the playground, so there is nothing to clean up. You pay only for the audio you process.

## Exam tips

- Azure Speech is a **Foundry Tool**; it uses the **Foundry resource's** endpoint with a **key or Microsoft Entra ID**.
- Live captions: **real-time**. One recording, quickly: **fast transcription**. Many recordings, no rush: **batch**.
- **SSML** controls pronunciation, pauses, rate, pitch and volume.
- **Custom voice** and custom avatars are **limited access** to prevent impersonation.
- Scoring a learner's spoken words is **pronunciation assessment**.

## Key terms

- **Azure Speech**: the Foundry Tool for speech to text, text to speech, translation and related speech tasks.
- **Fast transcription**: a quick, synchronous transcription of a recorded file.
- **Custom speech**: a recognition model improved with your own data.
- **HD voice**: a higher-quality neural voice.
- **Custom voice**: a synthetic voice based on a specific speaker; limited access.
- **Pronunciation assessment**: scoring the accuracy and fluency of spoken words.
