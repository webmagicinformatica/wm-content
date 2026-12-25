# Fine-tuning with LoRA: training and evaluating the result

You have 300 clean triage examples split into train, validation and test sets. Now you train an adapter on a free notebook GPU, watch two lines on a chart, and answer the only question that matters: is the tuned model better than the base model with a good prompt?

## Tools

- **Hugging Face Transformers** loads models; **PEFT** adds LoRA adapters; **TRL** provides `SFTTrainer` for supervised fine-tuning on chat-format data.
- **Unsloth** wraps the same ideas with faster kernels and lower memory use on small GPUs, and has ready-made notebooks.
- A **free Colab or Kaggle GPU** is enough to tune a model of 0.5 to 1.5 billion parameters on a few hundred examples in minutes. Free GPU time is limited and not guaranteed; check the current terms.

## Key settings

| Setting | What it does | Where to start |
|---|---|---|
| Learning rate | How big each update step is | The tool's default for LoRA |
| Epochs | How many passes over the training set | 1 to 3 for a small set |
| LoRA rank (`r`) | Size of the adapter, so how much it can learn | The default (often 8 or 16) |
| Batch size | Examples per step; limited by GPU memory | As large as fits, with gradient accumulation if needed |
| Max sequence length | Longest example in tokens; longer uses more memory | Just above your longest example |

Start with defaults, change **one setting at a time**, and judge every change on the **validation** set, never the test set.

## Reading the curves

During training, log the loss (how wrong the model's predictions are) on the training set and, every so often, on the validation set.

- **Both falling**: the model is learning patterns that generalise.
- **Training loss keeps falling while validation loss flattens, then rises**: **overfitting**. The model is memorising the training examples. Stop earlier, use fewer epochs, a smaller rank, or more varied data. Keep the checkpoint with the lowest validation loss.
- **Neither moves much**: the learning rate may be too low, or the data may not contain a learnable pattern.

Loss is a guide, not the goal. The decision comes from task metrics on the test set.

## Evaluate against a prompted baseline

Run the **same held-out test set** through three systems:

| System | What it shows |
|---|---|
| Base model, plain prompt | The starting point |
| Base model, **good prompt** (instructions, schema, a few examples) | What prompting alone achieves |
| Tuned model | What fine-tuning adds |

Measure what matters for the task: accuracy per field (category, priority, order id), the share of **valid JSON**, latency and tokens. **Fine-tuning is only worth it if it beats the base model with a good prompt** by enough to justify training, hosting and maintaining it. Often a good prompt closes most of the gap; sometimes the small tuned model wins clearly, especially on format consistency.

## Check for regressions

A model tuned hard on one task can get worse at others. Run a few **general behaviour** checks (does it still follow ordinary instructions, still answer politely) and your **safety** cases (refusals, injection attempts) before and after. Make them part of the evaluation, not an afterthought.

## Export and keep records

- **Save the adapter** (small) and load it on the base model, or **merge** it into the base weights to get one standalone model.
- To run it in Ollama, **convert to GGUF** (llama.cpp's conversion script or Unsloth's GGUF export), optionally quantise, then create it with a Modelfile whose `FROM` points at the GGUF file.
- **Record versions**: the exact base model and revision, the dataset version (a hash of the files), the settings, and the test results. Without these you can't reproduce or explain the model later.

## Worked example

```python
from trl import SFTConfig, SFTTrainer
from peft import LoraConfig

trainer = SFTTrainer(
    model="Qwen/Qwen2.5-0.5B-Instruct",
    train_dataset=train_ds,
    eval_dataset=val_ds,
    peft_config=LoraConfig(r=16, lora_alpha=32, target_modules="all-linear", task_type="CAUSAL_LM"),
    args=SFTConfig(output_dir="triage-lora", num_train_epochs=2, learning_rate=2e-4,
                   per_device_train_batch_size=8, eval_strategy="steps", eval_steps=20,
                   logging_steps=10, report_to="none",
                   bf16=False, fp16=True),   # a T4 GPU has no bfloat16; fp16 mixed precision instead
)
trainer.train()
trainer.save_model("triage-lora")
```

`trainer.state.log_history` then holds the training and validation losses to plot.

## Try it

1. Open a notebook with a free GPU runtime and install `trl`, `peft` and `datasets`.
2. Train the example above on a small chat-format dataset for one epoch.
3. Plot `loss` and `eval_loss` from the log history.
4. Clean up: disconnect and delete the runtime; download the adapter first if you want it.

## Common mistakes

- Comparing the tuned model only with the base model and a weak prompt.
- Choosing settings by looking at test results.
- Training many epochs on a small set and ignoring a rising validation loss.
- Shipping a model with no record of its base version or data version.

## Key terms

- **SFT**: supervised fine-tuning on example inputs and outputs.
- **Loss**: a number measuring how wrong predictions are; lower is better.
- **Overfitting**: memorising training data instead of learning general patterns.
- **Merge**: folding adapter weights into the base model.
