# Lab: Build a tiny RAG that answers with citations

## Goal

You will build retrieval-augmented generation (RAG) in about fifty lines of Python: split three short Northwind Leaf policy pages into chunks by heading, find the chunks that match a question with embeddings, and have Gemini answer only from those chunks with a citation, or say "I don't know" when the pages don't cover the question.

## Where and cost

- **Where:** your `ai-beginners` notebook in Google Colab.
- **Time:** about 20 minutes.
- **Cost:** nothing. About a dozen requests on the Gemini API free tier, which has rate limits. If you see `429` or `RESOURCE_EXHAUSTED`, wait a minute and run the cell again.
- **Privacy:** the policies below are made up. Don't load real company documents on the free tier: Google may use free-tier requests to improve its products.

## Before you start

Continue in your `ai-beginners` notebook from the embeddings lab. If Colab has restarted, run the install cell, the setup cell (`client` and `MODEL`) and the embeddings lab's cells that define `EMBED_MODEL`, `embed` and `cosine` again first.

RAG has three steps: **retrieve** the passages that match the question, **augment** the prompt with them, and **generate** an answer from them.

## 1. Load the policy pages and chunk them by heading

Add a text cell with the heading `Tiny RAG`, then this code cell. It holds three short policy pages as Markdown text, the way they might be saved as files.

```python
POLICIES = {
"leave-policy.md": """# Northwind Leaf leave policy
## Annual leave
Full-time staff get 20 days of paid annual leave each calendar year. Part-time staff get leave in proportion to their hours. Book leave in the HR portal at least 5 working days ahead.
## Sick leave
You get 10 days of paid sick leave each year. Tell your manager before 10:00 on your first sick day. A doctor's note is needed after 3 sick days in a row.
## Carrying leave over
You can carry up to 5 unused annual leave days into the next year. Carried-over days must be used by 31 March.
""",
"expenses-policy.md": """# Northwind Leaf expenses policy
## Travel
Book the cheapest reasonable option, usually a train or bus. A taxi is allowed when there is no public transport, when you travel between 22:00 and 06:00, or when you carry heavy samples.
## Meals
On a work trip, meals are covered up to 40 EUR a day, or 2,000 INR a day in India. Alcohol is never covered.
## Claiming expenses
Submit each claim within 30 days through the expenses form, with a photo of every receipt. Your manager approves claims, and payment follows with your next salary.
""",
"remote-work-policy.md": """# Northwind Leaf remote work policy
## Working from home
You can work from home up to 2 days a week, agreed with your manager. Core hours are 10:00 to 16:00 on every working day.
## Equipment
Northwind Leaf provides a laptop and a headset. A one-time home office allowance of 150 EUR can be claimed through the expenses form.
## Security at home
Lock your screen when you step away, connect through the company VPN, and never print customer data at home.
""",
}

def chunk_by_heading(file_name, text):
    """Split a Markdown page into one chunk per '## ' heading, with metadata."""
    chunks, title, heading, lines = [], "", None, []
    for line in text.splitlines():
        if line.startswith("# "):
            title = line[2:].strip()
        elif line.startswith("## "):
            if heading:
                chunks.append({"file": file_name, "heading": heading,
                               "text": f"{title} - {heading}\n" + "\n".join(lines).strip()})
            heading, lines = line[3:].strip(), []
        elif line.strip():
            lines.append(line)
    if heading:
        chunks.append({"file": file_name, "heading": heading,
                       "text": f"{title} - {heading}\n" + "\n".join(lines).strip()})
    return chunks

CHUNKS = [c for name, page in POLICIES.items() for c in chunk_by_heading(name, page)]
for c in CHUNKS:
    print(f"{c['file']:22} | {c['heading']}")
```

You should see nine lines, three per file, each with the file name and its heading. That file and heading are the **metadata** that will power the citations. Each chunk's text also starts with the page title and heading, so a chunk still makes sense on its own.

## 2. Embed the chunks and write a search function

```python
chunk_vectors = embed([c["text"] for c in CHUNKS])

def search(question, k=3):
    """Return the k chunks most similar to the question, best first."""
    q = embed([question])[0]
    scored = [(cosine(q, v), c) for v, c in zip(chunk_vectors, CHUNKS)]
    scored.sort(key=lambda pair: pair[0], reverse=True)
    return scored[:k]

for score, c in search("Can I take a taxi late at night?"):
    print(f"{score:.3f}  {c['file']} > {c['heading']}")
```

`cosine` comes from the embeddings lab. You should see three results, with `expenses-policy.md > Travel` at the top.

## 3. Answer only from the retrieved chunks, with a citation

The answer comes back in a fixed shape, like the invoices did, so your code can read the citation directly.

```python
from pydantic import BaseModel

class RagAnswer(BaseModel):
    answer: str
    source_file: str
    source_heading: str

RAG_RULES = (
    "You answer questions about Northwind Leaf policies. "
    "Use only the sources in the message, never your own knowledge. "
    "Set source_file and source_heading to the file and heading of the source you used, copied exactly. "
    "If the sources do not answer the question, set answer to exactly \"I don't know\" "
    "and leave source_file and source_heading empty."
)

def ask(question):
    hits = search(question)
    sources = "\n\n".join(
        f"[file: {c['file']} | heading: {c['heading']}]\n{c['text']}" for _, c in hits
    )
    response = client.models.generate_content(
        model=MODEL,
        contents=f"Sources:\n{sources}\n\nQuestion: {question}",
        config=types.GenerateContentConfig(
            system_instruction=RAG_RULES,
            temperature=0,
            response_mime_type="application/json",
            response_schema=RagAnswer,
        ),
    )
    answer = response.parsed or RagAnswer.model_validate_json(response.text)
    return answer, hits

answer, hits = ask("Can I take a taxi late at night?")
print(answer.answer)
print("Source:", answer.source_file, ">", answer.source_heading)
```

You should see a short answer saying a taxi is allowed between 22:00 and 06:00, and `Source: expenses-policy.md > Travel`.

## 4. Run the five test questions and check every citation

Four questions are answered by the pages. The last one is not: no page mentions a dress code.

```python
TESTS = [
    ("How many days of paid annual leave do full-time staff get?", "Annual leave"),
    ("When do I need a doctor's note for being sick?", "Sick leave"),
    ("What is the daily meal limit on a work trip in India?", "Meals"),
    ("How many days a week can I work from home?", "Working from home"),
    ("What is the dress code at the office?", None),  # not in the pages
]

for question, expected_heading in TESTS:
    answer, hits = ask(question)
    retrieved = {(c["file"], c["heading"]) for _, c in hits}
    print("Q:", question)
    print("A:", answer.answer)
    if expected_heading is None:
        ok = answer.answer.strip().lower().replace("\u2019", "'").startswith("i don't know")
        print("Check:", "OK, said I don't know" if ok else "PROBLEM: it should say I don't know")
    else:
        cited = (answer.source_file, answer.source_heading)
        print("Cited:", " > ".join(cited))
        print("Cited chunk was retrieved:", cited in retrieved)
        print("Right heading:", answer.source_heading == expected_heading)
    print()
```

You should see, for each of the first four questions, an answer that matches the policy text, `Cited chunk was retrieved: True` and `Right heading: True`. The dress code question should get `I don't know` and `OK, said I don't know`.

Then check one citation by hand. Pick an answer, find its cited heading in the `POLICIES` cell, and confirm the number in the answer (for example 20 days or 2,000 INR) is really written there.

If a check fails:

- `Cited chunk was retrieved: False` means the model cited something it was not given. Run the cell again; if it keeps happening, make the rule in `RAG_RULES` stricter.
- `Right heading: False` with a retrieved citation usually means search ranked a neighbouring chunk first. Print `search(question)` for that question to see what was retrieved.

Finally, add a text cell with one line on what happened for the dress code question and why that behaviour matters.

## Check your work

- Four answers cite the right heading.
- The dress code question gets "I don't know".
- Each citation matches a chunk that `search` actually returned, and your hand check found the answer's facts in the cited section.

## Clean up

Keep the notebook in your Google Drive and the key in Colab Secrets: the next labs use them. Nothing else was created.
