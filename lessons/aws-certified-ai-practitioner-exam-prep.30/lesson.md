# FM metrics: ROUGE, BLEU, BERTScore and LLM-as-a-judge

Your team has two models that summarise support tickets. You read ten summaries from each, and they all look fine. Then you remember there are five thousand more. You can't read them all. You need a number that scores each answer the same way every time. That number is a metric, and the right one depends on the task.

## Why generated text needs its own metrics

Scoring a classifier is simple: each prediction is right or wrong. Generated text is different. The same idea can be written correctly in many ways, so there is rarely one exact answer to compare against.

Most text metrics fall into two groups:

- **Reference-based metrics** compare the model's output with a **reference**, a good answer written by a person. ROUGE and BLEU count overlapping words. BERTScore compares meaning.
- **Judge-based metrics** ask another model to grade the answer against criteria you choose. This is **LLM-as-a-judge**.

## ROUGE: how much of the reference is covered

ROUGE (Recall-Oriented Understudy for Gisting Evaluation) is the metric you will see most often for **summarisation**. It counts **n-grams**, short runs of words, that appear in both the reference and the model's output.

- **ROUGE-1** counts single words.
- **ROUGE-2** counts pairs of words in a row.
- **ROUGE-L** looks at the longest sequence of words that appears in both, in the same order.

ROUGE is **recall-oriented**: it divides by the reference.

```text
ROUGE-N recall = matching n-grams / n-grams in the reference
```

It asks one question: how much of the important content did the summary keep?

## BLEU: how much of the output matches

BLEU (Bilingual Evaluation Understudy) is the classic metric for **machine translation**. It looks at overlap from the other side: how much of the model's output also appears in one or more reference translations. That is **precision**, because it divides by the output.

BLEU combines matches of several lengths, usually up to four words. It also adds a **brevity penalty** for output that is shorter than the reference. Without it, a model could score well by writing only a few safe words. Scores run from 0 to 1 and are often shown as 0 to 100.

## BERTScore: matching meaning, not words

ROUGE and BLEU share a weakness: they only reward exact words. A correct paraphrase can score badly.

**BERTScore** fixes this with **embeddings**. A BERT-style language model turns each word into a vector that captures its meaning in its sentence. Words in the output are matched with the most similar words in the reference, and the other way round, so "lapsed" can match "expired". BERTScore reports precision, recall and F1, the same ideas you know from classifier metrics.

## LLM-as-a-judge

Sometimes there is no reference, or you care about qualities that word overlap can't see, such as tone or helpfulness. With **LLM-as-a-judge**, you give a judge model:

1. the question or prompt,
2. the answer to grade,
3. clear criteria, for example correctness, completeness and helpfulness.

The judge returns a score for each criterion, often with a short reason. Amazon Bedrock Model Evaluation can run LLM-as-a-judge jobs as well as automatic jobs with built-in metrics. Check the current documentation for which metrics each job type and task offers.

A judge is a model too. It can be wrong, inconsistent or biased, and each grading call costs tokens. Check a sample of its scores with people.

## Perplexity and accuracy

- **Perplexity** measures how surprised a language model is by a piece of text. Lower is better. It shows how fluently a model predicts text, not whether the facts are right.
- **Accuracy** is the share of answers that are exactly right. It suits tasks with one correct answer, such as classification or multiple choice.

## Choosing a metric

| Task or need | Usual metric | Why |
|---|---|---|
| Summarisation | ROUGE | Rewards covering the reference (recall) |
| Translation | BLEU | Rewards output that matches references (precision) |
| Paraphrases should still count | BERTScore | Compares meaning with embeddings |
| Tone or helpfulness, or no reference | LLM-as-a-judge | Grades against your criteria |
| One correct answer | Accuracy | Right or wrong |

No single metric tells the whole story. A summary can score well on ROUGE and still contain a made-up fact. Teams usually combine a few metrics with human review.

## Worked example

One reference and two model summaries. Ignore capitals and punctuation when you count.

```text
Reference: The VPN outage was caused by an expired certificate.   (9 words)
Model A:   An expired certificate caused the VPN outage.          (7 words)
Model B:   A lapsed security certificate broke the VPN.           (7 words)
```

- **Model A, ROUGE-1:** 7 of the 9 reference words appear in it, so recall is 7 / 9, about 0.78.
- **Model A, ROUGE-2:** the reference has 8 word pairs. Four of them appear in Model A ("an expired", "expired certificate", "the vpn", "vpn outage"), so 4 / 8 = 0.5.
- **Model A, precision:** all 7 of its words appear in the reference, so single-word precision is 7 / 7 = 1.0. BLEU would also apply a brevity penalty, because the output is shorter than the reference.
- **Model B, ROUGE-1:** only "the", "vpn" and "certificate" match, so 3 / 9, about 0.33. Yet Model B is correct. BERTScore would rate it much closer to Model A, because "lapsed" and "expired", and "broke" and "caused", are close in meaning.

## Try it

1. Open a spreadsheet or take a sheet of paper.
2. Copy the reference sentence from the worked example.
3. Write your own one-line summary of the same incident, in different words.
4. Count how many of the 9 reference words appear in your summary and work out ROUGE-1 recall.
5. Count how many of your words appear in the reference and work out single-word precision.
6. Write one sentence on whether the score is fair to your summary, and which metric would judge it better.
7. Clean up: nothing to clean up, because nothing was created.

## Exam tips

- "Summarisation" or "how much of the reference is captured" points to **ROUGE**. "Translation" points to **BLEU**.
- ROUGE is recall-oriented (divides by the reference). BLEU is precision-based, with a brevity penalty.
- "Semantic similarity" or "paraphrases should still score" points to **BERTScore**.
- Criteria such as helpfulness or correctness, especially without a reference, point to **LLM-as-a-judge**, which Amazon Bedrock Model Evaluation supports.
- Perplexity measures fluency, not factual correctness.

## Key terms

- **Reference:** a good answer written by a person, used to score model output.
- **N-gram:** a run of n words in a row (one word, a pair, and so on).
- **ROUGE:** recall-oriented overlap with a reference, mostly for summaries.
- **BLEU:** n-gram precision against references with a brevity penalty, mostly for translation.
- **BERTScore:** similarity of meaning using embeddings.
- **LLM-as-a-judge:** a model that grades answers against criteria.
- **Perplexity:** how surprised a model is by text; lower is better.
