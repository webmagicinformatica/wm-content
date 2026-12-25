# Lab: Fine-tune a small model with LoRA and evaluate it

**Goal.** Teach a small open model one narrow job, ticket triage for TrailMart, and find out honestly whether fine-tuning beat a good prompt. You load `Qwen/Qwen2.5-0.5B-Instruct` in Google Colab, generate a 300-example dataset, review 20 examples by hand, split it into training, validation and test sets, train a LoRA adapter for a short run, plot the training and validation loss, and compare three versions on the same held-out test set: the base model with a short prompt, the base model with a good prompt, and the tuned model.

**Where and cost.** A Google Colab notebook with a free GPU runtime, signed in with your own Google account (Kaggle notebooks with a GPU work the same way). No paid resources. Free GPU time is limited and not guaranteed; if no GPU is available, try again later. Time: about 60 minutes, of which training takes a few minutes on a T4 GPU.

**Before you start.**

- Sign in at colab.research.google.com with your Google account.
- Everything here is fictional: TrailMart customers, order ids and messages are made up by the generator.
- The notebook uses the Hugging Face libraries `transformers`, `peft` (LoRA) and `trl` (the supervised fine-tuning trainer). The cells were checked against the library releases current in December 2026 (data, formatting, model loading, evaluation and the first training steps). These libraries change often. If a cell fails with an unknown argument, check the error message and the current TRL documentation for the new name.

## 1. Open a notebook with a GPU

1. In Colab, choose **File > New notebook in Drive**. Rename it (click the title) to `trailmart-lora.ipynb`.
2. Choose **Runtime > Change runtime type**. **Hardware accelerator**: **T4 GPU**. Choose **Save**.
3. In the first cell, install the libraries and check the GPU. Run it with **Shift+Enter**:

```python
%pip install -q -U transformers peft trl datasets
import torch
print(torch.cuda.is_available(), torch.cuda.get_device_name(0) if torch.cuda.is_available() else "no GPU")
```

It prints `True Tesla T4`. If it prints `False`, check the runtime type again.

## 2. Build and review the dataset

1. In a new cell (**+ Code**), paste the generator and run it:

```python
import json, random

random.seed(42)
CATEGORIES = ["returns", "delivery", "product", "account", "other"]
ITEMS = ["Ridge 2 tent", "trail hiking boots", "camp stove", "rain jacket", "sleeping bag", "40 litre backpack",
         "trekking poles", "head torch"]
CITIES = ["Pune", "Kochi", "Jaipur", "Shillong", "Leh", "Mysuru", "Indore", "Guwahati"]
TEMPLATES = {
    "returns": [
        ("I want to return the {item} from order {oid}. It is unused.", "normal"),
        ("How many days do I have to send back a {item}?", "low"),
        ("The {item} in {oid} is the wrong size, how do I swap it?", "normal"),
        ("I sent back my {item} two weeks ago and still no refund for {oid}. This is not acceptable.", "high"),
    ],
    "delivery": [
        ("Where is my order {oid}? It has been {days} days.", "normal"),
        ("Do you deliver to {city}?", "low"),
        ("Order {oid} says delivered but nothing came. I need the {item} for a trek tomorrow.", "high"),
        ("How long does express delivery take to {city}?", "low"),
    ],
    "product": [
        ("Is the {item} good for heavy rain?", "low"),
        ("The {item} from {oid} broke on the first day. Very disappointed.", "high"),
        ("Does the {item} come with a warranty?", "low"),
        ("The zip on my {item} is stuck, order {oid}. What can I do?", "normal"),
    ],
    "account": [
        ("I can't log in, the reset password email never arrives.", "high"),
        ("How do I change the phone number on my account?", "low"),
        ("Please delete my account and my data.", "normal"),
        ("Someone else is using my account, I see order {oid} that I didn't place.", "high"),
    ],
    "other": [
        ("Do you have a shop in {city}?", "low"),
        ("Are you hiring for the {city} warehouse?", "low"),
        ("What is the weather like in {city} this week?", "low"),
        ("Can I buy a gift card for a friend?", "low"),
    ],
}


def make_example(category: str, templates: list) -> dict:
    template, priority = random.choice(templates)
    oid = f"TM-{random.randint(10000, 99999)}"
    message = template.format(item=random.choice(ITEMS), oid=oid, city=random.choice(CITIES),
                              days=random.randint(6, 15))
    label = {"category": category, "priority": priority,
             "order_id": oid if "{oid}" in template else None}
    return {"message": message, "label": label}


# Split BEFORE generating variations: the last template of each category is held out for the test set only,
# so the test checks new phrasings, not near-copies of training examples.
train_val = [make_example(CATEGORIES[i % 5], TEMPLATES[CATEGORIES[i % 5]][:3]) for i in range(270)]
test = [make_example(CATEGORIES[i % 5], TEMPLATES[CATEGORIES[i % 5]][3:]) for i in range(30)]
random.shuffle(train_val)
train, val = train_val[:240], train_val[240:]
print(len(train), len(val), len(test))
for ex in train[:20]:          # review these 20 by hand before training
    print(json.dumps(ex["label"]), "|", ex["message"])
```

It prints `240 30 30` (training, validation, test) and 20 training examples, each a label and a message.

The split happens **before** the variations are generated: each category has four message templates, and the fourth is held out, so the 30 test examples use phrasings the model never trains on. Splitting after generating would put near-copies of the same template in training and test, and the score would look better than it is.

The label is a reduced version of the `TicketTriage` model from the structured-output lab: `category`, `priority` and `order_id`, without `summary`. That keeps outputs short and easy to score exactly. Because `TicketTriage` forbids missing fields, the tuned model's output won't validate against it as is: add a summary step, or a smaller schema, if you put it behind `copilot.triage`.

2. **Review the 20 examples by hand.** For each, ask: would I give this message the same category, priority and order id? Write down any you disagree with. Common findings: "wrong size" could be returns or product; "the weather in Leh" is off-topic. If you disagree with a template's label, change it in `TEMPLATES` and run the cell again. A model can only learn the labels you give it.

3. Format the examples as chat conversations. The prompt is the system and user messages; the completion is the assistant's JSON. The trainer computes the loss only on the completion:

```python
from datasets import Dataset

SHORT_PROMPT = "Triage this TrailMart customer message. Reply with JSON only."


def to_chat(ex: dict) -> dict:
    return {
        "prompt": [{"role": "system", "content": SHORT_PROMPT}, {"role": "user", "content": ex["message"]}],
        "completion": [{"role": "assistant", "content": json.dumps(ex["label"])}],
    }


train_ds = Dataset.from_list([to_chat(e) for e in train])
val_ds = Dataset.from_list([to_chat(e) for e in val])
print(train_ds[0])
```

It prints the first example with its `prompt` and `completion`.

## 3. Load the model and measure the base model first

1. Load the model and tokenizer:

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL_ID = "Qwen/Qwen2.5-0.5B-Instruct"
tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
model = AutoModelForCausalLM.from_pretrained(MODEL_ID, dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
                                             device_map="auto")
print(model.device, sum(p.numel() for p in model.parameters()) / 1e6, "million parameters")
```

It prints `cuda:0` and about 494 million parameters. The download is about 1 GB.

2. Define the evaluation and run it on the base model with two prompts: the short prompt used for training, and a good prompt with clear rules and an example:

```python
GOOD_PROMPT = """You triage customer messages for TrailMart, an online outdoor-gear shop in India.
Reply with JSON only, with exactly these keys:
- "category": one of "returns", "delivery", "product", "account", "other"
- "priority": "high" if the customer is blocked or upset, "low" for general questions, otherwise "normal"
- "order_id": the order id exactly as written (TM- and 5 digits), or null if there is none
Example: {"category": "delivery", "priority": "normal", "order_id": "TM-12345"}"""


def predict(model, message: str, system: str) -> dict | None:
    messages = [{"role": "system", "content": system}, {"role": "user", "content": message}]
    inputs = tokenizer.apply_chat_template(messages, add_generation_prompt=True, return_tensors="pt",
                                           return_dict=True).to(model.device)
    with torch.no_grad():
        out = model.generate(**inputs, max_new_tokens=60, do_sample=False, pad_token_id=tokenizer.eos_token_id)
    text = tokenizer.decode(out[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True).strip()
    text = text.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return None


def evaluate(model, system: str, name: str) -> dict:
    valid = cat = prio = oid = 0
    for ex in test:
        pred = predict(model, ex["message"], system)
        if not isinstance(pred, dict):
            continue
        valid += 1
        cat += pred.get("category") == ex["label"]["category"]
        prio += pred.get("priority") == ex["label"]["priority"]
        oid += pred.get("order_id") == ex["label"]["order_id"]
    n = len(test)
    row = {"model": name, "valid_json": f"{valid}/{n}", "category": f"{cat / n:.0%}",
           "priority": f"{prio / n:.0%}", "order_id": f"{oid / n:.0%}"}
    print(row)
    return row


results = [evaluate(model, SHORT_PROMPT, "base, short prompt"), evaluate(model, GOOD_PROMPT, "base, good prompt")]
```

Each line prints one result: the model, how many answers were valid JSON, and the share of correct categories, priorities and order ids. In a short check, the base model with the short prompt often returned valid JSON with its own key names, so it scored almost nothing on category; the good prompt did clearly better. These are the numbers to beat. Measuring the prompted base model is the honest comparison: if a good prompt is nearly as good, you don't need fine-tuning.

## 4. Train a LoRA adapter

LoRA freezes the model's weights and trains small extra matrices (the adapter) inside each layer. Here that is under 2% of the parameters, so it fits in a free GPU and trains in minutes.

```python
from peft import LoraConfig
from trl import SFTConfig, SFTTrainer

peft_config = LoraConfig(r=16, lora_alpha=32, lora_dropout=0.05, target_modules="all-linear", task_type="CAUSAL_LM")
args = SFTConfig(
    output_dir="trailmart-triage-lora",
    num_train_epochs=2,
    per_device_train_batch_size=8,
    learning_rate=2e-4,
    logging_steps=5,
    eval_strategy="steps",
    eval_steps=10,
    save_strategy="no",
    max_length=256,
    bf16=False,                        # the T4 GPU has no bfloat16
    fp16=torch.cuda.is_available(),    # mixed precision on the GPU
    report_to="none",
)
trainer = SFTTrainer(model=model, args=args, train_dataset=train_ds, eval_dataset=val_ds,
                     processing_class=tokenizer, peft_config=peft_config)
trainer.model.print_trainable_parameters()
trainer.train()
```

The settings: `bf16=False` because the T4 has no bfloat16 support, and `fp16` mixed precision when a GPU is present; rank `r=16` and `lora_alpha=32` set the adapter's size and strength; `target_modules="all-linear"` adds the adapter to every linear layer; two epochs over 240 examples is 60 steps with a batch of 8; the validation loss is measured every 10 steps. The cell prints the trainable parameters (a few million, under 2%) and a table of training and validation loss while it trains.

## 5. Plot the loss

```python
import matplotlib.pyplot as plt

logs = trainer.state.log_history
train_pts = [(l["step"], l["loss"]) for l in logs if "loss" in l]
val_pts = [(l["step"], l["eval_loss"]) for l in logs if "eval_loss" in l]
plt.plot(*zip(*train_pts), label="training loss")
plt.plot(*zip(*val_pts), marker="o", label="validation loss")
plt.xlabel("step"); plt.ylabel("loss"); plt.legend(); plt.title("LoRA on ticket triage")
plt.savefig("loss.png", dpi=120)
plt.show()
```

How to read it:

- Both lines fall quickly and level off: the model learned the format and the labels.
- The validation loss rises while the training loss keeps falling: **overfitting**. Train for fewer steps or use more varied data.
- Neither falls much: the learning rate is too low or the data is inconsistent.

Right-click the plot and save it, or find `loss.png` in the **Files** panel on the left.

## 6. Evaluate the tuned model and write the results table

```python
trainer.save_model("trailmart-triage-lora")      # saves only the adapter, a few megabytes
tuned = trainer.model
tuned.eval()
results.append(evaluate(tuned, SHORT_PROMPT, "tuned (LoRA), short prompt"))

print("| Model | Valid JSON | Category | Priority | Order id |")
print("|---|---|---|---|---|")
for r in results:
    print(f"| {r['model']} | {r['valid_json']} | {r['category']} | {r['priority']} | {r['order_id']} |")
```

It saves the adapter to `trailmart-triage-lora/` (a few megabytes, not a full model) and prints the results table, for example:

| Model | Valid JSON | Category | Priority | Order id |
|---|---|---|---|---|
| base, short prompt | ... | ... | ... | ... |
| base, good prompt | ... | ... | ... | ... |
| tuned (LoRA), short prompt | ... | ... | ... | ... |

Copy the table into a text cell (**+ Text**) under the heading **Results**, and add three sentences: which version won, by how much, and whether the gain is worth maintaining a fine-tuned model. Keep in mind that even the held-out test templates were written by the same generator, so the tuned model's score is still optimistic: real customer messages are messier. Test on a few messages you write yourself before you trust it.

## 7. Keep the adapter

To download the adapter, run:

```python
import shutil
from google.colab import files

shutil.make_archive("trailmart-triage-lora", "zip", "trailmart-triage-lora")
files.download("trailmart-triage-lora.zip")
```

To use it later, load the base model and the adapter with `PeftModel.from_pretrained(base_model, "trailmart-triage-lora")`, or merge it into the model with `merge_and_unload()` before converting it for Ollama.

## Check your work

- You have a trained adapter (`trailmart-triage-lora/`), a loss plot with training and validation loss, and a results table comparing the base model, the base model with a good prompt and the tuned model on the same 30 held-out test examples.
- The notebook explains which version you would ship, and why.

## Clean up

Choose **Runtime > Disconnect and delete runtime**, so the GPU is released and the files in the runtime are deleted. Download the adapter first if you want to keep it. The notebook itself stays in your Google Drive.
