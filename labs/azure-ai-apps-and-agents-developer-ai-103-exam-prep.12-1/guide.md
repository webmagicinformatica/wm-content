# Lab: Add hybrid and semantic search to your index and compare results

**Goal:** run the same five questions against your `bikes-kb` index as keyword, vector, hybrid and (if your service offers it) hybrid with semantic ranking, and decide from evidence which query type suits this knowledge base.

**Where and cost:** your own Azure subscription, in the Azure portal and Azure Cloud Shell. About 30 minutes. Queries on the Free search tier cost nothing; embeddings for five questions cost a fraction of a cent. Search services start on the semantic ranker's Free plan, a monthly request allowance at no charge on every tier, including the Free tier; this lab uses about ten semantic queries.

**Before you start:** finish the RAG lab, so the search service, the `bikes-kb` index with eight documents and the `SEARCH_ENDPOINT` and `EMBEDDING_DEPLOYMENT` variables exist. Run `source ~/ai103/bin/activate && cd ~`, then check `echo $SEARCH_ENDPOINT`; if it prints nothing, run `export SEARCH_ENDPOINT="https://ai103-xx-search.search.windows.net"` again with your search service name.

## 1. Check the semantic ranker plan

1. In the Azure portal, open your search service and select **Settings** > **Premium features** (older portal versions call the page **Semantic ranker**).
2. Check that **Semantic ranker** is on the **Free** plan. It's the default, so you normally change nothing. Don't pick **Standard**: it's pay-as-you-go and needs the Basic tier or higher. If your region doesn't offer the semantic ranker, skip the semantic parts of this lab and note that: the other three query types still work.

## 2. Add a semantic configuration to the index

A semantic configuration tells the ranker which field is the title and which hold the content.

```bash
cat > add_semantic.py <<'PY'
import os
from azure.identity import DefaultAzureCredential
from azure.search.documents.indexes import SearchIndexClient
from azure.search.documents.indexes.models import (
    SemanticSearch, SemanticConfiguration, SemanticPrioritizedFields, SemanticField)

client = SearchIndexClient(os.environ["SEARCH_ENDPOINT"], DefaultAzureCredential())
index = client.get_index("bikes-kb")
index.semantic_search = SemanticSearch(
    default_configuration_name="default",
    configurations=[SemanticConfiguration(
        name="default",
        prioritized_fields=SemanticPrioritizedFields(
            title_field=SemanticField(field_name="title"),
            content_fields=[SemanticField(field_name="content")]))])
client.create_or_update_index(index)
print("semantic configuration added")
PY
python add_semantic.py
```

Adding a semantic configuration doesn't rebuild the index or re-upload documents: it only changes how results can be re-ranked at query time.

## 3. Write the comparison

The five questions use different words from the documents on purpose, except question 2, which repeats an exact phrase.

```bash
cat > compare.py <<'PY'
import os
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.search.documents import SearchClient
from azure.search.documents.models import VectorizedQuery

cred = DefaultAzureCredential()
openai = AIProjectClient(endpoint=os.environ["PROJECT_ENDPOINT"], credential=cred).get_openai_client()
search = SearchClient(os.environ["SEARCH_ENDPOINT"], "bikes-kb", cred)

QUESTIONS = [
    ("Can I get my money back for a helmet?", "Returns policy"),
    ("500 charge cycles", "E-bike batteries"),
    ("My chain wore out after a year. Will you replace it for free?", "Warranty"),
    ("How often should my bike get a tune-up?", "Servicing"),
    ("Can I swap my old bike for credit?", "Trade-in"),
]

def vq(question):
    vector = openai.embeddings.create(model=os.environ["EMBEDDING_DEPLOYMENT"], input=question).data[0].embedding
    return [VectorizedQuery(vector=vector, k_nearest_neighbors=3, fields="content_vector")]

def titles(results):
    return [r["title"] for r in results][:3]

def run(question, semantic):
    out = {
        "keyword": titles(search.search(search_text=question, select=["title"], top=3)),
        "vector": titles(search.search(search_text=None, vector_queries=vq(question), select=["title"], top=3)),
        "hybrid": titles(search.search(search_text=question, vector_queries=vq(question), select=["title"], top=3)),
    }
    if semantic:
        out["hybrid+semantic"] = titles(search.search(
            search_text=question, vector_queries=vq(question), select=["title"], top=3,
            query_type="semantic", semantic_configuration_name="default"))
    return out

if __name__ == "__main__":
    import sys
    semantic = "--no-semantic" not in sys.argv
    wins = {}
    for question, expected in QUESTIONS:
        print(f"\n{question}  (expected: {expected})")
        for kind, top in run(question, semantic).items():
            first = bool(top) and top[0] == expected
            wins[kind] = wins.get(kind, 0) + first
            print(f"  {kind:16} {'OK ' if first else '   '} {top}")
    print("\nExpected document first:", wins)
PY
python compare.py
```

If the semantic ranker isn't available in your region, or the monthly free allowance is used up, the semantic query fails with an error about availability or billing: run `python compare.py --no-semantic`.

## 4. Read the results

For each question, the script marks `OK` where the expected document came first, and the last line counts them per query type. What you're likely to see:

1. **Keyword** wins on question 2, the exact phrase, but can miss questions phrased in different words: "tune-up" and "money back" don't appear in any document, and "helmet" matches the Rentals document.
2. **Vector** finds meaning ("tune-up" is close to "service") but can rank a near-miss first on exact terms.
3. **Hybrid** merges both lists with Reciprocal Rank Fusion, so it's usually right on more questions than either alone.
4. **Hybrid with semantic ranking** re-scores the top results with a language model trained for ranking, which helps most when several documents look relevant.

Your exact results may differ: eight short documents is a small index. The point is to measure on your own questions rather than assume.

## 5. Decide

Write two sentences: which query type you'd use for this knowledge base and why, using the win counts. Add one thing you'd do before trusting the result in production, such as testing with 50 real customer questions.

## Check your work

You're done when `compare.py` prints the top three titles for each query type and question, the final line counts how often each type put the expected document first, and you've written your recommendation.

## Clean up

Keep the search service for now. The final lab deletes the resource group, which removes it. The semantic configuration costs nothing when unused.
