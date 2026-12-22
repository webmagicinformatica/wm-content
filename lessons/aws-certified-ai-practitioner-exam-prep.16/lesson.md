# The foundation model lifecycle: data, pre-training, fine-tuning, evaluation, deployment and feedback

A team wants a help-desk assistant that answers staff questions about passwords, VPN access and laptops. Nobody on the team has ever trained a model, and nobody needs to. The reason is that a foundation model has a lifecycle with two owners. The provider builds the model, and you build with it.

## What the lifecycle is and why it matters

A foundation model (FM) is a large model pre-trained on broad data. It can then be adapted to many tasks. Its lifecycle is the set of stages it goes through, from raw data to a working application that keeps improving. The AWS Certified AI Practitioner exam guide lists these stages:

- data selection
- model selection
- pre-training
- fine-tuning
- evaluation
- deployment
- feedback

Knowing the stages helps you answer two practical questions:

- Which work does my team actually have to do?
- When something goes wrong, which stage do I go back to?

## The provider's half

**Data selection and curation.** A model provider, such as Amazon for its Amazon Nova models, gathers very large collections of text and code. For multimodal models, it also gathers images and other media. Curation means filtering out low-quality and harmful content, removing duplicates and deciding what the provider is allowed to use.

**Model selection (provider view).** Before training, the provider chooses the model's architecture and size. This is why the exam guide lists model selection before pre-training. For you, model selection means something different: picking an existing model, as described below.

**Pre-training.** The model learns from the curated data, mostly by predicting the next token. Most of this needs no human labels, which is called self-supervised learning. Pre-training is the most expensive stage. It needs large clusters of specialised chips running for a long time, so only a few organisations do it.

**Provider fine-tuning.** Providers usually fine-tune the pre-trained model before release. Instruction tuning and human feedback teach it to follow requests and behave safely. Then the provider publishes it, for example in the Amazon Bedrock model catalog.

## Your half

| Stage | What you do | Example on AWS |
|---|---|---|
| Model selection | Pick an existing FM that fits the use case | Amazon Bedrock model catalog, SageMaker JumpStart |
| Adaptation | Improve results with prompts, RAG or fine-tuning | Bedrock Knowledge Bases, custom models |
| Evaluation | Test on examples like your real workload, with automatic metrics, human reviewers or both | Amazon Bedrock Model Evaluation |
| Deployment | Make it available to users | A managed API (Amazon Bedrock) or your own endpoint |
| Feedback | Collect user ratings, failed questions and monitoring data | Ratings in your app, logs |

## Adaptation: the cheapest step first

- **Prompt engineering**: clearer instructions and examples. It is cheap and fast, and nothing inside the model changes.
- **Retrieval-augmented generation (RAG)**: the application retrieves relevant pieces of your own documents and adds them to the prompt. It adds knowledge the model doesn't have, such as company policies. The model stays the same, and answers can cite your documents.
- **Fine-tuning**: further training on your own labeled examples to get a consistent style, format or domain behaviour. It changes the model's weights, so it costs more to train and to run.

The rule: try the cheapest step that meets the need, and move up only when evaluation shows you must.

## The feedback loop

Deployment isn't the end. Feedback shows where the application fails, and it flows back into adaptation. You fix a prompt, add a missing document to the knowledge base, or collect examples for fine-tuning. Then you evaluate again before the change goes live. The lifecycle is a loop, not a straight line.

You rarely go back to pre-training yourself. When a provider releases a newer model, you can return to model selection and evaluate it against the one you have.

Providers run their own improvement loops. On Amazon Bedrock, your prompts and outputs are not used to train the base models. Check the current Bedrock data protection documentation for the details.

## Pre-training vs fine-tuning

| | Pre-training | Fine-tuning |
|---|---|---|
| Who | Model providers | Providers or customers |
| Data | Huge, mostly unlabeled datasets | Smaller sets of labeled examples |
| Purpose | General knowledge of language and the world | A task, format or style |
| Cost | Very high | Much lower, but not free |

## Worked example: a help-desk assistant

1. **Select.** The team opens the Bedrock model catalog and picks Amazon Nova Lite, a fast, low-cost model.
2. **Adapt.** They write a clear system prompt and add a knowledge base over their password, VPN and laptop guides.
3. **Evaluate.** They run twenty real staff questions and check each answer. Two answers are wrong, so they fix the prompt before launch.
4. **Deploy.** They put the assistant in the staff portal, with a thumbs-up and a thumbs-down button.
5. **Feedback.** Low ratings show a missing printer guide. They add it to the knowledge base and evaluate again.

They never collected training data or pre-trained anything. All their work sat in the customer's half of the lifecycle.

## Try it

1. Sign in to the AWS console and switch the Region to US East (N. Virginia), us-east-1.
2. Open Amazon Bedrock and go to the model catalog. If the menu has moved, check the current Amazon Bedrock documentation.
3. Filter by the provider Amazon and open the card for Amazon Nova Lite. Note its input and output modalities and whether customisation, such as fine-tuning, is listed.
4. Open the card for a model from another provider and compare the same details.
5. Pick a use case of your own. Write down which stages you would own and which the provider has already done.
6. Clean up: nothing to clean up. Browsing the model catalog creates no resources.

## Exam tips

- Clue words such as "most expensive", "huge unlabeled data" or "done by model providers" point to pre-training.
- A company with no ML team should select an existing foundation model and adapt it, not pre-train its own.
- Fine-tuning uses labeled examples and can be done by the provider or by you.
- For adaptation questions, choose the cheapest option that meets the need: prompting, then RAG, then fine-tuning.
- Feedback leads back to adaptation and re-evaluation: the lifecycle is a loop.

## Key terms

- **Foundation model (FM)**: a large model pre-trained on broad data and adapted to many tasks.
- **Data curation**: filtering, cleaning and de-duplicating training data.
- **Pre-training**: the first, most costly training stage on huge, mostly unlabeled data.
- **Self-supervised learning**: learning from the data itself, for example by predicting the next token, without human labels.
- **Fine-tuning**: further training on labeled examples to teach a task, format or style.
- **RAG (retrieval-augmented generation)**: adding retrieved pieces of your own documents to the prompt.
- **Evaluation**: testing a model or application on examples like your real workload.
- **Feedback loop**: using results from real use to drive the next round of changes.
