# Lab: Write a one-page gen AI business case

**Goal:** turn your use case into a one-page business case: the problem with a baseline, a justified solution choice on Google Cloud, four metrics, a first-year ROI estimate and a rollout plan, then stress-test it with the Gemini app.

**Where and cost:** a document or spreadsheet of your choice (Google Docs or Sheets work well), plus the Gemini app at gemini.google.com to help draft. Free with a personal Google account. About 30 minutes.

**Before you start:**

- Continue in your `Gen AI business case` document from the data readiness lab. If you skipped it, create a new document and use the example use case: an assistant that answers customer questions about orders and returns for the made-up shop Asha's Garden Supplies.
- All numbers in the examples below are made up and illustrative. If you use your own work, use rounded or invented figures; don't paste confidential numbers into a personal account.

## 1. Problem and baseline

1. Add a heading `2. Business case`, then a subheading `Problem`.
2. Write two sentences: what is wrong today, and what it costs. Include today's **baseline** numbers.

   Example: `Our support team answers about 2,000 order and returns emails a month, at about 6 minutes each (about 200 hours a month). Customers wait about 2 days for a reply, and satisfaction (CSAT) is 3.8 out of 5.`

## 2. Solution choice

1. Add a subheading `Solution`.
2. Copy this checklist into the document and rate each line low, medium or high for your case:
   - Needs: scale, customisation, user interaction, privacy, latency, connectivity
   - Resources: people (skills), money, time
3. Choose **buy**, **configure** or **build**, name the Google Cloud offering, and give two reasons that refer to your ratings.

   Example: `Configure: a conversational agent built in CX Agent Studio, grounded in our returns policy with Agent Search and connected to order status, handing complex cases to a person. Reasons: we have no developers (people: low) but need answers from our own data (customisation: medium).`

4. Add one line on what you rejected and why, for example: `Build on Agent Platform rejected: needs a development team we don't have.`

## 3. Four metrics

1. Add a table with the columns `Metric`, `Family`, `Baseline`, `Target`, `Owner`.
2. Choose four metrics from at least three families (efficiency, quality, growth, adoption). Example:

   | Metric | Family | Baseline | Target (6 months) | Owner |
   |---|---|---|---|---|
   | Agent time per month on order and returns emails | Efficiency | 200 hours | 120 hours | Support lead |
   | First reply time | Efficiency | 2 days | Same day | Support lead |
   | CSAT | Quality | 3.8 / 5 | 4.2 / 5 | Customer experience manager |
   | Share of questions answered without a person | Adoption | 0% | 40% | Operations manager |

3. Check that each metric has a named owner role, not "the team".

## 4. First-year ROI

1. Add a subheading `ROI`, then list your assumptions for **value** and **costs**. Include all four cost types: licences, usage, people and change (training).

   Example (illustrative units): value = 80 hours saved a month × 12 months × 25 units an hour = **24,000**. Costs: licences 0 (usage-based pricing) + usage 4,000 + set-up by a partner 8,000 + support team time 3,000 + training 1,000 = **16,000**.

2. Write the formula with your numbers: `ROI = (value − cost) ÷ cost`. Example: (24,000 − 16,000) ÷ 16,000 = 0.5, or **50%**.
3. Add one sentence naming the assumption you are least sure of, for example the hours saved.

## 5. Rollout plan

1. Add a subheading `Rollout`, with four short lines:
   - **Pilot group**: who goes first, for how long. Example: `Returns questions only, web chat only, for 8 weeks.`
   - **Training**: who is trained, on what. Example: `Support team: reviewing hand-offs and reporting wrong answers.`
   - **Feedback loop**: how problems reach the owner. Example: `Weekly review of low-rated answers; prompt and documents updated.`
   - **Go or stop checkpoint**: when and against what. Example: `At week 8: go if 30% of questions are answered without a person and CSAT has not fallen; otherwise adjust or stop.`

## 6. Ask for a sceptical review

1. Open gemini.google.com and start a new chat.
2. Copy your business case section (made-up or rounded numbers only) and send:

   ```text
   Act as a sceptical finance director. Critique this one-page gen AI business case. List the three weakest points, especially in the baseline, the ROI assumptions and the costs, and say what evidence would convince you.

   [paste your business case here]
   ```

3. Pick the one weak point you agree with most and improve it in your document, for example by adding a missing cost or making a target more realistic.
4. Add a line at the end: `Improved after review: <what you changed>.`

## Check your work

Your one-page business case has a problem with a baseline, a justified solution choice, four metrics with targets and owners, an ROI estimate and a rollout plan.

## Clean up

Nothing to delete. Keep the page: the responsible AI lab adds a risk register to it. Delete the Gemini chat from your activity if you don't want to keep it.
