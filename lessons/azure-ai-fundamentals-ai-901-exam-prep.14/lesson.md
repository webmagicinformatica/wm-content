# Speech recognition and speech synthesis: how they work

You leave a voice message for a support line, and a few minutes later an agent reads it as text. You ask a car's assistant for directions, and it answers in a natural voice. Two different AI capabilities are at work: **speech recognition** turns spoken audio into text, and **speech synthesis** turns text into spoken audio. Most voice solutions use both.

## Speech recognition: from sound to text

Speech recognition is also called **speech to text**. Audio arrives as a waveform: a stream of numbers that describe how loud the sound is from moment to moment. Turning that into words takes two kinds of model working together:

1. An **acoustic model** listens to short slices of audio and works out which **phonemes** they contain. A phoneme is the smallest unit of sound in a language, such as the "k" sound at the start of "cat".
2. A **language model** takes the sequence of likely phonemes and works out the most likely **words** and sentences. It knows that "recognise speech" is more likely than "wreck a nice beach", even though they sound alike.

The result is text, usually with a confidence score and timing for each word.

### What people use it for

- **Captions** for live events, videos and meetings
- **Call transcription** for contact centres, so calls can be searched and summarised
- **Voice commands** in apps, cars and devices
- **Meeting notes**, often with **speaker diarisation**: labelling who spoke when ("Speaker 1", "Speaker 2")

### Real-time or batch

| Mode | How it works | Typical use |
|---|---|---|
| **Real-time** | Audio is streamed and text comes back while the person is still speaking | live captions, voice commands, voice assistants |
| **Batch** | Recorded files are sent as a job and processed later, often many at once | transcribing yesterday's recorded calls overnight |

Real-time matters when someone is waiting for the words. Batch suits large volumes of recordings where nobody needs the text immediately.

## Speech synthesis: from text to sound

Speech synthesis is also called **text to speech**. It runs the other way, in four broad steps:

1. **Text normalisation**: the text is cleaned up and expanded into words a voice can say. "Dr." becomes "doctor", "3:30" becomes "three thirty" and "₹500" becomes "five hundred rupees".
2. **Phonemes**: each word is turned into its sounds.
3. **Prosody**: the system decides the **pitch** (how high or low), **rhythm** (timing and pauses) and **stress** (which syllables are emphasised). Prosody is what makes "You're coming?" sound like a question.
4. **Voice**: a voice model produces the audio waveform.

### Neural voices and SSML

Modern **neural voices** are produced by deep learning models trained on recordings of real speakers. They handle prosody well, so they sound natural rather than robotic.

When you need more control, you use **SSML** (Speech Synthesis Markup Language). SSML is an XML format that wraps your text and tells the voice how to say it:

```xml
<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="en-US">
  <voice name="en-US-AvaMultilingualNeural">
    Your order number is <say-as interpret-as="characters">AB12</say-as>.
    <break time="500ms"/>
    <prosody rate="slow" pitch="low">Please keep it safe.</prosody>
  </voice>
</speak>
```

With SSML you can control **pronunciation**, add **pauses**, and change the **speed** and **pitch** of a phrase.

## Related speech capabilities

- **Speech translation**: recognise speech in one language and return text or speech in another, for example a lecture in Hindi with English captions.
- **Language identification**: detect which language is being spoken before transcribing it.
- **Custom speech models**: improve recognition of words a general model gets wrong, such as product names, medical terms or local place names, by training with your own examples.

## A worked example

A clinic wants three things: live captions on its video consultations, transcripts of last week's recorded calls, and spoken appointment reminders.

- **Live captions** need **real-time** speech recognition, because the patient reads them while the doctor speaks.
- **Last week's calls** suit **batch transcription**: hundreds of files, processed as one job, with diarisation to separate the doctor from the patient. A custom speech model helps with medicine names.
- **Spoken reminders** need **speech synthesis**. A neural voice reads "Your appointment is at 3:30 on Friday", and SSML adds a short pause before the time so it is easy to hear.

## Try it

1. Turn on live captions in a video call app or on your phone, and speak a sentence that contains a product name or an unusual surname. Note which words it gets wrong: those are the words a custom speech model would fix.
2. Paste the SSML above into any text-to-speech tool that accepts SSML, such as the Speech playground in the Microsoft Foundry portal, and listen. Change `rate="slow"` to `rate="fast"` and listen again.
3. Nothing is created in either step, so there is nothing to clean up.

## Exam tips

- **Acoustic model**: audio to phonemes. **Language model**: phonemes to words. Don't swap them.
- "Transcribe recorded calls overnight" points to **batch transcription**; "live captions" points to **real-time** recognition.
- "Read the reply aloud" is **speech synthesis** (text to speech), not recognition.
- **Prosody** is pitch, rhythm and stress; **SSML** is how you control pronunciation, pauses, speed and pitch.
- "Who said what" in a meeting transcript is **speaker diarisation**.

## Key terms

- **Phoneme**: the smallest unit of sound in a language.
- **Acoustic model**: maps audio to phonemes.
- **Language model**: maps phonemes to likely words and sentences.
- **Speaker diarisation**: labelling which speaker said each part of a transcript.
- **Prosody**: the pitch, rhythm and stress of speech.
- **Neural voice**: a synthetic voice produced by a deep learning model.
- **SSML**: Speech Synthesis Markup Language, an XML format that controls how text is spoken.
