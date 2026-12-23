# Lab: Create, summarize, discover and automate in the Gemini app

**Goal:** try each of the four things gen AI does for a business (create, summarize, discover and automate) on small, safe examples, and note where a person would still need to check the result.

**Where and cost:** your browser, signed in to the Gemini app at gemini.google.com with a personal Google account. Free. About 20 minutes. Availability depends on your country and age.

**Before you start:**

- Use a personal Google account, not a work account.
- Use only made-up or public material. Never paste customer details, internal reports or anything about a real person.
- Open a note to record your results: a blank Google Doc, a text file or a page in your study notebook.

The Gemini app changes often. If a button has moved, look for the control that does the same job.

## Start a new chat

1. Go to gemini.google.com and sign in.
2. Select **New chat** (usually at the top of the side menu, or a pencil icon).

## Create: three product descriptions

1. Send this prompt:

   ```text
   Our made-up company, AquaLoop, sells a reusable 750 ml steel water bottle that keeps drinks cold for 24 hours and has a leak-proof lid. Write three product descriptions of about 60 words each: one for busy office workers, one for parents buying for school children, and one for hikers. Use a different tone for each.
   ```

2. Read the three descriptions. Check that each fits its audience and that no description invents a feature you did not give, such as a warranty or a price.
3. In your note, write: `Create: three descriptions. Human check: facts, claims and brand tone before publishing.`

## Summarize: a public press release

1. In another tab, open the newsroom or press page of a large public company and choose a recent press release. Copy its text (public material only).
2. Back in Gemini, send:

   ```text
   Summarise the press release below for a busy executive in five bullet points. Then list three risks or open questions it raises for a competitor.

   [paste the press release here]
   ```

3. Compare two or three bullets with the original text. Check that numbers and names match exactly.
4. Note any risk that is a guess rather than something in the text.

## Discover: a question that needs current information

1. Ask a question that depends on recent public information, for example:

   ```text
   What are the latest announcements about Google Cloud's generative AI products this month? Show your sources.
   ```

2. Look at how Gemini answers. It may show source links under or within the answer, or a **Sources** or **Double-check** option that compares the answer with Google Search results. It may also say it cannot give current information.
3. Open one source and check that it supports the sentence it is attached to.
4. In your note, record whether sources were shown and whether the one you opened matched.

## Automate: classify ten customer messages

1. Send this prompt with ten made-up messages:

   ```text
   Classify each customer message below as billing, delivery or product. Return a table with three columns: message number, category, and a five-word reason.

   1. I was charged twice for my last order.
   2. My parcel says delivered but it is not here.
   3. The lid on my bottle leaks when it is upside down.
   4. Can I get an invoice with my company name on it?
   5. The courier left my order in the rain.
   6. The bottle colour is different from the photo.
   7. Why did my subscription price go up this month?
   8. My order has been stuck in transit for a week.
   9. The handle broke after two days of use.
   10. I need a refund for an item I returned last week.
   ```

2. Check the table. Messages 1, 4, 7 and 10 should be billing; 2, 5 and 8 delivery; 3, 6 and 9 product. Message 10 could reasonably be read two ways; see how Gemini handled it.
3. If a row is wrong or the table format is off, reply with a one-line correction and see how it adjusts.

## Write your notes

In your note, write one line per task: which of the four categories it was, and where a human would still need to check the result. For example:

| Task | Category | Where a human checks |
|---|---|---|
| Three product descriptions | Create | Facts, claims and tone before publishing |
| Press release summary | Summarize | Numbers and names against the original |
| Current announcements | Discover | Open the sources; check dates |
| Message classification | Automate | Spot-check rows; handle unclear messages |

## Check your work

You have four outputs (the three descriptions, the five-bullet summary with three risks, the sourced answer, and the classification table) and a note naming the category and the human check for each task.

## Clean up

Nothing to delete. You can delete the chat from your Gemini activity if you don't want to keep it: open the chat's menu in the side panel and choose **Delete**.
