# RAG: answering from your own documents

You ask an AI assistant how many days of leave you can carry into next year. It answers with a confident number. But the model has never seen your company's leave policy. That number is a guess that sounds like a fact.

Retrieval-augmented generation, or **RAG**, fixes this. The model answers from your own documents instead of from memory.

## Why a model needs help with your data

A foundation model learns from a very large dataset collected up to a point in time. That point is its **training cut-off**. This creates three gaps:

- It has never seen your **private** documents: internal policies, product manuals, support notes.
- It doesn't know what **changed** after its training cut-off.
- When you ask anyway, it still writes **fluent**, confident text. That is how hallucinations happen.

You could retrain the model every time a policy changes, but that is slow and expensive. RAG takes a different path.

## What RAG is

In RAG, the application looks up relevant passages from your documents **before** the model answers, and puts them in the prompt. The model then answers from that text.

The model itself doesn't change. The knowledge lives outside it, in your documents. Think of an open-book exam: the student is the same, but now they can check the right pages before writing.

## How a question is answered: three steps

1. **Retrieve.** The question is turned into an **embedding**, a list of numbers that captures its meaning. A vector database compares it with the stored chunks and returns the few whose meaning is closest. A **chunk** is a short piece of a document.
2. **Augment.** The application adds those chunks to the prompt, with instructions such as "answer only from this context" and "say you don't know if the answer isn't there".
3. **Generate.** The model writes an answer **grounded** in that text and points to the sources it used, so a person can check each claim against the original page.

## The ingestion side: preparing documents

None of that works unless the documents were prepared first. This is **ingestion**. It runs before anyone asks a question, and again whenever a document changes.

1. **Load** the documents from where they live, such as file storage or a wiki.
2. **Chunk** them. Chunks that are too large add noise and use up tokens in the context window. Chunks that are too small lose their context.
3. **Embed** each chunk with an embedding model, which turns it into a vector. Use the same embedding model for chunks and questions, so their vectors can be compared.
4. **Store** the vectors in a vector database, together with the chunk text and its source.

When a document changes, you ingest it again (often called a sync). Until you do, answers come from the old version.

| Stage | When it runs | Steps |
|---|---|---|
| Ingestion | Before questions, and after changes | Load, chunk, embed, store |
| Query | Every time someone asks | Retrieve, augment, generate |

## Benefits and limits

Benefits:

- **Current answers:** update the documents and ingest them again. There is no retraining.
- **Citations:** answers can show where they came from.
- **Fewer hallucinations:** the model works from real text. Fewer, not zero, so the citations still matter.

Limits:

- The answer is only as good as the retrieval. If the wrong chunks come back, the answer is wrong or the model says it doesn't know.
- Retrieved chunks use space in the context window and cost tokens, so more chunks mean more cost and more latency.
- RAG adds knowledge. It does not change the model's tone or output format.

## RAG or fine-tuning

Learners often mix these up. Fine-tuning trains the model on examples and changes its weights. RAG leaves the model unchanged.

| You need | Better fit |
|---|---|
| Answers from private or frequently changing documents | RAG |
| Answers that show their sources | RAG |
| A consistent tone, format or domain style | Fine-tuning |
| General writing or reasoning on text you paste in | The model alone, with a good prompt |

To update a RAG system, you update the documents and ingest them again. To update a fine-tuned model, you train it again, and it can't show where an answer came from. Many teams use both: fine-tuning for how the model behaves, RAG for what it knows.

## Worked example: an internal IT help desk

A company keeps three short help-desk documents: password reset, VPN setup and laptop requests. An employee asks: "How do I reset my password?"

Retrieval finds the password-reset chunk as a strong match, and a weaker match about locked accounts. The application builds this prompt:

```text
Answer only from the context below.
Cite sources as [1], [2].
If the answer is not in the context, say you don't know.

Context:
[1] password-reset.md: Open the self-service portal, choose Forgot password and follow the emailed link.
[2] account-lockout.md: If your account is locked, contact the help desk.

Question: How do I reset my password?
```

The model answers from chunk 1 and cites it: "Open the self-service portal, choose Forgot password and follow the link sent to your email [1]." The employee can open the page and check.

The same pattern serves other business uses: staff asking policy questions, and product support answers drawn from manuals. Cloud platforms also offer managed RAG. For example, Amazon Bedrock Knowledge Bases handles chunking, embedding, storage and retrieval for you; check the current documentation for its options.

## Try it

You only need any chat assistant. Use made-up content, never real confidential documents.

1. Write a short made-up policy of three or four sentences, for example a fictional cafe's refund policy.
2. In a new chat, ask a question the policy answers, without pasting the policy. Note that the reply is generic or a guess.
3. In another new chat, paste a prompt like the one above: instructions, your policy labelled `[1]`, then the question.
4. Ask a question the policy does not answer and check that the model says it doesn't know.
5. Compare the answers. Delete the chats if you like; nothing else was created.

## Exam tips

- Words like **private**, **internal**, **changes often** or **cite the source** in a scenario point to RAG.
- RAG does not change the model's weights; fine-tuning does. For tone or output format, think fine-tuning.
- Know both halves: ingestion (chunk, embed, store) and query (retrieve, augment, generate).
- On AWS, the managed RAG feature is Amazon Bedrock Knowledge Bases.
- RAG reduces hallucinations but does not remove them.

## Key terms

- **Retrieval-augmented generation (RAG):** looking up relevant passages and adding them to the prompt before the model answers.
- **Chunk:** a short piece of a document, the unit that is embedded and retrieved.
- **Embedding:** a list of numbers (a vector) that captures the meaning of text.
- **Vector database:** a store that finds the vectors closest in meaning to a query.
- **Ingestion:** loading, chunking, embedding and storing documents so they can be retrieved.
- **Grounded answer:** an answer based on supplied source text, ideally with citations.
