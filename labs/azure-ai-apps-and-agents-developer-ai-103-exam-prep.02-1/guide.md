# Lab: Compare models in the Foundry playground and read their model cards

**Goal:** compare a general chat model with a small model on the same prompts, read their model cards, and decide which deployment suits which workload, using evidence instead of guesses.

**Where and cost:** your own Azure subscription, in the Microsoft Foundry portal (https://ai.azure.com) in your browser. About 20 minutes. You pay only for the tokens of a few test prompts (well under a cent each). The small model's deployment costs nothing while idle, and you delete it at the end.

**Before you start:** continue in the `ai103-project` project from the lab that set up your environment, with your `gpt-5.4-mini` deployment. Open a text file or a sheet of paper for a small results table.

## 1. Read two model cards

1. Open your project and select **Discover** > **Models** (or **Catalog**). Set the **Inference tasks** filter to **Chat completion**.
2. Open the card for `gpt-5.4-mini`. Note:
   - the context window (input and output token limits);
   - the inputs it accepts (text, image);
   - the deployment types it offers (for example Global Standard, Data Zone Standard);
   - where it says whether it is a reasoning model.
3. Go back and find one small model available in your region: try searching `phi` or `nano`. Open its card and note the same four facts. If no small model can deploy in your region, pick any other chat model from the list; the method is the same.

## 2. Deploy the small model

1. On the small model's card, select **Deploy**.
2. Keep **Global Standard** (or the default deployment type offered) and the default capacity. Select **Deploy**.
3. Wait until the deployment shows as succeeded. Note its deployment name.

## 3. Run the same prompts on both models

1. Select **Build** > **Models**, open `gpt-5.4-mini` and open it in the playground. If the playground offers **Compare**, use it and add the small model as the second deployment; otherwise open a second browser tab with the small model's playground.
2. In both, set the **Instructions** to:

   ```text
   You are a support assistant for a bike shop. Answer in at most three sentences.
   ```

3. Send these three prompts to both models, starting a **New chat** before each one:
   1. `What are your opening hours on Sunday?`
   2. `My gears skip when I pedal hard uphill. What should I check, step by step?`
   3. `Return only JSON with fields issue and next_step for: my front brake squeaks.`
4. For each answer, record in your table:

   | Prompt | Model | Good enough? (yes/partly/no) | Latency (as shown or your estimate) | Tokens (if shown) |
   |---|---|---|---|---|

   Most playgrounds show token counts and response time under each answer or in a details panel. If not, estimate the time.

What to expect: both models handle the opening-hours question (each should say it doesn't know the shop's real hours, or give a placeholder). The troubleshooting prompt usually shows the biggest quality gap. Both should return JSON for the third prompt, though plain prompting doesn't guarantee valid JSON: structured outputs, covered later, does.

## 4. Decide

Write two lines:

- **High-volume FAQ bot:** which deployment, and why (think cost per token, latency and whether quality was good enough).
- **Troubleshooting assistant:** which deployment, and why.

A typical result: the small model for FAQs (fast, cheap, good enough) and `gpt-5.4-mini` for troubleshooting (better multi-step answers). Your own results are what count: this is how you should make model choices at work and on exam scenarios.

## Check your work

You're done when your table shows both models' answers, latency and tokens (or estimates) for the three prompts, and you have written a model choice with a reason for each workload.

## Clean up

1. Select **Build** > **Models**, select the small model's deployment and select **Delete**. Confirm.
2. Keep `gpt-5.4-mini` and `text-embedding-3-small`: later labs use them.
