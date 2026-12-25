# Lab: Compare meanings with embeddings

## Goal

You will turn eight short sentences into embeddings, measure how close their meanings are with cosine similarity, and rank them against a question. You will see sentences match on meaning even when they share no words, which is the idea behind every AI search over documents.

## Where and cost

- **Where:** your `ai-beginners` notebook in Google Colab.
- **Time:** about 15 minutes.
- **Cost:** nothing. Two embedding requests on the Gemini API free tier, which has rate limits. If you see `429` or `RESOURCE_EXHAUSTED`, wait a minute and run the cell again.
- **Privacy:** Google may use free-tier requests to improve its products, so use only made-up sentences like the ones below.

## Before you start

Continue in your `ai-beginners` notebook from the earlier labs. If Colab has restarted, run the install cell and the setup cell (the one that creates `client` and `MODEL`) again first.

An **embedding** is a long list of numbers that stands for the meaning of a piece of text. Texts with similar meanings get lists that point in a similar direction. **Cosine similarity** measures that: close to 1 means very similar, lower means less related.

## 1. Embed eight sentences

Add a text cell with the heading `Embeddings`, then add a code cell and run it:

```python
import numpy as np

EMBED_MODEL = "gemini-embedding-2"  # if it is not found, use a current embedding model from AI Studio

SENTENCES = [
    "How many days of annual leave do I get each year?",
    "What is my yearly holiday allowance?",
    "The office kettle is broken again.",
    "Can I claim my taxi fare back from the company?",
    "Travel costs for work trips are reimbursed.",
    "Our green tea is picked in early spring.",
    "I feel unwell and cannot come to work today.",
    "Sick days need a doctor's note after three days.",
]

def embed(texts):
    """Return one embedding (a row of numbers) per text."""
    contents = [types.Content(parts=[types.Part(text=t)]) for t in texts]
    result = client.models.embed_content(model=EMBED_MODEL, contents=contents)
    return np.array([e.values for e in result.embeddings])

vectors = embed(SENTENCES)

print("Sentences embedded:", vectors.shape[0])
print("Numbers per embedding:", vectors.shape[1])
print("First five numbers of sentence 1:", np.round(vectors[0][:5], 4))
```

The `embed` function wraps each sentence in its own `Content`, so you get one embedding per sentence. (If you pass a plain list of strings, newer multimodal embedding models can combine them into a single embedding.) One request embeds all eight sentences. You should see `Sentences embedded: 8`, the length of each embedding (several hundred or a few thousand numbers, depending on the model), and five numbers that mean nothing to a person on their own.

## 2. Compare every pair

Cosine similarity divides the dot product of two vectors by their lengths. Add this cell:

```python
def cosine(a, b):
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))

n = len(SENTENCES)
scores = np.zeros((n, n))
for i in range(n):
    for j in range(n):
        scores[i, j] = cosine(vectors[i], vectors[j])

for i in range(n):
    others = [j for j in range(n) if j != i]
    best = max(others, key=lambda j: scores[i, j])
    print(f"{scores[i, best]:.3f}  {SENTENCES[i]}")
    print(f"       closest: {SENTENCES[best]}\n")
```

For each sentence you see its closest partner and their score. Look for these pairs:

- "How many days of annual leave..." and "What is my yearly holiday allowance?" share almost no words, but mean nearly the same thing.
- "Can I claim my taxi fare back..." and "Travel costs for work trips are reimbursed." also match without sharing words.
- "The office kettle is broken again." has no close partner, so its best score is lower than the others.

The exact numbers depend on the model. What matters is the order: related pairs score higher than unrelated ones.

## 3. Rank the sentences for a question

Now do what a search engine over your documents does: embed a question and sort the sentences by similarity to it.

```python
QUESTION = "Who pays when I take a cab to meet a client?"

q_vector = embed([QUESTION])[0]

ranked = sorted(range(n), key=lambda i: cosine(q_vector, vectors[i]), reverse=True)
print("Question:", QUESTION, "\n")
for rank, i in enumerate(ranked, start=1):
    print(f"{rank}. {cosine(q_vector, vectors[i]):.3f}  {SENTENCES[i]}")
```

You should see the taxi sentence and the travel costs sentence at the top, even though the question says "cab", not "taxi", and never says "travel" or "reimbursed". Sentences about other topics, such as tea or the kettle, score clearly lower.

Try one more question of your own: change `QUESTION`, for example to `"I have a fever, what do I do?"`, and run the cell again. The sick leave sentences should move to the top.

## 4. Write down what you saw

Add a text cell under the results and write two short notes in your own words:

1. **A meaning match without shared words:** for example, "'cab' in my question matched 'taxi fare' and 'travel costs' although they share no words."
2. **One surprise:** something you did not expect, such as a score that was higher or lower than you guessed, or two unrelated sentences that scored fairly high.

## Check your work

- The ranking cell lists all eight sentences for your question, with the most relevant first.
- The pairs cell shows a closest partner for every sentence.
- Your text cell records one meaning match without shared words, and one surprise.

## Clean up

Keep the notebook in your Google Drive and the key in Colab Secrets: the next labs use them. Nothing else was created.
