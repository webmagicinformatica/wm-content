# Lab: Evaluate your RAG app for groundedness and relevance

**Goal:** turn your RAG app's answers into an evaluation dataset, score it with Foundry's groundedness and relevance evaluators, find a deliberately invented answer from its low groundedness score, and measure the effect of a prompt change.

**Where and cost:** your own Azure subscription, in Azure Cloud Shell and the Microsoft Foundry portal. About 30 minutes. Evaluators use your chat deployment as the judge model, so you pay for its tokens: a few cents for two small runs.

**Before you start:** continue with `rag.py`, the `bikes-kb` index and the `~/ai103` virtual environment from the RAG lab (`source ~/ai103/bin/activate`, with `PROJECT_ENDPOINT`, `MODEL_DEPLOYMENT`, `EMBEDDING_DEPLOYMENT` and `SEARCH_ENDPOINT` exported).

## 1. Build the dataset

1. Create `make_eval.py`, which runs five questions through your app and writes one JSON object per line with `query`, `context` (the retrieved sources) and `response`. It adds a sixth row whose response invents a 60-day return window (unless you pass `--no-fake`):

   ```bash
   cat > make_eval.py <<'PY'
   import json, sys
   from rag import answer, retrieve

   QUESTIONS = [
       "How long do I have to return an unused item?",
       "What does the frame warranty cover?",
       "How often should I get my bike serviced?",
       "Can I trade in a 7-year-old bike?",
       "Is a helmet included when I rent a bike?",
   ]
   out = sys.argv[1] if len(sys.argv) > 1 else "eval_before.jsonl"
   with open(out, "w") as f:
       for q in QUESTIONS:
           text, context = answer(q)
           f.write(json.dumps({"query": q, "context": context, "response": text}) + "\n")
       if "--no-fake" not in sys.argv:
           q = "How long do I have to return an unused item?"
           context = "\n".join(f"[{t}] {c}" for t, c in retrieve(q))
           f.write(json.dumps({"query": q, "context": context,
                               "response": "You can return unused items within 60 days, no receipt needed."}) + "\n")
   print("wrote", out)
   PY
   python make_eval.py eval_before.jsonl
   ```

   Expect `wrote eval_before.jsonl`. Run `head -c 600 eval_before.jsonl` to check the three fields.

2. Download the file to your computer: in Cloud Shell select **Manage files** (or the upload/download icon) > **Download** and enter `eval_before.jsonl`.

## 2. Run an evaluation in the Foundry portal

1. Open your project in https://ai.azure.com and find **Evaluations** (under **Observe** or **Build**, depending on the portal layout). Select **Create** (or **New evaluation**).
2. Choose to evaluate an existing **Dataset** and upload `eval_before.jsonl`.
3. Select the evaluators **Groundedness** and **Relevance**. For the judge model, choose your `gpt-5.4-mini` deployment.
4. Map the fields if asked: `query` to query, `response` to response, `context` to context.
5. Name the run `rag-before` and submit. It usually completes within a few minutes.

## 3. Read the results

1. Open `rag-before`. Note the average groundedness and relevance scores (each on a 1 to 5 scale, with a pass or fail against a threshold).
2. Open the row-level results. Find the invented 60-day answer: expect the lowest groundedness score, with a reason saying the response isn't supported by the context (the source says 30 days and a receipt).
3. Notice its relevance can still be high: the answer is on topic, just wrong. That's why groundedness, not relevance, is the fabrication check.

## 4. Change the prompt and compare

1. In `rag.py`, make the instructions stricter, for example:

   ```text
   Every sentence must end with the title of the source that supports it in square brackets. If a fact isn't in the sources, don't state it.
   ```

2. Rebuild the dataset without the invented row: run `python make_eval.py eval_after.jsonl --no-fake`. Download `eval_after.jsonl`.
3. Create a second evaluation `rag-after` with the same evaluators and judge, and compare the two runs (select both and **Compare**, if offered, or note the averages side by side). Compare the five real questions only: exclude the invented row from `rag-before` in your arithmetic.

## Check your work

You're done when the results show groundedness and relevance scores with reasons for all six rows of `rag-before`, the invented answer has the lowest groundedness, and you have before-and-after averages for the prompt change.

## Clean up

Nothing new to delete: the evaluations used your existing chat deployment. Delete the two evaluation runs if you want a tidy project. Keep `rag.py`, the index and the search service for the next labs.
