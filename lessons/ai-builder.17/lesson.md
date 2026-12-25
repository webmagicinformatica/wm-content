# Answers you can trust: citations, "I don't know" and grounding checks

A customer asks TrailMart's assistant, "Can I return a tent after 30 days if it's unused?" The retrieved passages say tents have a 30-day window. The model answers, "Yes, unused tents can be returned within 45 days for a full refund [returns#1]." The citation looks convincing. The passage it points to says 30 days. Nobody checked.

A RAG answer is only trustworthy if three things hold: it says where each claim comes from, it refuses when the sources don't support an answer, and something checks it before the customer sees it.

## Answer only from the passages, and cite them

Give each passage a **short id and a title**, and tell the model exactly what to do with them:

```text
<help_pages>
[returns#1] Returns > Return window
You can return most items within 30 days of delivery, if they are unused and in their original packaging.

[delivery#1] Delivery > Delivery times
Standard delivery takes 3 to 5 working days.
</help_pages>

Rules:
1. Use only facts from <help_pages>.
2. After each claim, cite the passage id in square brackets, for example [returns#1].
3. If the pages don't contain the answer, say "I don't know" and suggest support@example.com.
```

Short ids are easy for the model to copy correctly and easy for your code to check. Long titles or URLs invite small copying mistakes.

## "I don't know" is a feature

An assistant that always answers is an assistant that sometimes invents. Say "I don't know" when:

- **retrieval is weak**: the best reranker score is below your threshold, so you don't even call the model with those passages; or
- **the passages don't contain the answer**: the model is told to say so, and the rules above give it permission.

A good refusal is polite and useful: "I couldn't find that in our help pages. You can email support@example.com, and a person will reply." Measure how often it happens. Too many refusals means retrieval or the help centre has gaps; too few may mean the model is guessing.

## Check the citations

Models sometimes cite ids that don't exist, or cite the wrong passage. Your code should **verify every cited id exists in what you sent**:

```python
cited = set(re.findall(r"\[([a-z0-9-]+#\d+)\]", text))
unknown = cited - {p["id"] for p in passages}
if unknown or not cited:
    ...  # treat as unsupported: retry once, or fall back to "I don't know"
```

Some model APIs offer **built-in citation features** that return cited spans of the documents you supplied, in a structured form. Check your provider's documentation; where they exist, they save you parsing and make the check more precise.

## Grounding checks

A valid citation id doesn't prove the claim. The tent answer above cited a real passage and still said 45 days. A **grounding check** is a second, cheap step that asks, for each claim, **"is this supported by the cited text?"**

- A **small model** with a strict prompt and a yes/no or JSON answer works well.
- A **natural-language-inference (NLI)** model classifies a claim against a passage as *entailed*, *contradicted* or *neutral*.

Remove or flag unsupported sentences. If the core of the answer is unsupported, replace the whole answer with "I don't know" and a hand-off. Grounding checks add latency and cost, so measure their value on your evaluation set like any other step.

## Show sources, and log the failures

- **Show sources in the interface**: numbered citations that open the passage, with the cited text highlighted. Users trust answers they can check, and they report problems when they find them.
- **Log every unsupported answer** (unknown citation, failed grounding check, refusal) with the question and the passages, and review the log weekly. It tells you what is missing from the help centre and where retrieval fails.

## Facts never come from memory

Policies, prices, delivery times and order details must come from **documents or tools**, never from the model's general knowledge. A model trained on the whole internet "knows" typical return windows, and they're not TrailMart's. Your prompt, your citation check and your grounding check together enforce this.

## Worked example: the tent question

1. **Retrieval** returns `[returns#1]` (30 days, unused, original packaging) and `[returns-policy#3]` (the category table: Tents, 30 days, unused).
2. **The model** answers: "Tents can be returned within 30 days of delivery if unused [returns-policy#3]. Refunds go to your original payment method within 2 days [returns#3]."
3. **Citation check**: both ids were sent. Passed.
4. **Grounding check**: sentence one is supported. Sentence two is not: `[returns#3]` says refunds reach the account within 5 to 7 working days after inspection. The sentence is removed.
5. **The customer sees** the first sentence with a numbered source that opens the returns table. The removed sentence is logged for review.

And for "What's the best trek near Manali?", the reranker scores every passage below the threshold, the model is never called, and the assistant replies that it can't help with that and suggests support@example.com.

## Try it

1. Write a prompt with three short passages, each with an id like `[returns#1]`, and the citation rules above.
2. Ask one question the passages answer and one they don't.
3. Check by hand: does every claim have a citation, does every cited id exist, and does the cited passage support the claim?
4. Write the one-line regex that extracts the cited ids. Nothing to clean up.

## Common mistakes

- Trusting citations without checking that the ids exist and support the claim.
- Forcing an answer when retrieval is weak instead of saying "I don't know".
- Letting the model state prices, policies or order details from memory.
- Hiding sources from users, so they can't check or report errors.
- Not logging unsupported answers, so the same gaps keep failing.

## Key terms

- **Citation**: a reference from a claim to the passage that supports it.
- **Grounding**: the degree to which an answer is supported by the provided sources.
- **Grounding check**: an automated step that tests each claim against its cited text.
- **Natural-language inference (NLI)**: classifying whether one text entails, contradicts or is neutral to another.
