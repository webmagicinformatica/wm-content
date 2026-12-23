# Lab: Try prompting techniques in Google AI Studio

**Goal:** run the same small business task with zero-shot and few-shot prompts, add a role, chain two prompts, and test chain-of-thought on a pricing question, then record which technique helped most for each task.

**Where and cost:** Google AI Studio at aistudio.google.com in your browser, signed in with a personal Google account. Free within its free limits; no Google Cloud project is needed. About 25 minutes. Free access depends on your country and changes over time.

**Before you start:**

- Open a note or a Google Doc to record results.
- All data in this lab is made up. Don't replace it with real customer reviews.
- In AI Studio, start a new chat prompt and choose any Gemini model in the run settings panel. Keep the same model for the whole lab so that only the prompt changes. The layout changes often; look for the nearest match to each control.

## Zero-shot classification

1. Paste and run:

   ```text
   Classify each review as positive, negative or mixed.

   1. The kettle boils fast and looks great on the counter.
   2. Arrived late and the box was crushed, but the kettle works fine.
   3. Stopped working after a week. Very disappointed.
   4. Lovely design, though the lid is stiff to open.
   5. Best kitchen purchase this year, and delivery was quick.
   ```

2. Note the format of the answer (a list, a table, sentences) and the labels. Run it a second time and see whether the format changes.

## Few-shot with a required format

1. Start a new prompt and run:

   ```text
   Classify each review as positive, negative or mixed. Answer in exactly the format of the examples: one line per review, number, label, then a reason of no more than six words.

   Examples:
   A. "Great sound, easy to set up." -> A | positive | works well, easy setup
   B. "Good speaker, but the battery dies quickly." -> B | mixed | good sound, weak battery

   Reviews:
   1. The kettle boils fast and looks great on the counter.
   2. Arrived late and the box was crushed, but the kettle works fine.
   3. Stopped working after a week. Very disappointed.
   4. Lovely design, though the lid is stiff to open.
   5. Best kitchen purchase this year, and delivery was quick.
   ```

2. Run it twice. Compare with the zero-shot answers: the format should now match the examples each time. A likely result is 1 positive, 2 mixed, 3 negative, 4 mixed, 5 positive.
3. In your note, write which version gave more consistent output.

## Add a role

1. In the same chat, send:

   ```text
   You are a customer insights analyst reporting to the head of product. Based on these five reviews, give one recommendation for the product team in no more than three sentences.
   ```

2. Note the change in tone and focus compared with the earlier answers. A role usually makes the answer more businesslike and focused on the analyst's concerns, such as trends and priorities.

## Chain two prompts

1. Start a new prompt. Step 1:

   ```text
   From the five reviews below, extract every complaint as a short bullet list. Do not include praise.

   [paste the five reviews]
   ```

2. Check the list. It should include late delivery, a crushed box, the kettle stopping after a week and a stiff lid.
3. Step 2, in the same chat:

   ```text
   Using only the complaint list above, write an action plan with one action per complaint, an owner team (delivery, packaging, quality or design) and a priority (high, medium or low). Use a table.
   ```

4. Note that you could check step 1 before step 2 used it. That is the benefit of chaining.

## Chain-of-thought on a pricing question

1. Start a new prompt and run:

   ```text
   A café sells coffee at 3.50 each. With a loyalty card, every 6th coffee is free. A customer buys 14 coffees in one order and also has a voucher for 10% off the amount paid. How much does the customer pay? Answer with a number only.
   ```

2. Note the answer.
3. Start another new prompt and run the same question, but replace the last sentence with: `Think step by step, show your working, then give the final answer.`
4. Check the working: 14 coffees include 2 free ones (the 6th and the 12th), so 12 are paid; 12 × 3.50 = 42.00; 10% off gives **37.80**.
5. Record whether the number-only answer was right. Many current models reason internally and may get it right either way; the visible steps still make a mistake easier to spot.

## Record what worked

In your note, make a small table: task, technique, what changed, and which technique helped most. For example: classification and few-shot (consistent format); recommendation and role (tone and focus); action plan and chaining (checkable steps); pricing and chain-of-thought (visible, checkable reasoning).

## Check your work

You have zero-shot and few-shot classifications, a role-based recommendation, a two-step chain and a chain-of-thought comparison, with notes on what worked.

## Clean up

Nothing to delete. AI Studio saves prompts in your Google Drive; delete the saved prompts there if you don't want them.
