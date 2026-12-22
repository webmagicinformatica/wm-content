# Fine-tuning methods and data: instruction tuning, domain adaptation, transfer learning and RLHF

Your help-desk team has hundreds of good ticket replies. They are short and polite, and they always end with a next step. You want a model that writes exactly like that, every time. A careful prompt gets you close, but not all the way. Fine-tuning teaches a model by example, and the result is only as good as those examples.

## What fine-tuning is and why the data matters

Fine-tuning starts from a **foundation model** that is already pre-trained. It already knows language and a lot about the world. You then train it a little further on a smaller set of your own examples. Each example shows an input and the output you want.

From those examples, the model learns a **task**, a **format** or a **style**. Fine-tuning changes the model itself. A prompt only guides one request.

Because the model copies what it sees, the quality of your data decides the quality of the result. Errors and gaps in the data become errors and gaps in the model.

Fine-tuning suits behaviour: a task, an output format, a tone or the way a field talks. For current facts that change often, retrieval-augmented generation (RAG) is usually the better fit, because you update documents instead of retraining.

## The main fine-tuning methods

**Instruction tuning.** You give the model pairs of prompts and ideal responses, so it learns to follow instructions the way you want. This is how a general model becomes a helpful assistant, and how your help-desk model would learn your reply format.

**Transfer learning.** The model reuses what it learned on broad data for a new, narrower task. Fine-tuning a foundation model is a form of transfer learning. Because the model starts with broad knowledge, you need far fewer examples than you would to train a model from zero.

**Domain adaptation.** This applies transfer learning to a specific field, such as law, medicine or finance, where the words and the rules are different. Two common routes, often used together:

- **Continued pre-training** on lots of unlabeled domain text teaches the domain's vocabulary.
- **Fine-tuning** on labeled domain examples then teaches the task.

| Method | Data it uses | What it teaches |
|---|---|---|
| Instruction tuning | Labeled prompt and response pairs | Following instructions, a task or format |
| Transfer learning | A pre-trained model plus a smaller task dataset | A new task, using existing knowledge |
| Continued pre-training | Unlabeled domain text | A domain's language |
| RLHF | Answers ranked by people | Which answers people prefer |

## Reinforcement learning from human feedback (RLHF)

Some qualities are hard to write down as one ideal answer, such as being helpful, honest and safe. RLHF handles these in three steps:

1. The model writes two or more answers to the same prompt. People compare them and rank which one is better.
2. Those rankings train a separate **reward model**, which learns to score answers the way people would.
3. Reinforcement learning adjusts the main model to produce answers with higher scores. Over time, the model aligns with human preferences.

Don't mix it up with instruction tuning. In instruction tuning, people write the ideal answers, and the model sees what a good answer looks like. In RLHF, people judge answers the model wrote, and the model learns which answer people prefer.

## Preparing good fine-tuning data

| Quality | What it means | Without it |
|---|---|---|
| Curation | Remove duplicates, broken records, off-topic examples and replies you would not want copied | The model learns bad habits |
| Governance | You are allowed to use the data, personal information you don't need is removed, and you record where each example came from | Legal and privacy risk |
| Size | Enough examples of every case the model must handle; quality matters more than volume | Rare cases go wrong |
| Labels | Accurate, consistent ideal answers | The model learns confusion |
| Representativeness | Covers all the users, languages and situations the model will meet, in balance | Some groups get worse answers |

The last row is a responsible AI issue as well as a quality one. A dataset that leaves out a group of users produces a model that serves them worse, even when overall scores look good.

## Worked example: a small JSON Lines dataset

Fine-tuning data is often stored as **JSON Lines** (a `.jsonl` file): one complete JSON object per line, with no commas between lines.

```json
{"prompt": "Ticket: I forgot my password.", "completion": "Reset it on the self-service portal. Next step: sign in again."}
{"prompt": "Ticket: The VPN will not connect.", "completion": "Restart the VPN client. Next step: raise a ticket if it still fails."}
{"prompt": "Ticket: I need a new laptop.", "completion": "Submit a laptop request form. Next step: your manager approves it."}
```

- `prompt` is the input the model will see; `completion` is the ideal answer.
- Every completion follows one pattern: a short fix, then a next step. That consistency is what the model will learn.

The exact field names depend on the model. Some models on Amazon Bedrock use `prompt` and `completion`; others use a conversation format with a list of messages. In Amazon Bedrock you store the training file in an Amazon S3 bucket and run a model customisation job; you can also fine-tune in Amazon SageMaker AI. Supported models and formats change, so check the current documentation for your model.

## Try it

This runs on your own computer and creates no AWS resources.

1. In a text editor, create `train.jsonl` and paste the three lines from the worked example.
2. If you have Python 3, check that every line is valid JSON:

```bash
python3 -c "import json; [json.loads(line) for line in open('train.jsonl') if line.strip()]; print('ok')"
```

   You should see `ok`.
3. Delete one double quote from any line, save and run the command again. The output ends with a `JSONDecodeError` message. Put the quote back.
4. Check the three examples against the five qualities in the table. Write down one case a real help desk needs that is missing, such as a ticket in another language.
5. Clean up: delete `train.jsonl`.

## Exam tips

- "Prompt and response pairs" or "teach the model to follow instructions" points to **instruction tuning**. "Unlabeled domain text" points to **continued pre-training**.
- "People rank or compare answers" points to **RLHF**, which aligns a model with human preferences such as helpfulness and safety.
- A model that works worse for one group of users usually means the data was not **representative** or balanced.
- Fine-tuning changes behaviour; for facts that change often, expect RAG to be the better answer.
- You are not expected to run training jobs, only to choose the method and describe good data.

## Key terms

- **Instruction tuning**: fine-tuning on prompt and ideal response pairs.
- **Transfer learning**: reusing a model's existing knowledge for a new task.
- **Domain adaptation**: fitting a model to one field's language and rules.
- **RLHF**: training with human rankings through a reward model.
- **Reward model**: a model that scores answers the way people would.
- **JSON Lines**: a file with one JSON object per line.
