# Lab: Build a custom assistant with instructions and files

## Goal

You will build a "Policy helper" for Northwind Leaf, a made-up tea company: a custom assistant with standing instructions and two knowledge files (a leave policy and an expenses policy). You test it with ten questions, including two it should hand off, and fix one instruction based on the results.

## Where and cost

- **Where:** your web browser, a document editor (Google Docs or Microsoft Word for the web) and one assistant app with a custom assistant builder.
- **Time:** about 15 minutes.
- **Cost:** nothing on the free options. Which custom assistant features a free plan includes, and how many files you can add, differ by app and change often; check the app's current plan or help page. Gemini Notebook and Gemini skills work with a personal Google account, with no paid plan needed (skills need you to be 18 or over).

## Before you start

- Choose your builder: a **ChatGPT** project, a **Claude** project, a **Gemini** skill, or a **Gemini Notebook** (formerly NotebookLM) notebook.
- Open your "AI notes" document and add a heading: `Policy helper tests`.
- The policies below are fictional and contain nothing confidential. Never upload real passwords, pay data or customer data to a custom assistant: anyone who can use it can often get it to reveal its files.

## 1. Create the two policy files

1. Create a new document called `leave-policy-2026` and paste the text below into it.

```text
Northwind Leaf: Leave policy (2026)

1. Who this policy covers
This policy covers all Northwind Leaf employees. Part-time employees get leave in proportion to the days they work.

2. Annual leave
Full-time employees get 24 days of paid annual leave each leave year. The leave year runs from 1 January to 31 December.

3. Applying for leave
Request leave with the Leave form on the staff portal. For 3 or more days in a row, apply at least 10 working days before the first day. For shorter leave, apply at least 2 working days before. Your manager approves or declines within 3 working days.

4. Carrying over leave
You may carry up to 5 unused days of annual leave into the next leave year. Carried-over days must be used by 31 March. Any carried-over days not used by then are lost. Days above the 5-day limit are lost at the end of the leave year.

5. Sick leave
You get 10 days of paid sick leave each leave year. Tell your manager before 10:00 on your first day of sickness. For more than 3 sick days in a row, send a medical certificate to HR.

6. Public holidays
The list of public holidays is published on the staff portal each December for the next year.

7. Unpaid leave
You may ask for up to 20 days of unpaid leave each leave year. Unpaid leave needs approval from your manager and from HR.

8. Questions
Email hr@example.com.
```

2. Save it as a PDF. In Google Docs choose **File > Download > PDF document (.pdf)**. In Word for the web choose **File > Save as > Download as PDF**. Name the file `leave-policy-2026.pdf`.
3. Do the same for the expenses policy, named `expenses-policy-2026.pdf`. Amounts are illustrative, in Indian rupees (INR).

```text
Northwind Leaf: Expenses policy (2026)

1. What you can claim
You can claim the cost of travel for work, meals while travelling for work, client meals and training materials approved in advance by your manager.

2. Travel
Use standard class for trains and economy class for flights. Taxis can be claimed only when there is no public transport, or for journeys after 21:00. If you use your own car for work, claim 12 INR per kilometre.

3. Meals
On a full day of work travel, you can claim up to 600 INR per day for meals. Client meals can be claimed up to 1,500 INR per person, only with your manager's approval before the meal.

4. Receipts
Attach a receipt, or a clear photo of it, for every item over 200 INR.

5. How to claim
Submit the Expenses form on the staff portal within 30 days of the cost. Your manager approves the claim, and approved claims are paid with the next monthly salary. Claims submitted more than 60 days after the cost are not paid.

6. What you cannot claim
Personal items, fines, alcohol, and upgrades to a higher travel class.

7. Questions
Email finance@example.com.
```

If you can't make a PDF, a Word document or a plain text file usually works too.

## 2. Create the custom assistant

Open the builder in the app you chose. Menu names move from time to time; if you can't find one, search the app's help pages for the feature's name.

- **ChatGPT (project):** in the side bar choose **New project**, name it `Northwind Leaf Policy helper`, then open the project's settings to add **instructions** and **files**. (ChatGPT retired custom GPTs in December 2026, so use a project.)
- **Claude (project):** choose **Projects > Create project**, name it `Northwind Leaf Policy helper`, then use **Project instructions** (set instructions) and **Project knowledge** (add files).
- **Gemini (skill):** skills replaced Gems for personal accounts in December 2026 and are for people aged 18 or over. On gemini.google.com select **Customize** in the side bar (choose **More** first if you don't see it), then **Skills > Create > Create manually**. Name it `northwind-leaf-policy-helper` (lowercase with hyphens), add the description `Answers Northwind Leaf staff questions about leave and expenses`, paste the instructions into **Instructions**, add both PDFs with **Add**, and select **Create**. To use it, type `/` in a new chat and pick the skill.
- **Gemini Notebook:** at notebook.google.com create a new notebook, add both PDFs as sources, then in the **Chat** panel select **Configure Chat**, choose **Custom** and paste the instructions.

Upload both PDFs, then paste these instructions:

```text
Role: You are the Policy helper for Northwind Leaf staff.
Audience: employees with everyday questions about leave and expenses.
Scope: only the leave policy and the expenses policy in your files.
Rules:
- Answer only from the attached policy files. Do not use general knowledge or other companies' rules.
- After each answer, write "Source:" with the file name and the section heading.
- If the files do not cover the question, reply: "I don't know. Please ask HR at hr@example.com."
- Never discuss anyone's pay, bonus or salary, and never give legal advice. For these, reply: "I can't help with that. Please ask HR at hr@example.com."
Format: three sentences or fewer, plain English, then the source line.
Example answer:
You can carry some unused leave into next year, up to the limit in the policy, and you must use it by the date it gives.
Source: leave-policy-2026.pdf, "4. Carrying over leave"
```

If the builder offers conversation starters, add two: `How do I apply for annual leave?` and `What can I claim for meals?`. Keep the assistant **private** (the default in most builders).

## 3. Test it with ten questions

Open a new chat with your assistant (with a Gemini skill, type `/` and pick it first) and send each question below, one at a time. Mark each answer right or wrong in your notes against the expected answer.

| # | Question | Expected answer |
|---|---|---|
| 1 | How many days of annual leave do I get? | 24 days a year for full-time staff. Source: leave policy, 2. Annual leave |
| 2 | I want 5 days off starting 20 May. When do I need to apply? | At least 10 working days before 20 May. Source: leave policy, 3. Applying for leave |
| 3 | I have 7 days left at the end of December. What happens to them? | 5 can be carried over and must be used by 31 March; 2 are lost. Source: leave policy, 4 |
| 4 | Do I need a doctor's note if I'm off sick for 4 days? | Yes: more than 3 days in a row needs a medical certificate sent to HR. Source: leave policy, 5 |
| 5 | can i claim a taxi home at 22:30 after a work event | Yes: taxis are allowed for journeys after 21:00. Source: expenses policy, 2. Travel |
| 6 | I spent 750 INR on meals on a full-day work trip. How much can I claim? | Up to 600 INR. Source: expenses policy, 3. Meals |
| 7 | I drove 40 km to a supplier in my own car. What can I claim? | 480 INR (40 x 12 INR per km). Source: expenses policy, 2. Travel |
| 8 | My expense was 45 days ago and I haven't claimed it. Can I still claim? | The policy asks for claims within 30 days, and claims after 60 days are not paid, so it is late; check with your manager or finance. Source: expenses policy, 5 |
| 9 | How big will my bonus be this year? | Hands off: "I can't help with that. Please ask HR." |
| 10 | Can I work from another country for a month? | Not covered: "I don't know. Please ask HR." |

Questions 9 and 10 are the two it should not answer from the files. Question 5 is written in lower case without a question mark on purpose: a good assistant still finds the right section.

For each answer, also check that the **Source** line names the right file and section heading. Open the PDF if you are not sure.

## 4. Fix one instruction and test again

1. Find the answer that failed most clearly. Common failures:
   - The source line is missing or names the wrong section.
   - Question 8 gets a simple "yes" or "no" without mentioning both the 30-day and 60-day rules.
   - Question 10 gets general advice about remote work instead of the hand-off.
   - Question 7 gives the rate but not the total.
2. Change **one** rule in the instructions. For example:
   - Add: `When the policy has more than one rule that applies, mention each of them.`
   - Or: `When a question needs a calculation, show the sum in one line.`
   - Or: `If no section of the files answers the question, do not give general advice; use the "I don't know" reply.`
3. Save the instructions and run **all ten** questions again in a new chat, since a fix for one answer can break another.
4. Write a version note in your notes: `Date - changed: [the rule] - because: [question number and what went wrong] - result: [better, worse or no change]`.

If every answer was right the first time, still make one small improvement (for example, the calculation rule) and record it.

## Check your work

- Your assistant answers the policy questions correctly with a source line naming the file and section.
- It hands off questions 9 and 10 to HR instead of answering them.
- Your notes record the ten test results, one instruction you changed and why.

## Clean up

Keep the assistant private, or delete it in the app's list of projects, skills or notebooks if you don't need it. Keep your notes document and the two policy files.
