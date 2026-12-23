# Lab: Compare Nova models and inference settings in the Workbench

**Goal:** Run the same customer email through a small and a larger Amazon Nova model, change the inference settings, and write a short note on which model and settings you would use for each task.

**Where and cost:** Your own AWS account, in the Amazon Bedrock console in your browser, Region US East (N. Virginia) us-east-1. About 15 minutes. All the runs together cost well under one US cent.

## Before you start

- You finished the first lab: you are signed in as your admin user, not root, and the Region is us-east-1.
- Open a text file or notes app for your results. You will fill in a small table.

## Step 1: Open the Workbench and set up a comparison

1. Open **Amazon Bedrock** and choose **Workbench** in the left menu (older accounts show **Playgrounds > Chat**).
2. Select **Nova Micro** as the model.
3. If the Workbench offers **Compare** (or a **+** button to add a second model side by side), turn it on and select **Nova 2 Lite** as the second model. If it doesn't, you will run each prompt twice, once per model.
4. Leave the settings at their defaults for now.

## Step 2: Summarise and reply with both models

1. Paste this prompt and send it:

   ```text
   Summarise this customer email in two sentences, then draft a polite reply of no more than 80 words.

   Email: "Hi, I ordered the Ridgeway Trail 30 backpack (order RG-1042) on 2 December. It arrived yesterday but the left shoulder strap buckle is cracked. I need it for a trip on the 28th. Can you send a replacement quickly, or should I return it? Thanks, Priya"
   ```

2. For each model, find the run metrics and note the **input tokens**, **output tokens** and **latency**.
3. Judge each answer: does the summary catch the deadline and the order number? Does the reply offer a next step? Mark each one "good enough" or "not good enough".

| Model | Input tokens | Output tokens | Latency | Good enough? |
| --- | --- | --- | --- | --- |
| Nova Micro | | | | |
| Nova 2 Lite | | | | |

## Step 3: Change temperature and max tokens

1. Keep **Nova 2 Lite** selected (turn off compare mode if it is on).
2. Open the configuration panel and set **Temperature** to `0.1`. Send the same prompt twice. The two replies should be almost identical.
3. Set **Temperature** to `0.9` and send it twice more. The wording should vary more between runs.
4. Set **Maximum length** (or **Max tokens**) to `50` and send the prompt again. The reply stops mid-sentence, and the run details show the stop reason as `max_tokens` (or "length").
5. Set the maximum back to its default.

## Step 4: Try reasoning on a calculation

1. With **Nova 2 Lite** selected, send:

   ```text
   A customer bought boots for 140 dollars and socks for 18 dollars, and used a 10 percent discount code on the whole order. They return the socks. Our policy refunds the price paid after the discount. How much do we refund, and what did they pay in total for what they kept?
   ```

2. Note the answer and the output tokens. The right answers are a 16.20 dollar refund and 126 dollars paid for the boots.
3. If the configuration panel has a **Reasoning** setting (sometimes called **Extended thinking** or a reasoning effort level), turn it on, choose a low or medium level, and send the same prompt.
4. Compare the two runs: is the answer correct both times? How many more output tokens did reasoning use, and how much longer did it take? If your Workbench has no reasoning setting, note that and move on.

## Step 5: Write your model choice note

Write three lines, one per task, naming the model and settings and the reason. For example:

```text
Summaries: Nova Micro, temperature 0.2 — good enough, fastest and cheapest.
Replies: Nova 2 Lite, temperature 0.3, max tokens 300 — better tone, still cheap.
Calculations: Nova 2 Lite with reasoning on — slower, but the numbers must be right.
```

Your choices may differ. What matters is that each one is backed by the tokens, latency and quality you measured.

## Check your work

- Your table has tokens, latency and a quality judgement for both models.
- You saw a reply cut off at 50 tokens with the `max_tokens` stop reason.
- You have a three-line model choice note covering summaries, replies and calculations.

## Clean up

Nothing to delete: Workbench runs keep no resources, and these runs cost well under one US cent. Keep your note; the cost section near the end of the course comes back to these choices.
