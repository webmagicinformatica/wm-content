# Lab: Transcribe, answer and speak: a speech loop around your agent

**Goal:** build a voice loop from files: turn a spoken question into text with speech to text, send it to your `bike-support` agent, and turn the answer back into speech with a neural voice and SSML. Then improve recognition of product names with a phrase list.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell. About 30 minutes. Azure Speech runs on your Foundry resource and costs fractions of a cent for a few short clips (the monthly free allowance may cover them). Cloud Shell has no microphone or speaker, so the lab uses audio files that you download and play on your computer.

**Before you start:** finish the agent lab, so the `bike-support` agent exists. Have the `~/ai103` virtual environment with `PROJECT_ENDPOINT` exported. Run `source ~/ai103/bin/activate && mkdir -p ~/speech && cd ~/speech`.

## 1. Install the Speech SDK and set up access

```bash
pip install --quiet azure-cognitiveservices-speech
export SPEECH_REGION=$(az cognitiveservices account show -g rg-ai103-labs -n ai103-xx-foundry --query location -o tsv)
export SPEECH_KEY=$(az cognitiveservices account keys list -g rg-ai103-labs -n ai103-xx-foundry --query key1 -o tsv)
echo $SPEECH_REGION
```

Replace `ai103-xx-foundry` with your resource name. The key goes into a shell variable only: never paste it into a file or code, and it's gone when Cloud Shell closes.

Why a key here, when the other labs are keyless? The Python Speech SDK accepts a Microsoft Entra credential (`SpeechConfig(token_credential=..., endpoint="https://<resource>.cognitiveservices.azure.com")` with the **Cognitive Services Speech User** role) for recognition, but synthesis needs a different token flow. To keep the lab short, one key covers both. In production you'd use Entra ID and keep any key in Key Vault, and you could turn off key access on the resource entirely.

## 2. Make a spoken question

You need a WAV file with a question. Synthesise one, so the lab works without a microphone:

```bash
cat > make_question.py <<'PY'
import os
import azure.cognitiveservices.speech as speechsdk

config = speechsdk.SpeechConfig(subscription=os.environ["SPEECH_KEY"], region=os.environ["SPEECH_REGION"])
config.speech_synthesis_voice_name = "en-GB-RyanNeural"
audio = speechsdk.audio.AudioOutputConfig(filename="question.wav")
text = "Hi. I bought a Trailblazer helmet three weeks ago and it doesn't fit. Can I still return it?"
result = speechsdk.SpeechSynthesizer(speech_config=config, audio_config=audio).speak_text_async(text).get()
print(result.reason)
PY
python make_question.py
```

Expect `ResultReason.SynthesizingAudioCompleted` and a `question.wav` file. If you'd rather use your own voice, record a short WAV (16 kHz mono) on your computer, upload it to Cloud Shell and name it `question.wav`.

## 3. Transcribe it

```bash
cat > loop.py <<'PY'
import os, sys
import azure.cognitiveservices.speech as speechsdk
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

def speech_config():
    return speechsdk.SpeechConfig(subscription=os.environ["SPEECH_KEY"], region=os.environ["SPEECH_REGION"])

def transcribe(path, phrases=()):
    config = speech_config()
    config.speech_recognition_language = "en-GB"
    recognizer = speechsdk.SpeechRecognizer(speech_config=config,
                                            audio_config=speechsdk.audio.AudioConfig(filename=path))
    if phrases:
        phrase_list = speechsdk.PhraseListGrammar.from_recognizer(recognizer)
        for p in phrases:
            phrase_list.addPhrase(p)
    result = recognizer.recognize_once_async().get()
    if result.reason != speechsdk.ResultReason.RecognizedSpeech:
        sys.exit(f"Not recognised: {result.reason}")
    return result.text

def ask_agent(text):
    with AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"], credential=DefaultAzureCredential()) as project:
        with project.get_openai_client(agent_name="bike-support") as openai:
            return openai.responses.create(input=text).output_text

def speak(text, path="answer.wav"):
    config = speech_config()
    ssml = ("<speak version='1.0' xmlns='http://www.w3.org/2001/10/synthesis' xml:lang='en-GB'>"
            "<voice name='en-GB-SoniaNeural'><prosody rate='-10%'>"
            f"{text.replace('&', 'and').replace('<', '').replace('>', '')}"
            "</prosody></voice></speak>")
    synthesizer = speechsdk.SpeechSynthesizer(speech_config=config,
                                              audio_config=speechsdk.audio.AudioOutputConfig(filename=path))
    result = synthesizer.speak_ssml_async(ssml).get()
    print("speech:", result.reason)

if __name__ == "__main__":
    phrases = ["Trailblazer", "City Glide", "E-Ride"] if "--phrases" in sys.argv else ()
    question = transcribe("question.wav", phrases)
    print("You said:", question)
    answer = ask_agent(question)
    print("Agent:", answer)
    speak(answer)
PY
python loop.py
```

Expect the transcribed question, close to the original sentence, then the agent's answer (30 days with a receipt, from the returns policy), then `speech: ResultReason.SynthesizingAudioCompleted`.

The SSML wraps the answer in a `voice` element that picks the neural voice and a `prosody` element that slows it by 10%. The script strips `<`, `>` and `&` from the answer because they would break the SSML.

`recognize_once_async` stops at the first pause, which suits a single question. For longer audio you'd use continuous recognition, or batch transcription for stored recordings.

## 4. Listen to the answer

In Cloud Shell select **Manage files** > **Download**, enter `speech/answer.wav`, and play the file on your computer. Try another voice by changing `en-GB-SoniaNeural` (for example `en-US-AvaNeural`, or a multilingual voice from the voice gallery) and run `python loop.py` again.

## 5. Add a phrase list

Product names are often misheard. Run with a phrase list of the shop's product names:

```bash
python loop.py --phrases
```

Compare the two transcriptions of "Trailblazer". With a clean synthetic voice both may already be right; phrase lists matter most with real voices, accents and noise. A phrase list is a quick, free fix at run time. For many domain terms or heavy accents you'd train a custom speech model with your own audio and transcripts.

## Check your work

You're done when `loop.py` prints the transcribed question and the agent's answer, and `answer.wav` plays the answer in the voice you chose at the slower rate.

## Clean up

Nothing new to delete: Azure Speech is part of your Foundry resource. Close Cloud Shell or run `unset SPEECH_KEY` so the key doesn't stay in your session. Keep `bike-support` and its vector store until the final lab.
