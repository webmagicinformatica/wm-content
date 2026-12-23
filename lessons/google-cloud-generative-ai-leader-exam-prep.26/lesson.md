# Google Cloud's grounding offerings: Agent Search, RAG APIs and Grounding with Google Search

A retailer has three gen AI ideas on the table. The support team wants an assistant that answers customers from the product manuals, live within weeks. The legal team wants a contract tool that finds exactly the right clause across thousands of agreements, with retrieval tuned to its own rules. The marketing team wants an assistant that writes about current trends. All three need grounding, but each fits a different Google Cloud offering. The exam expects you to pick the right one.

## RAG, step by step

**Retrieval-augmented generation (RAG)** is the most common way to ground a model in your own data. It has three steps, and sometimes a fourth:

1. **Retrieval**: search your content for the passages most relevant to the question.
2. **Augmentation**: add what was found to the prompt, alongside the question.
3. **Generation**: the model writes the answer from that augmented prompt, ideally with citations.
4. **Iteration** (optional): if the first results aren't enough, search again or refine the question, then answer.

Retrieval often uses **embeddings**: lists of numbers that represent the meaning of a piece of text, so the system can find passages that mean the same thing even when they use different words. "Refund" and "money back" land close together.

## Offering 1: pre-built RAG with Agent Search

**Agent Search** (formerly Vertex AI Search) is Google Cloud's **managed, out-of-the-box** search and answer system over your data. You connect data stores, such as files in Cloud Storage, website content or BigQuery tables, and Agent Search handles the indexing, retrieval, ranking and answers.

- **Citations**: answers link back to the source documents.
- **Permissions**: it can respect who is allowed to see which document.
- **Fastest to value**: little or no custom code; business teams can have a working search app quickly.

**Fits**: the support team's assistant over product manuals.

## Offering 2: the RAG APIs on Agent Platform

The **RAG APIs** are **building blocks** on Agent Platform for developers who need **control over each step**:

- **RAG Engine**: a managed pipeline for ingesting, chunking, indexing and retrieving your content.
- **Vector Search**: a fast index that finds the closest matches among large numbers of embeddings.
- **Embeddings**: models that turn text into those meaning-based numbers.
- **Ranking**: re-orders results so the most relevant come first.
- **Grounded generation**: generates answers grounded on the retrieved content, with citations.

You choose how documents are split, which results count, and how answers are built. More control means more work and more skills needed.

**Fits**: the legal team's contract tool, which needs custom retrieval rules.

## Offering 3: Grounding with Google Search

**Grounding with Google Search** bases answers on **fresh, public web information** and returns **source links**. It needs no data of your own. It is available as a tool when you use Gemini models on Agent Platform and in Google AI Studio.

**Fits**: the marketing team's assistant on current trends.

## The decision tree

| Question | If yes |
|---|---|
| Is the answer in **your own data**, and do you want it **out of the box**? | **Agent Search** |
| Is it in **your own data**, and do you need **custom control** of retrieval? | **RAG APIs** (RAG Engine, Vector Search and the rest) |
| Does it need **public, current facts**? | **Grounding with Google Search** |

Clue words: "quickly", "little code", "managed" point to Agent Search; "custom", "control", "developers" point to the RAG APIs; "latest news", "current public information" point to Grounding with Google Search.

## How RAG changes the output

| Without RAG | With RAG |
|---|---|
| General answers from training data | **Specific** answers from your content |
| May be out of date | **Current**, as fresh as your sources |
| Hard to check | **Citations** to check |
| Can hallucinate | **Fewer hallucinations**, but not zero |

One warning: RAG is **only as good as the retrieved content**. If your documents are out of date, contradictory or missing, the answers will be too. Keep sources clean and current.

## A worked example

The retailer's support team creates an Agent Search app over its product manuals in Cloud Storage. Customers ask "How do I reset the X200 kettle?" and get a short answer with a link to the right page of the manual. When a manual changes, the team updates the file and the answers follow. They didn't write retrieval code, and the app respects which manuals are public.

## Try it

1. Open Google AI Studio at aistudio.google.com with a personal account.
2. Ask: "What were the main technology news stories this week?" with grounding off, then turn on **Grounding with Google Search** in the tools or run settings panel and ask again. Compare the answers and links.
3. Write down one idea from your own work and decide: Agent Search, RAG APIs or Grounding with Google Search. Give one reason.
4. Clean up: delete the prompts if you don't want to keep them.

## Exam tips

- **Agent Search**: managed, out-of-the-box RAG over your data, with citations and permissions; fastest to value.
- **RAG APIs** (RAG Engine, Vector Search, embeddings, ranking, grounded generation): custom control for developers.
- **Grounding with Google Search**: fresh public web information with source links.
- RAG = **retrieval, augmentation, generation**, and optional iteration; only as good as the retrieved content.

## Key terms

- **RAG**: retrieving relevant content and adding it to the prompt before the model generates an answer.
- **Embedding**: numbers that represent the meaning of text, used to find similar passages.
- **Agent Search**: Google Cloud's managed enterprise search and answer service.
- **RAG Engine**: a managed RAG pipeline on Agent Platform.
- **Vector Search**: a fast index for finding the closest embeddings.
