# A lightweight speech app with the Speech SDK

You have a recording of a customer's question, and you want an app that writes down what they said and answers out loud. In the Speech playground you can do each step by hand. In a real app you need code. With the **Speech SDK** for **Python**, a working speech-to-text and text-to-speech app is about thirty lines.

## What you need

- A **Microsoft Foundry** resource. **Azure Speech** runs on it, so you don't need a separate Speech resource.
- The resource's **key** and its **region** (for example `eastus2`), or its **endpoint**. In the Azure portal, open the Foundry resource and look under **Resource Management** > **Keys and Endpoint**. Keep the key in an environment variable, never in code.
- Python 3.10 or later and the SDK package:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install azure-cognitiveservices-speech
export SPEECH_KEY="<your-key>"
export SPEECH_REGION="eastus2"
```

## Connect: SpeechConfig

Every call starts with a `SpeechConfig`, which holds where to connect and how to authenticate:

```python
import os
import azure.cognitiveservices.speech as speechsdk

speech_config = speechsdk.SpeechConfig(subscription=os.environ["SPEECH_KEY"],
                                       region=os.environ["SPEECH_REGION"])
```

If you prefer the endpoint, pass `endpoint=` instead of `region=`. Azure Speech also accepts Microsoft Entra ID tokens; check the current documentation for the token setup.

## Speech to text from a file

An `AudioConfig` says where the audio comes from. In a desktop app that can be the default microphone (`use_default_microphone=True`). **Azure Cloud Shell has no microphone or speaker**, so in Cloud Shell you read a WAV file:

```python
speech_config.speech_recognition_language = "en-US"
audio_in = speechsdk.audio.AudioConfig(filename="question.wav")
recognizer = speechsdk.SpeechRecognizer(speech_config=speech_config, audio_config=audio_in)
result = recognizer.recognize_once_async().get()

if result.reason == speechsdk.ResultReason.RecognizedSpeech:
    print("Heard:", result.text)
elif result.reason == speechsdk.ResultReason.NoMatch:
    print("No speech could be recognised.")
elif result.reason == speechsdk.ResultReason.Canceled:
    print("Canceled:", result.cancellation_details.error_details)
```

- `recognize_once_async()` listens for a single utterance (up to the first pause) and `.get()` waits for the result.
- Always check `result.reason`. `RecognizedSpeech` means success; `NoMatch` means the audio had no recognisable speech; `Canceled` usually means a wrong key, region or file.

## Text to speech into a file

To speak, you choose a voice and create a `SpeechSynthesizer`. Without a speaker, you save the audio to a WAV file:

```python
speech_config.speech_synthesis_voice_name = "en-US-AvaMultilingualNeural"
audio_out = speechsdk.audio.AudioOutputConfig(filename="reply.wav")
synthesizer = speechsdk.SpeechSynthesizer(speech_config=speech_config, audio_config=audio_out)
result = synthesizer.speak_text_async("Your order ships tomorrow.").get()

if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
    print("Saved reply.wav")
```

`speak_text_async()` speaks plain text. For more control, `speak_ssml_async()` takes SSML, so you can slow down a phrase or add a pause:

```python
ssml = '''<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="en-US">
  <voice name="en-US-AvaMultilingualNeural">
    Your order ships <break time="300ms"/> <prosody rate="-20%">tomorrow</prosody>.
  </voice>
</speak>'''
synthesizer.speak_ssml_async(ssml).get()
```

## A worked example: a sample file first

In Cloud Shell you have no recording to start with, so the app makes one. `speech_app.py` does three things:

1. **Synthesises** the question "What time does the store open on Saturday?" into `question.wav`, using a 16 kHz mono format that recognition reads well: `speech_config.set_speech_synthesis_output_format(speechsdk.SpeechSynthesisOutputFormat.Riff16Khz16BitMonoPcm)`.
2. **Transcribes** `question.wav` with `recognize_once_async()` and prints "Heard: What time does the store open on Saturday?"
3. **Speaks a reply** into `reply.wav` with `speak_text_async()`. In a real app, the reply could come from a model deployment through the Responses API.

You download `reply.wav` from Cloud Shell (**Manage files** > **Download**) and play it on your own computer.

## Longer audio and many files

- `recognize_once_async()` stops at the first pause. For a long recording, use **continuous recognition**: connect a handler to the `recognized` event and call `start_continuous_recognition()`, then `stop_continuous_recognition()` when the file ends.
- For hundreds of recorded files, use **batch transcription** through the REST API instead of looping in the SDK.

## Common problems

| What you see | Likely cause | What to do |
|---|---|---|
| `Canceled` with an authentication error | wrong key, or a key from a different resource | copy the key again from **Keys and Endpoint** of the same Foundry resource |
| `Canceled` with a connection error | wrong region name | use the region the resource is in, written like `eastus2` or `swedencentral` |
| `NoMatch` | silence, the wrong language, or an unusual audio format | set `speech_recognition_language`, and use 16 kHz mono WAV |
| a file not found error | the WAV file isn't in the current folder | run `ls` and check the file name |

Reading `result.cancellation_details.error_details` tells you which of these happened.

## Try it

1. In Azure Cloud Shell (Bash), create a virtual environment, install `azure-cognitiveservices-speech` and export `SPEECH_KEY` and `SPEECH_REGION` for your Foundry resource.
2. Write the three steps above into `speech_app.py` and run `python3 speech_app.py`.
3. Check that the printed text matches the question, then download and play `reply.wav`.
4. Clean up: nothing is created in Azure. Run `unset SPEECH_KEY` and delete the folder if you like.

## Exam tips

- `SpeechConfig` needs a **key** and a **region** (or endpoint) from the Foundry resource.
- **Speech to text**: `SpeechRecognizer` with `recognize_once_async()`, then read `result.text` and check `result.reason`.
- **Text to speech**: `SpeechSynthesizer` with `speak_text_async()`; use `speak_ssml_async()` for SSML.
- `AudioConfig` picks the input (microphone or file); `AudioOutputConfig` picks the output (speaker or file).
- Long audio: **continuous recognition**. Many files: **batch transcription**.

## Key terms

- **Speech SDK**: the client library for Azure Speech (`azure-cognitiveservices-speech` in Python).
- **SpeechConfig**: the connection and authentication settings, plus voice and language.
- **AudioConfig**: where input audio comes from.
- **SpeechRecognizer**: the object that turns audio into text.
- **SpeechSynthesizer**: the object that turns text or SSML into audio.
- **ResultReason**: the outcome of a call, such as `RecognizedSpeech` or `SynthesizingAudioCompleted`.
