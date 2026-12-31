# Lab: Build your exam study notebook in Gemini Notebook

**Goal:** build a study notebook grounded in Google's official exam guide and study guide, check three answers against their citations, and save a study guide and a study plan as notes. You will use this notebook for revision all the way to exam day.

**Where and cost:** your browser, signed in with a personal Google account. Gemini Notebook and the Gemini app are free to use with a personal account. About 20 minutes. Availability depends on your country and age; if a tool is not available to you, read the steps and the expected results.

**Before you start:**

- Sign in to a personal Google account, not a work account.
- Open the Generative AI Leader certification page in a second tab: cloud.google.com/learn/certification/generative-ai-leader. You will copy the links to the exam guide and the study guide from there.
- Use only public material in this lab. The two official guides are public documents.

Interfaces change from time to time. If a button has moved or has a slightly different name, look for the nearest match; the steps describe what each control does so you can find it.

## Create the notebook

1. Go to notebook.google.com (formerly notebooklm.google.com), which is Gemini Notebook. If you are asked to sign in, use your personal Google account.
2. Select **Create new** (or **New notebook**).
3. The notebook opens with a panel asking you to add sources. Close it for now, or leave it open for the next step.
4. Select the notebook title at the top (it starts as "Untitled notebook") and type: `Generative AI Leader exam`. Press Enter.

## Add the two official guides as sources

1. On the certification page, find the link to the **exam guide**. Right-click it and choose **Copy link address**.
2. In your notebook, open the **Sources** panel on the left and select **Add** (or **+ Add source**).
3. Choose the **Website** option (sometimes shown as **Link** or **Website URL**), paste the exam guide link and select **Insert**.
4. Repeat for the **study guide** link from the certification page.
5. Wait until both sources appear in the Sources panel with a title. Select each one to check that its text is readable.

If a PDF link will not import as a website, download the PDF from the certification page instead and add it with the **Upload** or **PDF** option. Either way you should end up with two sources.

## Ask three questions and check the citations

1. In the chat box in the middle of the notebook, ask: `What are the four exam domains and their weights?`
2. The answer should list four sections with weights of about 30%, 35%, 20% and 15%. Small numbered markers appear after the facts: these are **citations**.
3. Select one citation number. The source opens at the exact passage. Check that the weights in the answer match the passage.
4. Ask: `What is Agent Search, according to the guides?` Open one citation and compare the answer with the passage. Note whether the guide uses the current name or an older one, and add both to your "then and now" names list.
5. Ask: `What does SAIF stand for, and what is it?` Open one citation and check it.
6. If an answer says something you cannot find in the cited passage, write that down. Grounding reduces wrong answers; it does not remove them.

## Generate and save a study guide

1. Open the **Studio** panel on the right (in some layouts it is a row of output buttons above or below the chat).
2. Select **Study guide** if it is offered, or **Briefing doc** (also called a briefing document or report).
3. Wait for it to finish. It appears in the Studio panel as a saved note or report.
4. Open it and skim the key terms. If it was created as a chat answer instead, use the **Save to note** option under the answer.

## Add a study plan from the Gemini app

1. Open gemini.google.com in a new tab, signed in with the same personal account.
2. Ask: `I am preparing for the Google Cloud Generative AI Leader exam. It has four domains weighted about 30%, 35%, 20% and 15%. Make a four-week study plan for 30 minutes a day. Give each domain time in proportion to its weight, keep the last three days for practice exams and revision, and show it as a table by week and day.`
3. Read the plan. Edit anything that does not fit your diary, for example a day you know you cannot study.
4. Copy the plan (use the copy option under the answer).
5. Back in your notebook, in the Studio panel, select **Add note**. Paste the plan, give the note the title `Study plan`, and save it.

## Check your work

Your notebook named **Generative AI Leader exam** has:

- the two official sources (exam guide and study guide);
- three answers (domains and weights, Agent Search, SAIF) whose citations you opened and checked;
- a saved study guide note (or briefing document);
- your study plan saved as a note.

## Clean up

Nothing to delete. Keep the notebook: later labs and your revision use it. If you don't want to keep the study plan chat in the Gemini app, delete it from your Gemini activity.
