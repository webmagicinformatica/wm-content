# Speech translation with Azure Speech and language models

The bike shop runs a monthly online workshop on e-bike maintenance, presented in English. Customers in Spain and France have asked for it in their own languages, and the shop's phone line now gets calls from Spanish speakers. Speech translation covers both: captions in other languages while someone speaks, and spoken answers in the listener's language. You can use **Azure Speech translation**, a dedicated service, or an **LLM flow** that chains transcription, a language model and speech synthesis. It is the same choice as for text: a dedicated service for scale and speed, or a language model when style matters.

## Azure Speech translation

Azure Speech translates speech directly:

- **Speech to translated text** in **several target languages at once**: one English speaker, Spanish and French captions together.
- **Speech-to-speech translation**: the translation is also synthesised with a neural voice, so a listener hears it.
- **Automatic source language detection**: the service works out which language is being spoken from a list of candidates you give it, useful when callers might speak English or Spanish.
- **Live interpreter** and real-time translation for meetings and calls, with low delay. Check the current documentation for the features and languages available.

With the Speech SDK you set the targets on a `SpeechTranslationConfig` and use a `TranslationRecognizer`:

```python
import os
import azure.cognitiveservices.speech as speechsdk

config = speechsdk.translation.SpeechTranslationConfig(
    subscription=os.environ["SPEECH_KEY"], region=os.environ["SPEECH_REGION"])
config.speech_recognition_language = "en-GB"
config.add_target_language("es")
config.add_target_language("fr")

recognizer = speechsdk.translation.TranslationRecognizer(
    translation_config=config, audio_config=speechsdk.audio.AudioConfig(filename="workshop.wav"))
result = recognizer.recognize_once_async().get()
print(result.text)
for lang, text in result.translations.items():
    print(lang, text)
```

`result.text` is the English transcript and `result.translations` holds one translation per target language. For a whole workshop, use continuous recognition and handle each recognised phrase as it arrives. Keep `SPEECH_KEY` in a shell variable or Azure Key Vault, never in code, or use Microsoft Entra ID.

## The LLM flow

When you need more than a faithful translation, chain three stages:

1. **Transcribe** with Azure Speech speech to text.
2. **Translate with a language model**, with a **glossary** and style instructions: "Use *batería*, not *pila*; keep product names; friendly, short sentences." The model can also summarise or reformat while it translates.
3. **Synthesise** the result with Azure Speech text to speech in a neural voice for the target language.

Use this flow for style control, brand terms, or combined tasks such as "translate the caller's question and summarise it for the agent". It adds latency, because each stage waits for the one before.

## Latency versus quality

| Situation | Approach |
|---|---|
| Live conversation or captions | **Streaming** translation with Azure Speech, continuous recognition, low delay |
| A recorded workshop or call | **Batch**: transcribe the recording, then translate the text, with time for an LLM pass and review |
| Live, but style matters | LLM flow with short segments, accepting some delay |

In live use, translations of partial sentences may change as more words arrive; show the final result when the speaker pauses. For recordings, quality wins: you can run the LLM pass, check terms, and have someone review before publishing.

## Custom terminology

Terminology has to survive two steps:

- **Recognition**: if "Trailblazer" is misheard, no translation can fix it. Use **phrase lists** for quick wins, and **custom speech** for many terms or strong accents.
- **Translation**: then make sure the term is translated, or kept, consistently, with a **glossary** in the LLM prompt or custom translation and dictionaries in Azure Translator.

## Testing

- **Native speakers** listen to or read a sample in each target language and mark errors in meaning, terms and tone.
- **Reference translations**: a set of recorded sentences with trusted translations, used to compare options and to re-test after every change.
- Test with real audio: accents, background noise and fast speakers, not only clean studio recordings.

## Worked example

The workshop presenter says: "Charge the E-Ride battery to about eighty percent before winter storage." Azure Speech translation, with a phrase list containing "E-Ride", produces Spanish and French captions within a second, keeping "E-Ride" unchanged. For the published recording, the shop runs the LLM flow: transcript, translation with the glossary (*batería*, *almacenamiento*), and a Spanish neural voice. A native Spanish speaker reviews ten minutes of it and corrects one term, which is added to the glossary.

## Try it

1. In Cloud Shell, with `SPEECH_KEY` and `SPEECH_REGION` set as shell variables, synthesise a short English sentence to a WAV file.
2. Run the `TranslationRecognizer` code above with two target languages and print both translations.
3. Translate the transcript with your chat deployment and a glossary, and compare the results.
4. Nothing new was created in Azure; run `unset SPEECH_KEY` when you finish.

## Exam tips

- "Captions in several languages at once from one speaker" points to **Azure Speech translation** with several target languages.
- "Hear the translation spoken" points to **speech-to-speech translation** with a neural voice.
- "Caller might speak one of several languages" points to **automatic source language detection**.
- "Translate with brand terms and style, then speak it" points to the **LLM flow**: transcribe, translate with a glossary, synthesise.
- Terms misheard in recognition need **phrase lists** or **custom speech** before any glossary can help.

## Key terms

- **Speech translation**: turning speech in one language into text or speech in another.
- **TranslationRecognizer**: the Speech SDK class that recognises and translates speech.
- **Speech-to-speech translation**: translation that is also synthesised as audio.
- **Automatic source language detection**: identifying the spoken language from candidates.
- **Reference translation**: a trusted translation used to measure quality.
