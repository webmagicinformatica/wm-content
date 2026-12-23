# Domain 2 review: which Foundry feature, which code

"A support team wants callers to speak to an agent and hear spoken answers." "A script must keep the context of a chat with an agent across several questions." "An app must pull the total from each receipt and send unsure values to a person." Domain 2 of AI-901, "Implement AI solutions by using Microsoft Foundry", is the larger part of the exam, and most of its questions ask you to match a scenario like these to the right Foundry feature or the right line of code. This review lines them up. Check the exam page for the current weighting.

## Prompts

- The **system prompt** (called **instructions** in Foundry) sets the role, scope, tone, format and refusal rules. It applies to every turn.
- The **user prompt** is the task for one turn.
- In the portal, instructions go in the playground's **Instructions** box. In code, they go in the `instructions` argument of `responses.create`.
- Few-shot examples show the format you want; "answer only from the supplied text" is grounding.

## The Foundry portal

| Scenario | Where |
|---|---|
| Deploy a model | **Build** > **Models**, or the model catalog > **Deploy** |
| Try prompts and settings | the deployment's **playground** |
| Turn a playground setup into an agent | **Save as agent** (or **Build** > **Agents**) |
| Give an agent current web facts | **Tools** > **Web search** |
| Ground an agent in your documents | **Knowledge** (Foundry IQ) |
| Let users talk to an agent | **Voice mode** in the agent's configuration |
| Try an agent in a browser | **Publish** > **Preview web app** |
| Block harmful content or jailbreaks | **Build** > **Guardrails** |

Portal labels change from time to time, so learn the feature, not only the button.

## The Foundry SDK

The project endpoint accepts **Microsoft Entra ID only**, so Python uses `DefaultAzureCredential`:

```python
project = AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"],
                          credential=DefaultAzureCredential())
client = project.get_openai_client()
response = client.responses.create(model=os.environ["MODEL_DEPLOYMENT"],
                                   instructions="Answer briefly.",
                                   input="What is a token?")
print(response.output_text)
```

- `model` is your **deployment name**.
- For a chat with history, pass `previous_response_id`, or send the earlier messages yourself.
- For an **agent**, bind the client to it and use a **conversation**:

```python
client = project.get_openai_client(agent_name="computing-historian")
conv = client.conversations.create()
response = client.responses.create(conversation=conv.id,
                                   input=[{"role": "user", "content": "Who was Ada Lovelace?"}])
```

Conversations and responses replaced the threads and runs of the retired Assistants API. A 401 or 403 means a sign-in or role problem (check the **Foundry User** role); a 429 means the rate limit was reached.

## Text and speech

- **Azure Language**: `TextAnalyticsClient(endpoint, AzureKeyCredential(key))`; `detect_language` for the language with a confidence score, `recognize_pii_entities` for `redacted_text` and entities. Choose it when you need **consistent, structured values**; choose a **model** when you need flexible output such as a summary in a given tone.
- **Azure Speech**: `SpeechConfig` with a key and a region or endpoint; **`SpeechRecognizer`** for speech to text, **`SpeechSynthesizer`** for text to speech; `AudioConfig` picks a microphone or a file.
- **Voice Live**: to **respond to spoken prompts** with a speech-to-speech voice agent, low latency, end-of-turn detection and interruption handling. It is managed, so you don't deploy a model of your own for it. **Voice mode** on a Foundry agent uses it.

## Vision and image generation

- **Interpret an image**: send an `input_text` part and an `input_image` part (a URL or a base64 data URL) to a **multimodal** model in `responses.create`.
- **Create an image**: `images.generate(model=<image deployment>, prompt=..., size="1024x1024")` returns base64 data in `data[0].b64_json`.
- **Create a video**: a video model such as **sora-2** (preview) runs as an asynchronous job.

## Information extraction

- **Azure Content Understanding**: choose an analyzer. **Read** for text, **Layout** for tables and structure, **prebuilt-receipt** or **prebuilt-invoice** for those documents, **prebuilt-audioSearch** and **prebuilt-videoSearch** for media, a **custom** analyzer for your own fields.
- In code: `begin_analyze(analyzer_id=..., inputs=[AnalysisInput(url=...)])`, then `poller.result()`; each field has a value and a **confidence** score, so low scores can go to a person.

## A worked example

"A museum wants visitors to photograph an old computer and ask about it, and also wants a poster image of the exhibition." Photograph and ask: a multimodal model with `input_image`. Poster: `images.generate` on an image deployment. If the visitors should **speak** their questions, add **Voice Live** through an agent's voice mode. If the museum wants the model numbers from scanned catalogue cards as fields, that's **Content Understanding**.

## Try it

1. Write ten scenarios on cards, one per row of the portal table and one per SDK call above.
2. Shuffle them, and name the feature or the call for each in under ten seconds.
3. For any you miss, reread that topic and redo its lab step.
4. Nothing to clean up.

## Exam tips

- `AIProjectClient` + `DefaultAzureCredential` + `get_openai_client()` + `responses.create()` is the chat pattern; the project endpoint is **Entra ID only**.
- Agents: `get_openai_client(agent_name=...)`, `conversations.create()`, `responses.create(conversation=...)`.
- Structured, consistent text values: **Azure Language**; flexible writing: a **model**.
- Spoken prompts and spoken answers: **Voice Live** (agent **Voice mode**).
- Receipts and invoices: a **prebuilt** Content Understanding analyzer; `begin_analyze` then `poller.result()`.

## Key terms

- **Instructions**: Foundry's name for the system prompt.
- **Conversation**: the object that keeps an agent chat's history.
- **Voice Live**: Azure Speech's managed speech-to-speech service for voice agents.
- **Analyzer ID**: the name of the Content Understanding analyzer you call.
