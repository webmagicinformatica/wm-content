# Voice Live and voice agents: responding to spoken prompts

A customer calls a shop's help line and says, "I want to return the shoes I bought last week." They don't want to press 1 for returns. They want to talk, be understood, interrupt when the answer goes the wrong way, and hear a natural reply within a second. That is a **voice agent**: an AI solution that responds to spoken prompts with speech.

## Two ways to build a voice solution

| Architecture | How it works | Trade-offs |
|---|---|---|
| **Native speech to speech** | One audio-capable model, such as **gpt-realtime**, hears the audio and produces spoken audio directly | lowest delay and natural turn-taking; you depend on what that one model can do |
| **Cascade (cascaded)** | Three steps in a row: speech to text, then a text model writes the reply, then text to speech speaks it | you can pick each part (any text model, any voice) and see the text at every step; each hop adds some delay |

Both are valid. The cascade is easier to inspect and customise; native speech to speech feels more like a phone call with a person.

## Voice Live: a managed speech-to-speech service

**Voice Live** is part of **Azure Speech** in Foundry Tools. It joins speech recognition, a generative model and speech synthesis into **one low-latency API**, so your app sends audio in and gets audio back. It is **fully managed**: you choose a supported model when you configure it, but you don't deploy a model of your own. The model you choose affects the price, so check the current pricing page.

Voice Live handles the hard parts of a spoken conversation:

- **Noise suppression**: removes background noise such as traffic or a busy office.
- **Echo cancellation**: stops the agent hearing its own voice from the caller's speaker.
- **End-of-turn detection** (turn detection): decides when the caller has finished speaking. Simple detection waits for silence; semantic detection understands when a sentence is complete, so a thoughtful pause doesn't cut the caller off.
- **Interruption handling**: when the caller starts talking, the agent stops speaking and listens.
- **Voices and avatars**: hundreds of neural voices, and an optional speaking avatar.
- **Function calling**: the model can call your code, for example to look up an order.

Apps connect to Voice Live over a WebSocket (a connection that stays open so audio can flow both ways), or through the Voice Live SDK.

## Voice mode on a Foundry agent

You don't need to write code to try this. A **Foundry agent** in **Microsoft Foundry** can use Voice Live directly:

1. Create or open an agent in **Build** > **Agents** (or choose **Voice** as the interaction mode when you create it).
2. Turn on **Voice mode** in the agent's configuration.
3. Review the speech input settings (transcription, language, turn detection, noise suppression, echo cancellation) and the output settings, and pick a **voice**. Then save.
4. Start a voice session in the playground and speak. The status shows **Listening...** while you talk and **Speaking...** while the agent answers, and you can read a **transcript** of the session.

The agent keeps its instructions and tools, so the same agent now answers by voice. Portal labels change from time to time; if a setting has moved, look for it under the agent's voice or speech settings.

## Audio-capable models in code

The model catalog also lists **audio-capable models**, such as the **gpt-realtime** and **gpt-audio** families. Deployed in your Foundry resource, they can take audio as input in code and return audio or text. This is how you build your own native speech-to-speech app instead of using Voice Live. Model names and supported APIs change often, so check the catalog and the current documentation.

## Designing for the ear

A good written answer is often a bad spoken one. When you write a voice agent's instructions:

- Keep answers **short**: one or two sentences, then offer more.
- Start with a **greeting** that says what the agent can help with.
- Avoid lists, tables and links, which don't work when spoken.
- Plan a **hand-off to a human** for anything outside the agent's scope, and say so clearly.
- Don't invent facts such as refund amounts or deadlines; put that rule in the instructions.

## A worked example

A shop builds a returns agent. In the Foundry portal they create an agent with **Voice** interaction mode and instructions: greet the caller, explain the returns policy in short sentences, never promise a refund, and offer a human for anything else. They turn on **semantic turn detection**, **noise suppression** and **echo cancellation**, and choose a calm voice.

In testing, a caller says "I have a problem with... my order", pausing in the middle. Semantic turn detection waits for the whole sentence instead of answering after "with". Halfway through the agent's reply, the caller interrupts with "No, it was the shoes". The agent stops speaking, listens and answers about shoes. The transcript shows each turn.

## Try it

1. In the Microsoft Foundry portal (ai.azure.com), open **Build** > **Agents** and create an agent with short instructions: "You answer questions about AI concisely, in one or two sentences."
2. Turn on **Voice mode**, pick a voice and save.
3. Start a voice session, allow your microphone, and ask "How does speech recognition work?" Then interrupt the answer with a new question.
4. End the session and read the transcript.
5. Clean up: end the voice session (voice sessions bill for the audio and text tokens they process) and delete the agent if you won't use it again.

## Exam tips

- To **respond to spoken prompts**, use **Voice Live** (managed, no model deployment of your own) or a deployed audio-capable model such as **gpt-realtime**.
- **Native speech to speech**: one model hears and speaks. **Cascade**: speech to text, then a text model, then text to speech.
- **End-of-turn detection** decides when the caller has finished; **interruption handling** lets the caller cut in.
- **Voice mode** on a Foundry agent integrates Voice Live; the agent keeps its instructions and tools.

## Key terms

- **Voice agent**: an agent that listens, reasons and speaks.
- **Voice Live**: Azure Speech's managed speech-to-speech service for voice agents.
- **Native speech to speech**: one realtime model takes audio in and produces audio out.
- **Cascade**: speech to text, a text model and text to speech chained together.
- **End-of-turn detection**: deciding when a speaker has finished their turn.
- **Echo cancellation**: removing the agent's own voice from the incoming audio.
