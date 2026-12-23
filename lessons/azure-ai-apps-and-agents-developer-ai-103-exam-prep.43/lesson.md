# Domains 3 to 5 review: vision, text, speech and information extraction

Domains 3, 4 and 5 are 10 to 15 percent each: computer vision, text analysis (including speech) and information extraction. Together they are as large as domain 1, and each one is roughly 5 to 8 questions in a 50-question practice exam (an estimate worked out from the weights, not an official count). The questions are usually "which service or setting?", so this review lays out the key services as three columns, then resolves six scenarios to one of them.

## Column 1: vision

- **Multimodal models** for captions, visual question answering and alt text. Instructions control length and style: a short caption, a long description, alt text plus an extended description for charts. Grounding rule: answer only from what is visible.
- **Image generation and editing** with gpt-image models: `images.generate`, and `images.edit` with a **mask** whose transparent area is the region to change. Generated images carry **content credentials (C2PA)**.
- **Sora 2** (preview) video: `videos.create` with a prompt, size and length, an optional `input_reference` image, polling until complete, then download; `videos.remix` for one targeted change. Jobs are kept for 24 hours; real people, copyrighted characters and faces in input images are refused.
- **Content Understanding** image and video analyzers: segments with timestamps, classify and generate fields. **Standard** mode for one file and one schema; **pro mode**, now called **agentic mode** in preview, reasons across several files and reference data.
- **Visual safety**: guardrails or Azure AI Content Safety for unsafe images; text inside an image is **indirect prompt injection** risk, so treat it as data and use Prompt Shields.

## Column 2: text and speech

- **Generative extraction** to JSON with structured outputs and enums; **Azure Language** for standard entities and **PII** detection with `redacted_text`. Sentiment, key phrases and summarisation in Azure Language are legacy capabilities.
- **Azure AI Content Safety** for harm severity; **Prompt Shields** for jailbreaks and hidden instructions.
- **Azure Translator** for scale, document translation with layout kept, transliteration and Custom Translator; an **LLM translation flow** for tone, glossaries and combined tasks.
- **Domain customisation**: prompting with a schema first, grounding for facts, fine-tuning only when prompts can't hold a style.
- **Speech**: the **cascade** (speech to text, model, text to speech) for control; a **voice-based prompt agent with Voice Live** for natural, low-latency conversation with interruption. **Phrase lists** for a few terms, **custom speech** for many terms, accents or noise. Audio-capable models when tone matters. **Speech translation** to several languages at once, or speech-to-speech.

## Column 3: information extraction

- **Foundry IQ (Azure AI Search)**: indexes with typed fields and vector fields; **push** with the SDK or **pull** with an indexer, data source and change tracking.
- **Query types**: keyword (BM25) for exact terms, vector for meaning, **hybrid** merged with Reciprocal Rank Fusion, and the **semantic ranker** with a semantic configuration.
- **Skillsets**: OCR, Document Layout, text split, embedding and custom Web API skills; **integrated vectorization** with a vectorizer.
- **RAG ingestion**: OCR, layout to Markdown, chunk by headings, embed, index with metadata, track deletions.
- **Knowledge bases** with agentic retrieval as an agent's knowledge tool; the Azure AI Search tool for one index.
- **Content Understanding analyzers**: Markdown for RAG, fields (extract, classify, generate) with confidence and grounding for automation.

## Six worked scenarios

| Scenario | Clue words | Answer |
|---|---|---|
| Replace only the sky in a product photo and keep everything else | "only", "keep the rest" | `images.edit` with a **mask** |
| Find the moments in warehouse video where a forklift appears, with times | "moments", "with times" | Content Understanding **video segments** |
| Remove names and phone numbers from chat logs before storing them | "before storing", "names and phone numbers" | Azure Language **PII detection**, `redacted_text` |
| A spoken assistant must feel natural and let callers interrupt | "natural", "interrupt" | **Voice Live** voice-based prompt agent |
| Search misses product codes with vector search and paraphrases with keyword search | "codes" and "paraphrases" | **Hybrid search** |
| Invoice totals must post automatically unless the value is uncertain | "unless uncertain" | Content Understanding analyzer with **confidence**, low scores to review |

## Exam readiness

- AI-103 replaced AI-102, which retired on 30 June 2026. It has five domains: D1 25 to 30 percent, D2 30 to 35 percent, D3, D4 and D5 10 to 15 percent each.
- You have 100 minutes; the passing score is 700 on a scale of 1 to 1,000. The price depends on your country: check the exam page.
- Use the free **Practice Assessment** and the **exam sandbox** on Microsoft Learn to get used to the question styles and interface.
- The certification is renewed every year with a free online assessment on Microsoft Learn.

## Try it

1. Take the domain 3, 4 and 5 questions of a practice exam without notes.
2. For each miss, write the column, the clue word and the service it points to.
3. Re-read the matching lesson notes, then re-answer the scenario in one sentence.
4. Nothing to clean up.

## Exam tips

- "Change one region of an image" is a **mask**; "change one thing in a video" is **remix**.
- "Standard entities or PII with offsets" is **Azure Language**; "custom fields from text" is **generative extraction** with a schema.
- "Interrupt and low latency" is **Voice Live**; "inspect each stage" is the **cascade**.
- "Scans return nothing" is **OCR**; "tables split across chunks" is **layout**-based chunking.
- "Markdown for RAG" and "fields for automation" both point to **Content Understanding** analyzers.

## Key terms

- **Mask**: an image whose transparent area marks the region to edit.
- **Segment**: a timed part of a video with its own description and fields.
- **Cascade**: speech to text, a model, then text to speech, as separate stages.
- **Hybrid search**: keyword and vector search merged into one ranked list.
- **Agentic mode**: Content Understanding's preview mode for reasoning across files, formerly pro mode.
