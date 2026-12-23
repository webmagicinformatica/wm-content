# RAG in n8n: load, embed and search with a vector store

Your support team answers the same questions every week. How long is the refund window? When is support open? How does a customer reset a password? The answers are in a policy document, but a model has never read it. Ask it anyway and it guesses.

Retrieval-augmented generation, or **RAG**, fixes this. Before the model answers, n8n finds the most relevant pieces of your documents and gives them to the model.

## Two workflows, one knowledge base

A RAG setup in n8n is usually two workflows:

| Workflow | When it runs | What it does |
|---|---|---|
| Load (insert) | Once, and whenever documents change | Splits the documents into chunks, turns each into numbers and stores them |
| Answer (retrieve) | For every question | Turns the question into numbers, finds the closest chunks and answers from them |

Both workflows point at the same store. With the Simple Vector Store, that link is the **Memory Key**, a name you choose, such as `support_policy`.

## The loading workflow

The loading workflow ends in a vector store node set to **Insert Documents**, with sub-nodes attached below it:

| Part | What it does |
|---|---|
| A trigger and your text | For example a Manual Trigger and an Edit Fields node holding the policy text |
| **Default Data Loader** | Turns incoming text (JSON) or a file (binary) into documents, with optional metadata such as the document's name |
| **Recursive Character Text Splitter** | Splits each document into chunks, keeping paragraphs and sentences together |
| **Embeddings** sub-node | Turns each chunk into a vector, a list of numbers that captures its meaning, for example Embeddings Google Gemini |
| **Simple Vector Store** (Insert Documents) | Stores the vectors with the chunk text under the Memory Key |

The Default Data Loader's **Simple** text splitting uses the Recursive Character Text Splitter with a chunk size of 1,000 and an overlap of 200. Choose **Custom** to connect your own splitter and set the numbers.

## Chunk size and overlap

**Chunk size** is the number of characters in each chunk; **chunk overlap** is how many it repeats from the one before.

- Too large: chunks mix topics, matches get vague, and each costs more tokens.
- Too small: chunks lose their context, and an answer can be split across two.
- A small overlap keeps a sentence cut at a boundary whole in one chunk.

For a short policy, a few hundred characters with a small overlap is a good start. Test with real questions and adjust.

## Where the vectors live

The **Simple Vector Store** keeps everything in n8n's memory and needs no credential, which makes it ideal for learning. Two limits rule it out for production:

- Its data is lost when n8n restarts, and it can be cleared when memory runs low.
- Memory keys are global on the instance: any user who adds a Simple Vector Store node can read a key's data. Don't load sensitive documents into it.

For production, use a store such as **Qdrant**, **Pinecone**, **Supabase** or **PGVector** (Postgres), each with its own credential. You swap the store node and keep the loader, splitter and embeddings.

## Retrieval: the vector store as a tool

In the answering workflow, connect a vector store node to the AI Agent's **Tool** connector and set its mode to **Retrieve Documents (As Tool for AI Agent)**. Fill in:

- **Name** and **Description**: what is in the store, for example "Company support policy: refunds, support hours, passwords".
- **Memory Key**: the same key the loading workflow used.
- **Limit**: how many chunks come back for each search. Three to five is usually enough; more cost tokens and can bury the right one.

The tool needs its own embeddings sub-node with **the same embeddings model** as the loading workflow. Each model places meaning in its own space of numbers, so vectors from two models can't be compared.

In the system message, tell the agent to answer only from what the tool returns, name the source document, and say so when the policy doesn't cover the question. An answer with a source can be checked.

## Keeping answers current

The store holds a copy, not a live link. When the policy changes, run the loading workflow again, with **Clear Store** on so the key's old chunks are wiped first. With the Simple Vector Store, also re-run it after every restart of n8n.

## Worked example

Asha's one-page support policy is loaded under `support_policy`. A support agent asks in chat: "Can a customer get a refund after 20 days?" The agent reads the tool description and searches the policy. The question is embedded with the same model, and the top chunk says refunds are accepted within 14 days of purchase. The agent answers: "No. Refunds are accepted within 14 days, so 20 days is outside the window (source: Support policy)." The logs show the tool call and the chunks it returned, so anyone can check the answer.

## Try it

You need your chat model credential and an embeddings model (a free-tier Google Gemini key works for both).

1. Create a workflow with a Manual Trigger and an Edit Fields node whose field `policy` holds three short paragraphs of made-up policy.
2. Add a Simple Vector Store, mode **Insert Documents**, Memory Key `test_policy`. Attach a Default Data Loader (Type of Data: JSON) and an embeddings sub-node. Run the workflow.
3. In a chat workflow with an AI Agent, add a second Simple Vector Store on the Tool connector, mode **Retrieve Documents (As Tool for AI Agent)**, same Memory Key, same embeddings model, Limit 3.
4. Ask one question the text answers and one it doesn't, and read the returned chunks in the logs.
5. Clean up: delete the test workflows. The in-memory data disappears when n8n restarts.

## Common mistakes

- Using one embeddings model to load and another to search. Results look random.
- Forgetting that the Simple Vector Store is empty after a restart, then wondering why the agent knows nothing.
- Loading confidential files into the Simple Vector Store.

## Key terms

- **RAG (retrieval-augmented generation)**: giving the model relevant passages from your documents before it answers.
- **Embedding**: a list of numbers (a vector) that captures the meaning of a piece of text.
- **Chunk**: a short piece of a document that is embedded and retrieved.
- **Vector store**: a database that finds the vectors closest in meaning to a question.
- **Memory Key**: the name under which the Simple Vector Store keeps a set of vectors.
- **Default Data Loader**: the sub-node that turns incoming data into documents for a vector store.
