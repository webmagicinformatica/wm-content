# Common AI workloads: generative and agentic AI, text, speech, vision and information extraction

A shop owner tells you three things she wants: replies drafted for customer emails, a phone line that understands callers, and supplier invoices typed into her accounts automatically. Those sound like one "AI project", but they are three different kinds of work, and each needs a different kind of solution. Naming the workload is the first step in choosing the right tool.

## What a workload is

An **AI workload** is a category of task that AI handles in a typical way. Six come up again and again:

| Workload | What it does | Typical example |
|---|---|---|
| Generative AI | Creates new content from a prompt | Draft an email reply, write code, create an image |
| Agentic AI | Plans and takes actions toward a goal using tools | Find a free slot and book a meeting |
| Text analysis | Finds meaning and facts in written text | Detect sentiment in reviews, find names and addresses |
| Speech | Turns speech into text and text into speech | Transcribe calls, read a reply aloud |
| Computer vision | Understands images and video, or generates images | Describe a photo, detect objects, read a sign |
| Information extraction | Turns documents and media into structured fields | Pull the total and date from a receipt |

The categories overlap, and a real solution often combines several. But the exam-style question "which kind of AI does this scenario need?" almost always has one best answer.

## Generative AI

**Generative AI** uses models that create new content in response to a prompt: text, code, images, audio or video. The output did not exist before; the model produces it. Drafting, rewriting, summarising in a friendly tone, answering questions and creating images are all generative tasks.

## Agentic AI

**Agentic AI** goes one step further. An **agent** combines a model, instructions and tools. Given a goal, it plans steps, calls tools (search the web, query a calendar, run code, call an API) and uses the results to decide what to do next. The key sign is **action**: the system does something on your behalf rather than only producing text. "Book a meeting for me" or "check stock and reorder if low" are agentic.

## Text analysis

**Text analysis**, a branch of natural language processing, extracts meaning from text you already have:

- **language detection**: which language the text is in;
- **sentiment analysis**: positive, negative, neutral or mixed;
- **key phrase extraction**: the main talking points;
- **entity recognition**: people, places, organisations, dates;
- **personal data (PII) detection**: names, phone numbers and addresses to redact;
- **summarisation**: a shorter version of a long text.

## Speech

**Speech** covers two directions. **Speech recognition** (speech to text) turns audio into words, for captions, call transcription and voice commands. **Speech synthesis** (text to speech) turns text into natural-sounding audio, for reading answers aloud. A voice assistant uses both, with a generative model in between.

## Computer vision

**Computer vision** lets software understand images and video: describe a scene, tag what is in it, detect and locate objects, or read printed and handwritten text (optical character recognition, OCR). Today many of these tasks are done by multimodal models that accept an image in the prompt. **Image generation**, creating new pictures from a text description, sits alongside vision in most exam outlines.

## Information extraction

**Information extraction** turns unstructured content into structured fields an application can use: an invoice number, a total, a list of line items, a call summary. It works on documents and forms, but also on images, audio and video. The output is data, usually JSON, that can go straight into a database or workflow.

## Worked example: clue words

Scenario questions hide the workload in a few words. Learn to spot them:

| Clue words | Workload |
|---|---|
| "summarise reviews", "detect sentiment", "find names in emails" | Text analysis |
| "read receipts", "extract invoice fields", "fill a form from a scan" | Information extraction |
| "answer by voice", "transcribe calls", "live captions" | Speech |
| "describe a photo", "count cars", "read a street sign" | Computer vision |
| "write a product description", "create an image from a prompt" | Generative AI |
| "book a meeting for me", "look it up and update the order" | Agentic AI |

Back to the shop owner: drafting email replies is generative AI, the phone line is speech (probably with a generative model behind it), and the invoices are information extraction.

## Try it

1. Write down five AI features you have used this week, for example phone dictation or a photo search.
2. Next to each, write the workload it belongs to.
3. For any that combine workloads, list each part separately (dictation is speech; a voice assistant that books a table is speech plus agentic AI).

Nothing is created, so there is nothing to clean up.

## Exam tips

- Look for the verb: *create* points to generative AI, *act* or *book* to agentic AI, *extract fields* to information extraction.
- "Read the text in an image" is vision (OCR); "pull the total from a receipt into a field" is information extraction.
- Summarising can be text analysis or generative AI; if the question stresses a new, friendly rewrite, it is generative.
- Speech recognition is speech to text; speech synthesis is text to speech. Don't swap them.

## Key terms

- **Workload:** a category of AI task, such as speech or computer vision.
- **Agent:** a model plus instructions and tools that plans and takes actions toward a goal.
- **OCR:** optical character recognition, reading text from images.
- **PII:** personally identifiable information, such as names, phone numbers and addresses.
- **Structured output:** named fields and values, usually JSON, that an app can store or use.
