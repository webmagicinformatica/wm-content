# RAG in n8n: load, embed and search with a vector store

Your support team answers the same questions every week. How long is the refund window? When is support open? How does a customer reset a password? The answers are in a policy document, but nobody wants to search it during a busy shift. An AI agent could answer, but a model has never read your policy. Ask it anyway and it guesses.

Retrieval-augmented generation, or **RAG**, fixes this. Before the model answers, n8n finds the most relevant pieces of your own documents and gives them to the model. Here you build that in n8n with a vector store, without writing code.

## Two workflows, one knowledge base

A RAG setup in n8n is usually two workflows:

| Workflow | When it runs | What it does |
|---|---|---|
| Load (insert) | Once, and again whenever the documents change | Reads the documents, splits them into chunks, turns each chunk into numbers and stores them |
| Answer (retrieve) | Every time someone asks a question | Turns the question into numbers, finds the closest chunks and lets the model answer from them |

Keeping them apart means you don't re-read every document for every question. Both workflows point at the same store. With the Simple Vector Store, that link is the **Memory Key**, a name you choose, such as `support_policy`.

## The loading workflow

The loading workflow ends in a vector store node set to **Insert Documents**. The vector store is a root node with sub-nodes attached below it:

| Part | What it does |
|---|---|
| A trigger and your text | For example a Manual Trigger and an Edit Fields node holding the policy text, or a file read from storage |
| **Default Data Loader** | Turns the incoming text (JSON) or file (binary) into documents. You can add metadata, such as the document's name |
| **Recursive Character Text Splitter** | Splits each document into chunks, keeping paragraphs and sentences together where it can |
| **Embeddings** sub-node | Turns each chunk into a vector, a list of numbers that captures its meaning. For example Embeddings Google Gemini or Embeddings OpenAI |
| **Simple Vector Store** (Insert Documents) | Stores the vectors with the chunk text under the Memory Key |

The Default Data Loader has a **Simple** text-splitting option that uses the Recursive Character Text Splitter with a chunk size of 1,000 characters and an overlap of 200. Choose **Custom** when you want to connect your own splitter and set the numbers yourself.

## Chunk size and overlap

**Chunk size** is how many characters go into each chunk. **Chunk overlap** is how many characters each chunk repeats from the one before.

- Chunks that are too large mix several topics, so a search match is vague, and each chunk costs more tokens when it reaches the model.
- Chunks that are too small lose their context. An answer can end up split across two chunks.
- A small overlap means a sentence cut at a chunk boundary still appears whole in one chunk.

There is no perfect size. For a short policy, a few hundred characters per chunk with a small overlap is a good start. Test with real questions and adjust.

## Where the vectors live

The **Simple Vector Store** keeps everything in n8n's memory. It needs no account or credential, which makes it ideal for learning. It also has limits that rule it out for production:

- Its data is lost when n8n restarts, and it can be cleared when memory runs low.
- Memory keys are global on the instance. Any user who adds a Simple Vector Store node can read a key's data, whatever the original workflow's access settings. Don't load sensitive documents into it.

For production, use a store that keeps data on disk or in a managed service: **Qdrant**, **Pinecone**, **Supabase**, **PGVector** (Postgres) and others. Each needs its own credential. The workflow shape stays the same: you swap the store node and keep the loader, splitter and embeddings.

## Retrieval: the vector store as a tool

In the answering workflow, connect a vector store node to the AI Agent's **Tool** connector and set its mode to **Retrieve Documents (As Tool for AI Agent)**. Fill in:

- **Name** and **Description**: tell the agent what is in the store and when to search it, for example "Company support policy: refunds, support hours, passwords".
- **Memory Key**: the same key the loading workflow used.
- **Limit**: how many chunks come back for each search. Three to five is usually enough. More chunks cost more tokens and can bury the right one.

The tool needs its own embeddings sub-node, and it must use **the same embeddings model** as the loading workflow. Each model places meaning in its own space of numbers, so vectors from two different models can't be compared.

Finally, steer the agent in its system message: answer only from what the tool returns, name the document the answer came from, and say so when the policy doesn't cover the question. An answer with a source is an answer a person can check.

## Keeping answers current

The store holds a copy, not a live link. When the policy changes, run the loading workflow again. The **Clear Store** option on the insert node wipes the key's old chunks first, so outdated text doesn't sit next to the new version. With the Simple Vector Store, also re-run the load after every restart of n8n.

## Worked example

Asha's team writes a one-page support policy. The loading workflow splits it into a handful of chunks and stores them under `support_policy`. A support agent asks in chat: "Can a customer get a refund after 20 days?"

1. The agent reads the tool description and decides to search the policy.
2. The question is embedded with the same model, and the store returns the three nearest chunks. The top one says refunds are accepted within 14 days of purchase.
3. The agent answers: "No. Refunds are accepted within 14 days of purchase, so 20 days is outside the window (source: Support policy)."
4. The logs show the vector store tool call and the chunks it returned, so anyone can check the answer against the text.

## Try it

You need your chat model credential and an embeddings model from the same provider (a free-tier Google Gemini key works for both).

1. Create a workflow with a Manual Trigger and an Edit Fields node with one field, `policy`, holding three short paragraphs of made-up policy text.
2. Add a Simple Vector Store, mode **Insert Documents**, Memory Key `test_policy`. Attach a Default Data Loader (Type of Data: JSON) and an embeddings sub-node. Run the workflow.
3. In a chat workflow with an AI Agent, add a second Simple Vector Store on the Tool connector, mode **Retrieve Documents (As Tool for AI Agent)**, same Memory Key, same embeddings model, Limit 3.
4. Ask one question the text answers and one it doesn't. Open the logs and read the returned chunks.
5. Clean up: delete the test workflows. The in-memory data disappears when n8n restarts.

## Common mistakes

- Using one embeddings model to load and another to search. Results look random.
- Forgetting that the Simple Vector Store is empty after a restart, then wondering why the agent knows nothing.
- A vague tool description such as "documents", so the agent doesn't know when to search.
- Updating the document but not re-running the loading workflow.
- Loading confidential files into the Simple Vector Store, where any user on the instance can read them.

## Key terms

- **RAG (retrieval-augmented generation)**: finding relevant passages in your documents and giving them to the model before it answers.
- **Embedding**: a list of numbers (a vector) that captures the meaning of a piece of text.
- **Chunk**: a short piece of a document, the unit that is embedded and retrieved.
- **Vector store**: a database that stores vectors and finds the ones closest in meaning to a question.
- **Memory Key**: the name under which the Simple Vector Store keeps a set of vectors.
- **Default Data Loader**: the sub-node that turns incoming data into documents for a vector store.
