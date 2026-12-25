# Lab: Translate a spoken question into other languages and answer in the customer's voice language

**Goal:** make your voice loop multilingual: translate a spoken English question into Spanish and German in one pass with Azure Speech translation, recognise a Spanish question with automatic language detection, compare the Speech translation with a language-model translation that follows a product glossary, and speak the answer in Spanish.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell. About 30 minutes. Azure Speech runs on your Foundry resource and a few short clips cost a fraction of a cent; two model calls cost less than a cent. Cloud Shell has no microphone or speaker, so the lab uses audio files that you download and play on your computer.

**Before you start:** finish the speech lab of this section: you need its `question.wav` (in `~/speech`) and the same Speech access. Have the `~/ai103` virtual environment with `PROJECT_ENDPOINT` and `MODEL_DEPLOYMENT` exported. Run `source ~/ai103/bin/activate && cd ~/speech`.

## 1. Set up Speech access again

```bash
export SPEECH_REGION=$(az cognitiveservices account show -g rg-ai103-labs -n ai103-xx-foundry --query location -o tsv)
export SPEECH_KEY=$(az cognitiveservices account keys list -g rg-ai103-labs -n ai103-xx-foundry --query key1 -o tsv)
ls -l question.wav
```

Replace `ai103-xx-foundry` with your resource name. As in the speech lab, the key lives only in a shell variable for this session. If `question.wav` is missing, run `python make_question.py` from that lab again.

## 2. Translate speech into two languages at once

```bash
cat > translate_speech.py <<'PY'
import os
import azure.cognitiveservices.speech as speechsdk

config = speechsdk.translation.SpeechTranslationConfig(
    subscription=os.environ["SPEECH_KEY"], region=os.environ["SPEECH_REGION"])
config.speech_recognition_language = "en-GB"
config.add_target_language("es")
config.add_target_language("de")
audio = speechsdk.audio.AudioConfig(filename="question.wav")
recognizer = speechsdk.translation.TranslationRecognizer(translation_config=config, audio_config=audio)
result = recognizer.recognize_once()
if result.reason == speechsdk.ResultReason.TranslatedSpeech:
    print("en:", result.text)
    for lang, text in result.translations.items():
        print(f"{lang}:", text)
else:
    print("Not translated:", result.reason)
PY
python translate_speech.py
```

Expected: the English transcript, then a Spanish and a German translation of the same question. Speech translation recognises and translates in one call, so you get every target language without a second service.

## 3. Recognise a question in an unknown language

Make a Spanish question, then let Speech detect the language from a list of candidates:

```bash
cat > make_spanish.py <<'PY'
import os
import azure.cognitiveservices.speech as speechsdk

config = speechsdk.SpeechConfig(subscription=os.environ["SPEECH_KEY"], region=os.environ["SPEECH_REGION"])
config.speech_synthesis_voice_name = "es-ES-ElviraNeural"
audio = speechsdk.audio.AudioOutputConfig(filename="pregunta.wav")
text = "Hola. La batería de mi bicicleta eléctrica E-Ride 2 ya no carga. ¿Está en garantía?"
print(speechsdk.SpeechSynthesizer(speech_config=config, audio_config=audio).speak_text_async(text).get().reason)
PY
python make_spanish.py

cat > detect.py <<'PY'
import os, sys
import azure.cognitiveservices.speech as speechsdk

# Translation with language identification needs the v2 endpoint
config = speechsdk.translation.SpeechTranslationConfig(
    subscription=os.environ["SPEECH_KEY"],
    endpoint=f"wss://{os.environ['SPEECH_REGION']}.stt.speech.microsoft.com/speech/universal/v2")
config.speech_recognition_language = "en-GB"  # required by the SDK, ignored when auto-detecting
config.add_target_language("en")
auto = speechsdk.languageconfig.AutoDetectSourceLanguageConfig(languages=["en-GB", "es-ES", "de-DE", "fr-FR"])
audio = speechsdk.audio.AudioConfig(filename=sys.argv[1])
recognizer = speechsdk.translation.TranslationRecognizer(
    translation_config=config, audio_config=audio, auto_detect_source_language_config=auto)
result = recognizer.recognize_once()
lang = result.properties.get(speechsdk.PropertyId.SpeechServiceConnection_AutoDetectSourceLanguageResult)
print("detected:", lang)
print("heard:", result.text)
print("en:", result.translations.get("en"))
PY
python detect.py pregunta.wav
```

Expected: `ResultReason.SynthesizingAudioCompleted`, then `detected: es-ES`, the Spanish text and its English translation. Your agent can now work in English and answer in the customer's language.

## 4. Compare with a language-model translation that follows a glossary

Speech translation is fast and cheap but can't follow your terminology. A language model can:

```bash
cat > llm_translate.py <<'PY'
import os
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

openai = AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"], credential=DefaultAzureCredential()).get_openai_client()
answer = ("Your E-Ride 2 battery has a 2-year warranty. Bring the bike to any store for a free battery check, "
          "and we'll replace the battery if it's faulty.")
r = openai.responses.create(model=os.environ["MODEL_DEPLOYMENT"],
    instructions=("Translate the text into Spanish (Spain) for a customer. Glossary: keep product names such as "
                  "'E-Ride 2' unchanged; 'battery check' = 'revisión de batería'; use 'usted'. Output only the translation."),
    input=answer)
print(r.output_text)
open("respuesta.txt", "w").write(r.output_text)
PY
python llm_translate.py
```

Expected: a formal Spanish translation that keeps `E-Ride 2` and uses `revisión de batería`. Use Speech translation (or Azure Translator) for volume and speed; use a model when tone and terminology matter, and check its output with the evaluation tools from earlier labs.

## 5. Speak the answer in Spanish

```bash
cat > speak_es.py <<'PY'
import os
import azure.cognitiveservices.speech as speechsdk

config = speechsdk.SpeechConfig(subscription=os.environ["SPEECH_KEY"], region=os.environ["SPEECH_REGION"])
config.speech_synthesis_voice_name = "es-ES-ElviraNeural"
audio = speechsdk.audio.AudioOutputConfig(filename="respuesta.wav")
text = open("respuesta.txt").read()
print(speechsdk.SpeechSynthesizer(speech_config=config, audio_config=audio).speak_text_async(text).get().reason)
PY
python speak_es.py
```

Expected: `ResultReason.SynthesizingAudioCompleted`. Download `respuesta.wav` (**Manage files > Download**, enter `speech/respuesta.wav`) and play it.

## Check your work

- `translate_speech.py` printed English, Spanish and German text for `question.wav`.
- `detect.py` detected `es-ES` for `pregunta.wav` and printed an English translation.
- `respuesta.wav` plays the glossary-following Spanish answer.

## Clean up

Nothing new to delete: Azure Speech is part of your Foundry resource. Run `unset SPEECH_KEY` (or close Cloud Shell) so the key doesn't stay in your session.

## Troubleshooting

- **`Not translated: ResultReason.NoMatch`:** the audio wasn't recognised. Check `question.wav` plays on your computer and that the recognition language matches it.
- **`detected:` is empty:** the spoken language isn't in the candidate list. Add it to `languages` (up to four candidates for at-start detection).
- **`401` or `AuthenticationFailure`:** `SPEECH_KEY` or `SPEECH_REGION` is empty in this session; run step 1 again.
