# Lab: Build a Gemini skill and a policy notebook for a team task

**Goal:** build a Gemini skill that turns meeting transcripts into action items, build a Gemini Notebook that answers policy questions from public sources with citations, and decide which tool fits which team need.

**Where and cost:** your browser, signed in with a personal Google account. The Gemini app (gemini.google.com) and Gemini Notebook are free to use with a personal account. About 25 minutes. Features vary by country, age and plan.

**Before you start:**

- Use a personal Google account. Skills are for people aged 18 or over, and they may not be turned on yet for work and school accounts.
- A **skill** is a set of saved instructions you reuse. Skills replaced **Gems** in the Gemini app in December 2026. The exam guide may still say Gems: the idea is the same.
- Use only made-up or public material. The transcript below is invented; the policies must be public web pages.
- Find two or three public policy pages from one company, such as a large retailer's **returns policy**, **delivery policy** and **warranty** pages. Copy their web addresses.

Menus change. If a button has moved, look for the control that does the same job, or check the Gemini app and Gemini Notebook help pages.

## Create the skill

1. Go to gemini.google.com and open the side menu.
2. Select **Customize** (choose **More** first if you don't see it), then **Skills**.
3. Select **Create**, then **Create manually**.
4. **Name**: `meeting-notes-to-action-items` (lowercase with hyphens). **Description**: `Turns rough meeting notes or transcripts into action items for a team.`
5. **Instructions**: paste:

   ```text
   You turn rough meeting notes or transcripts into clear action items for a busy team.
   Output exactly these sections:
   1. Summary: two sentences.
   2. Decisions: a bulleted list.
   3. Action items: a table with the columns Action, Owner, Due date. Write "Not stated" when the notes do not say.
   4. Open questions: a bulleted list.
   Tone: neutral and brief. Do not invent owners, dates or decisions that are not in the notes.
   ```

6. Select **Create**. The skill now appears on your Skills page.

## Test and refine the skill

1. Start a new chat, type `/`, pick `meeting-notes-to-action-items`, then paste this made-up transcript and send it:

   ```text
   Priya: Thanks for joining. The spring catalogue goes to print on 14 March.
   Tom: The product photos are late. I can have them by Friday.
   Priya: OK, Tom owns photos, Friday. Lena, can you check prices against the new supplier list?
   Lena: Yes, by Wednesday. We still don't know if the blue planter is discontinued.
   Priya: Let's drop it from the catalogue unless the supplier confirms by Monday. Tom, ask them.
   Tom: Will do.
   ```

2. Check the output: three action items (Tom for photos by Friday, Lena for prices by Wednesday, Tom to ask the supplier by Monday), one decision (drop the blue planter unless confirmed), and the planter as an open question until Monday.
3. Find one thing to improve, for example dates written inconsistently or a missing priority column.
4. On the Skills page, open the skill and add one line to **Instructions**, for example: `Write dates as day and month, and add a Priority column: high, medium or low.` Save.
5. Run the same transcript again in a new chat and compare. Note what changed.

## Build the policy notebook

1. Go to notebook.google.com (formerly notebooklm.google.com) and select **Create new**.
2. Rename the notebook `Returns and delivery policy Q&A`.
3. In the **Sources** panel, select **Add**, choose **Website**, and paste the first policy page address. Select **Insert**.
4. Add the second, and the third if you have one.
5. Wait until each source shows a title, then select each one to check its text was imported.

## Ask three policy questions

1. Ask a question the sources answer, for example: `How many days do customers have to return an item, and what condition must it be in?` Open one citation to check the passage.
2. Ask a question that needs two sources, for example: `If an item arrives damaged, what should the customer do, and who pays for delivery of the replacement?`
3. Ask a question the sources cannot answer, for example: `What is this company's policy on employee travel expenses?`
4. Note how the notebook handles the third question. A well-grounded answer says the sources don't cover it, rather than guessing. If it gives an answer anyway, check whether any citation supports it.

## Compare the two tools

In a note (a Google Doc or a note in your study notebook), write four or five lines:

- **The skill**: saved instructions for a repeated task; consistent output every time; works from what you paste in; no citations.
- **The notebook**: answers only from the sources you add, with citations; says when a question is outside them.
- **When to use which**: a skill for a repeated writing or formatting task; a notebook when answers must come from specific documents and be checkable.
- **What a team would gain**: one example each, such as consistent meeting notes for every project, or faster policy answers that staff can verify.

## Check your work

Your skill produces formatted action items from a transcript, your notebook answers with citations and declines the unanswerable question, and your note compares the two.

## Clean up

Delete the skill and the notebook if you don't want to keep them: on the Skills page, point to the skill, select **More**, then **Delete**; in Gemini Notebook, open the notebook's menu on the home page and choose **Delete**.
