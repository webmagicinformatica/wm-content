# Grounding: first-party, third-party and world data

An insurance company's assistant gets three questions in one morning. "Does my home policy cover water damage?" "What does a roof repair usually cost in my region?" "Is there a storm warning for my city today?" A foundation model on its own can't answer any of them reliably. It has never seen the customer's policy, it may not have the latest repair figures, and it knows nothing about today's weather. Each question needs **grounding**, but from a different kind of source.

## What grounding is

**Grounding** connects a model's output to **verifiable sources**, so that answers are:

- **Accurate**: based on real information, not on what sounds likely.
- **Current**: able to use information newer than the model's training data, its **knowledge cutoff**.
- **Cited**: linked to the sources used, so a person can check them.

Grounding is one of the main ways to reduce **hallucinations** (confident but wrong answers). The model still writes the answer, but it writes it from the sources you provide rather than from memory alone.

The exam separates three kinds of grounding data.

## First-party enterprise data

**First-party data** is your organisation's own information: documents, databases and systems.

- Policies and contracts
- Product catalogues and price lists
- Support tickets, manuals and internal wikis
- Records in a database such as BigQuery or Cloud SQL

**Use it for company-specific questions**: "What does my policy cover?", "What is our refund rule?", "What is the status of order 1042?" No public source can answer these, because the answer exists only inside your organisation.

First-party grounding must respect access rules. A customer should only get answers from their own policy, and an employee only from documents they are allowed to read. Agent Search, Google Cloud's managed enterprise search service, can do this, and we look at it with the other grounding offerings.

## Third-party data

**Third-party data** is information from outside your organisation that you **license** or get from a **partner**.

- Market and financial data feeds
- Industry databases, such as repair-cost benchmarks or medical reference data
- Data from a supplier or a business partner

**Use it for specialist facts** that neither your own files nor the public web cover well. Check the licence: it may limit how you can use or show the data.

## World data

**World data** is **public, current information**, such as news, weather, public websites and published regulations. Google Cloud offers **Grounding with Google Search**, which bases answers on fresh results from Google Search and returns links to the sources.

**Use it for current public events and facts**: "Is there a storm warning today?", "What did the regulator announce this week?"

## Choosing the right source

| Question type | Grounding source | Insurance example |
|---|---|---|
| About your company, customers or products | **First-party** | "Does my policy cover water damage?" |
| Specialist facts from a licensed or partner source | **Third-party** | "What does a roof repair usually cost here?" |
| Current public events and facts | **World data** | "Is there a storm warning today?" |

Many real assistants use **more than one** source. The insurer's claims assistant could check the customer's policy (first-party), compare a repair estimate with a licensed benchmark (third-party), and confirm a public storm warning (world data), all in one conversation.

## A worked example

A customer writes: "A storm damaged my roof last night. Am I covered, and is the repair quote I was given reasonable?"

1. **First-party**: the assistant retrieves the customer's own policy and finds the storm-damage section.
2. **World data**: it confirms, through Grounding with Google Search, that a storm was reported in that area.
3. **Third-party**: it compares the quote with the licensed repair-cost benchmark.
4. It answers with citations to the policy section, the public source and the benchmark, and hands the claim to a human adjuster to approve.

## Try it

1. Open Google AI Studio at aistudio.google.com with a personal account.
2. Ask a question about a very recent public event with grounding turned off. Note the answer.
3. Turn on **Grounding with Google Search** in the tools or run settings panel (the layout changes, so look for it there), and ask again. Compare the answers and the source links.
4. In the Gemini app or Gemini Notebook, upload a made-up policy document and ask a question only it can answer. That is first-party grounding in miniature.
5. Clean up: delete the uploaded file and chats if you don't want to keep them.

## Exam tips

- **Grounding** connects output to verifiable sources: more accurate, current and cited answers.
- **First-party** = your own documents and databases; use it for company-specific questions.
- **Third-party** = licensed or partner data; use it for specialist facts.
- **World data** = public, current information, for example through **Grounding with Google Search**.

## Key terms

- **Grounding**: connecting a model's output to verifiable sources.
- **First-party enterprise data**: an organisation's own documents, databases and systems.
- **Third-party data**: licensed or partner data brought in from outside.
- **World data**: public, current information, such as the web.
- **Grounding with Google Search**: grounding answers on fresh Google Search results, with source links.
