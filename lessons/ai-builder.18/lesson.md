# Keeping the RAG index fresh: updates, deletes and per-user access control

TrailMart changes its delivery page: free standard delivery now starts at a different order value. A week later, the assistant still quotes the old threshold. Nobody re-indexed. In the same week, a customer asks about "my order", and the assistant quotes details from another customer's order, because every order note was in one shared index and the prompt said "only use this customer's data".

Both failures are about the index, not the model. An index is a copy of your sources, and copies go stale and leak unless you manage them.

## Documents change: re-index by content hash

Re-indexing everything every night works for a small help centre, but it gets slow and expensive as you grow. Instead:

1. Compute a **content hash** (for example SHA-256) of each source document.
2. Compare it with the hash stored at the last ingestion.
3. **Unchanged**: skip. **Changed**: re-parse, re-chunk and re-embed that document, then replace its chunks. **New**: add it. **Missing from the source**: delete all its chunks.

You can go further and hash each chunk, so only the chunks that actually changed are re-embedded.

## Store what you need for exact updates

Every chunk should carry:

| Field | Why |
|---|---|
| `source_id` | Which document it came from, so you can delete or replace all its chunks |
| `version` or `content_hash` | Which version of the document it reflects |
| `updated_at` | When it was indexed, for freshness monitoring |
| `permissions` | Who may see it: tenant, user, group or "public" |
| `embed_model` | Which model produced its vector |

Without `source_id`, "delete this document" becomes a guess.

## Changing the embedding model means re-embedding everything

Vectors from different embedding models (or different versions of one model) are not comparable. If you change the model, **re-embed every chunk** into a new index, test it on your evaluation set, and switch over in one step. Keep the model name with the index, and have your code refuse to search an index built with a different model from the one embedding the question.

## Access control belongs in retrieval

Never rely on the prompt to hide data ("only use documents for customer 1042"). The model can be confused or manipulated, and once text is in the prompt, it can appear in the answer.

Instead, **filter at query time**, before ranking: only chunks whose `permissions` match the current user's tenant, user id or groups are ever candidates. The model never sees what the user may not read, so no prompt injection can reveal it.

```python
results = hybrid_search(question, k=8, filters={"tenant": user.tenant, "visible_to": user.groups})
```

Test it like any other security control: a test user asks for another user's data and must get nothing.

## Deletion requests must reach the index

When a customer closes their account or asks for their data to be deleted, under privacy laws such as India's **DPDP Act** or the EU's **GDPR**, the deletion must reach every copy: the database, the **search index**, any **caches** of answers, and **backups** within your retention policy. An index built from customer tickets is personal data too. Make "delete everything for this person" one documented, tested job.

## Monitor freshness

Watch a few numbers on a dashboard:

- **Index age**: time since the last successful ingestion, per source.
- **Failed ingestions**: documents that could not be parsed or embedded.
- **Documents never retrieved**: often a parsing problem, or content nobody needs.
- **Stale answers** found in user feedback.

Alert when index age passes your agreed limit.

## Worked example: one edit, one delete, two customers

1. The source folder has ten help pages. `delivery.md` is edited (the free-delivery threshold changes) and an old `gift-wrapping.md` page is deleted.
2. The ingestion job hashes all files. Eight are unchanged and skipped. `delivery.md` has a new hash: its four chunks are replaced. `gift-wrapping.md` is gone: its chunks are deleted. Only one document is embedded again, instead of a full rebuild.
3. Order notes are indexed with `permissions: customer=<id>`. Two customers ask, "What's the status of my order?" Each search is filtered by the asking customer's id, so each gets only their own order notes, even though the question is identical.

## Try it

1. Take a small folder of text files and compute a SHA-256 hash for each (`sha256sum *.md`).
2. Edit one file and delete another, and run the command again.
3. Write down which files you would re-embed, skip and delete.
4. List the metadata fields your own index would need for exact updates and access control. Nothing to clean up.

## Common mistakes

- Never re-indexing, or re-indexing everything every time.
- Chunks without a source id, so deletes and updates are guesswork.
- Mixing vectors from two embedding models in one index.
- Enforcing access control in the prompt instead of in the search filter.
- Deleting a customer's data from the database but not from the index, caches or backups.

## Key terms

- **Content hash**: a fingerprint of a document's content that changes when the content changes.
- **Incremental indexing**: updating only new, changed and deleted documents.
- **Query-time filtering**: restricting search results to what the current user may see.
- **Index freshness**: how recently the index reflects its sources.
