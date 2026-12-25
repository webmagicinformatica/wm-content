# Lab: Build a speech app with the Speech SDK: text to speech, SSML and speech to text

**Goal:** write a small Python app that turns text into an audio file with a neural voice, changes the voice and speed with SSML, then transcribes a recorded conversation back into text, using Azure Speech on your Foundry resource.

**Where and cost:** your own Azure subscription: the Azure portal and Python in Azure Cloud Shell (Bash) in your browser. About 25 minutes. Azure Speech bills per character synthesised and per hour of audio transcribed: a few hundred characters and about half a minute of audio cost about one US cent (a little more if you rerun).

**Before you start:**

- You need the Foundry resource in `rg-ai901-labs` from the lab on creating a Microsoft Foundry project.
- Cloud Shell has no microphone or speaker, so this app reads and writes audio files instead; you can download the files to listen to them.

## 1. Get the key and region

1. In https://portal.azure.com, open the Foundry resource in `rg-ai901-labs` > **Resource Management** > **Keys and Endpoint**.
2. Note the **Location/Region** (for example `eastus2`). Keep the page open to copy **KEY 1**.

## 2. Set up Cloud Shell

```bash
mkdir -p ~/speech-app && cd ~/speech-app
python3 -m venv .venv && source .venv/bin/activate
pip install azure-cognitiveservices-speech
export SPEECH_REGION="eastus2"
read -s -p "Speech key: " SPEECH_KEY && export SPEECH_KEY && echo
```

Use your own region. Paste the key at the prompt; it doesn't show on screen or in your history. Never put the key in a file you share.

## 3. Text to speech

```bash
cat > speak.py <<'PY'
import os, sys
import azure.cognitiveservices.speech as speechsdk

config = speechsdk.SpeechConfig(subscription=os.environ["SPEECH_KEY"], region=os.environ["SPEECH_REGION"])
config.speech_synthesis_voice_name = "en-US-AvaMultilingualNeural"
config.set_speech_synthesis_output_format(speechsdk.SpeechSynthesisOutputFormat.Riff16Khz16BitMonoPcm)
out = speechsdk.audio.AudioOutputConfig(filename="hello.wav")
synth = speechsdk.SpeechSynthesizer(speech_config=config, audio_config=out)

text = sys.argv[1] if len(sys.argv) > 1 else "Hello! Your bike is ready to collect from the shop."
result = synth.speak_text_async(text).get()
if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
    print(f"saved hello.wav ({len(result.audio_data)} bytes)")
else:
    print("failed:", result.reason, result.cancellation_details.error_details)
PY
python3 speak.py
```

Expected: `saved hello.wav (... bytes)`. To listen, run `realpath hello.wav`, then select **Manage files** > **Download** in the Cloud Shell toolbar and paste the full path it printed (for example `/home/<you>/speech-app/hello.wav`).

## 4. Control the voice with SSML

```bash
cat > ssml.py <<'PY'
import os
import azure.cognitiveservices.speech as speechsdk

config = speechsdk.SpeechConfig(subscription=os.environ["SPEECH_KEY"], region=os.environ["SPEECH_REGION"])
out = speechsdk.audio.AudioOutputConfig(filename="ssml.wav")
synth = speechsdk.SpeechSynthesizer(speech_config=config, audio_config=out)
ssml = """<speak version='1.0' xml:lang='en-US' xmlns='http://www.w3.org/2001/10/synthesis'>
  <voice name='en-US-AndrewMultilingualNeural'>
    Your order number is <say-as interpret-as='characters'>B42</say-as>.
    <break time='600ms'/>
    <prosody rate='-20%'>Please bring your receipt when you collect it.</prosody>
  </voice>
</speak>"""
result = synth.speak_ssml_async(ssml).get()
print(result.reason)
PY
python3 ssml.py
```

Expected: `ResultReason.SynthesizingAudioCompleted`. Download `ssml.wav` the same way (its full path from `realpath ssml.wav`): a different voice spells out "B 4 2", pauses, then speaks the last sentence more slowly. SSML (Speech Synthesis Markup Language) controls voice, pauses, speed, pitch and pronunciation.

## 5. Speech to text from a recording

```bash
curl -sL -o conversation.wav https://raw.githubusercontent.com/Azure-Samples/cognitive-services-speech-sdk/master/sampledata/audiofiles/katiesteve.wav
cat > listen.py <<'PY'
import os, sys, time
import azure.cognitiveservices.speech as speechsdk

config = speechsdk.SpeechConfig(subscription=os.environ["SPEECH_KEY"], region=os.environ["SPEECH_REGION"])
config.speech_recognition_language = "en-US"
audio = speechsdk.audio.AudioConfig(filename=sys.argv[1])
recognizer = speechsdk.SpeechRecognizer(speech_config=config, audio_config=audio)

done = False
def stop(evt):
    global done
    done = True
recognizer.recognized.connect(lambda evt: print("RECOGNIZED:", evt.result.text) if evt.result.text else None)
recognizer.canceled.connect(lambda evt: print("CANCELED:", evt.cancellation_details.reason, evt.cancellation_details.error_details or ""))
recognizer.session_stopped.connect(stop)
recognizer.canceled.connect(stop)
recognizer.start_continuous_recognition()
while not done:
    time.sleep(0.5)
recognizer.stop_continuous_recognition()
PY
python3 listen.py conversation.wav
python3 listen.py hello.wav
```

Expected: several `RECOGNIZED:` lines with the sample conversation (two people talking), punctuated and capitalised, then `CANCELED: CancellationReason.EndOfStream` when the file ends. The second command turns your own synthesised file back into its text. `recognize_once` would stop after the first phrase; continuous recognition keeps going for long audio.

## Check your work

- `hello.wav` and `ssml.wav` play the sentences, the second with another voice, a pause and a slower ending.
- `listen.py` prints the sample conversation and your own sentence as text.

## Clean up

```bash
deactivate
unset SPEECH_KEY
rm -rf ~/speech-app
```

Nothing new was created in Azure: Speech runs on your Foundry resource. If you've finished the course labs, delete `rg-ai901-labs` as the last lab describes.

## Troubleshooting

- **`CANCELED` with `AuthenticationFailure` or `401`:** the key or region is wrong. Check `echo $SPEECH_REGION` against the **Keys and Endpoint** page and paste the key again.
- **The voice isn't found:** voice names change; pick one from the Speech **Voice gallery** in the Foundry portal and set `speech_synthesis_voice_name`.
- **`curl` saves a tiny file:** the sample address moved; use any short WAV file (16 kHz mono works best) and pass its name to `listen.py`.
- **Import error mentioning `libssl` or `libasound`:** file input and output don't need audio libraries, and Cloud Shell has OpenSSL; on your own computer, follow the Speech SDK install page.
