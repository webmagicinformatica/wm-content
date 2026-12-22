# Choosing a model: quality, speed and cost

You need a support chatbot. You open a model catalog and see dozens of foundation models, each with a provider, a size and a price per token. It is tempting to pick the biggest one, the newest one, or the one at the top of a public leaderboard. A better approach is to write down what your use case needs, score each candidate against those needs, and test the shortlist on your own examples.

A **foundation model** is a large model pre-trained on broad data that you can use for many tasks. Choosing one well matters because the choice drives quality, speed and cost for every request your application makes.

## The core selection criteria

Start with these questions for every candidate model:

- **Modality.** What kinds of data does the model take in and produce: text, images, audio or video? A text-only model cannot read a photo of a receipt. If your task involves images, you need a multimodal model.
- **Quality on your task.** Not quality in general. A model that writes good stories may be weak at pulling fields out of invoices.
- **Latency.** How long you wait for an answer. A live chat needs a quick reply; an overnight report can wait.
- **Cost per token.** Most managed models are priced per token, with input and output tokens priced separately. Long prompts and long answers both add to the bill.
- **Context and output length.** The context window is how much text the model can read at once; the output limit is how much it can write back. A long contract needs a large context window.
- **Languages.** If your users write in several languages, check that the model handles each of them well.

## Model size and complexity: bigger is not always better

Models come in sizes. Larger, more complex models are often stronger at difficult reasoning and subtle writing. They are also usually slower and cost more per call, and at thousands of requests a day that difference adds up.

For simple jobs, such as classifying a ticket or writing a short reply, a smaller model is often good enough and much faster. A useful rule: **choose the smallest model that meets your quality bar**, and move to a larger one only when your tests show you need it.

## Criteria beyond the answer itself

Some criteria are about what you may need later, or what your organisation allows.

| Criterion | What to check |
|---|---|
| Customisation | Whether the model supports fine-tuning (training on your own labelled examples) or distillation (teaching a smaller model from a larger one). Not every model does. |
| Compliance | Where the model is available, where your data is processed, and whether that meets your company's and your regulator's rules. |
| Licensing | Open models come with licences that may limit how you use them; managed models come with the provider's terms. Read them before you build. |
| Prompt caching | Whether the model can reuse a repeated prompt prefix. If many requests start with the same long instructions, caching can cut both cost and latency on models that support it. |

Feature support changes often, so check the provider's current documentation for each model rather than relying on memory.

## Test on your own examples

**Public benchmarks** are standard tests that compare many models on shared tasks. They are useful for building a shortlist. But they say little about your data, your output format or your users.

So build a small **test set**: real prompts from your use case (with any personal data replaced by made-up values) and, for each one, a description of what a good answer contains. Run every shortlisted model on the same set with the same settings, and record quality, latency and token counts side by side. That evidence, not a leaderboard, should decide.

## Worked example: one scorecard, two winners

A team has two use cases: a live support chatbot that gives short answers in three languages, and a nightly job that summarises long reports. It shortlists three models from one family and runs its own test set on each.

| Criterion | Model A (large) | Model B (mid-sized) | Model C (small) |
|---|---|---|---|
| Quality on the team's tests | Passes both tasks | Passes the chatbot test | Fails both tasks |
| Latency | Slowest | Fast | Fastest |
| Cost per call | Highest | Medium | Lowest |
| Context window | Fits long reports | Too short for long reports | Too short for long reports |
| Languages | Good | Good | Limited |

- **Support chatbot:** speed, cost and languages matter most, and answers are short. Model B wins: it is fast, cheaper per call than Model A, and passed the tests.
- **Long summaries:** the context window and quality matter most, and nobody waits in real time. Model A wins, even though it costs more per call.
- **Model C** was the fastest and cheapest, but it failed the quality tests. A cheap model is only a good deal when its answers are good enough.

The same scorecard produced two different winners, because each use case weights the criteria differently.

## Try it

1. Pick a task you really have, such as summarising a support ticket. Write five realistic prompts using made-up names and data, and for each one note what a good answer must include.
2. Open a model playground you have access to, for example the Amazon Bedrock chat playground or another provider's playground. Choose two models of different sizes from the same family.
3. Send the five prompts to both models with the same settings. Use a compare mode if the playground offers one.
4. For each answer, record a quality score from 1 to 5, the latency, and the input and output tokens if the playground shows them.
5. Using the provider's current pricing page, estimate the daily cost of each model at the volume you expect.
6. Choose the smallest model that meets your quality bar and write one sentence explaining why.
7. Clean up: playground chats usually keep no resources, so there is nothing to delete. You pay only for the tokens you used; check the current pricing page if you are unsure.

## Exam tips

- Scenario questions list requirements such as "lowest latency", "lowest cost", "long documents" or "images and text". Map each one to a criterion, and check modality first: a model that cannot accept the input is out.
- "Choose the largest model" is a common wrong answer. When a smaller model meets the quality bar, the faster and cheaper option is usually the right choice.
- Long input documents point to a large context window. Many requests sharing the same long instructions point to prompt caching.
- If a question asks how to confirm a model fits a use case, prefer evaluating on your own representative prompts over relying only on public benchmarks.
- Customisation support (fine-tuning, distillation), compliance and licensing are selection criteria too, not afterthoughts.

## Key terms

- **Modality:** the kind of data a model accepts or produces, such as text, images, audio or video.
- **Latency:** the time between sending a request and receiving the answer.
- **Token:** a small piece of text that models read and write; the usual unit of pricing.
- **Context window:** the maximum amount of input a model can consider at once.
- **Prompt caching:** reusing a repeated prompt prefix across requests to reduce cost and latency on supported models.
- **Fine-tuning:** further training a model on labelled examples to change its behaviour, style or format.
- **Distillation:** training a smaller model to imitate a larger one.
- **Public benchmark:** a standard test used to compare many models on shared tasks.
