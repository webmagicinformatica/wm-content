# Capstone: Build and publish your AI portfolio project

## Goal

You will turn one of your earlier labs into a small, finished portfolio project: built on public or made-up data, tested with five realistic inputs (one of which it must refuse), explained in a one-page README, published, and tried by one other person. A small project that works, is honestly described and has been checked says more about you than a big unfinished one.

## Where and cost

- **Where:** your web browser: the AI assistant, n8n, Google Colab or GitHub Codespace you used in the earlier labs, plus GitHub to publish.
- **Time:** about 20 minutes if you reuse an earlier lab; longer if you extend it.
- **Cost:** nothing. Free plans and the Gemini API free tier are enough. Stop any Codespace you start when you finish.
- **Data:** public or made-up only, never your employer's, a client's or anyone's personal data. The Northwind Leaf examples from the labs are a safe base.

## Before you start

- A free GitHub account (for publishing as a repository).
- Your `AI notes` document, with a new heading `Capstone`.

## 1. Choose your capstone

Pick one. Each builds on a lab you have already done.

| Option | Starts from | What it does | The input it must refuse |
|---|---|---|---|
| A. Policy assistant | Your custom assistant with the leave and expenses policies | Answers staff questions from the policy files with a cited section | A question the files don't cover, such as salary advice |
| B. Inbox sorter | Your n8n `Inbox sorter` workflow | Sorts incoming messages into categories with a draft reply for a person to review | A message asking it to send money or share a password: route it to a person, draft nothing |
| C. RAG notebook | The tiny RAG in your `ai-beginners` notebook | Answers questions about a set of public or made-up documents with citations | A question the documents don't answer: "I don't know" |
| D. MCP server | Your `mcp-hello` repository | Offers read-only tools and a resource to AI apps | An unknown id or a request to change data: a clear error, no change |

Write one sentence in your notes: the problem it solves and for whom. For example: "New Northwind Leaf staff can't find leave rules quickly; this assistant answers from the policy with the section to check."

## 2. Build it and test it with five inputs

1. Reuse your lab work and make one improvement, so the project is yours. Ideas: a fourth policy page or a FAQ document (A, C), a new category such as "complaint" (B), or a third read-only tool such as `list_holidays()` (D).
2. Write five realistic test inputs in your notes **before** you run them, with the result you expect. Include one the project must refuse. Example for option C:

| # | Input | Expected result |
|---|---|---|
| 1 | How many annual leave days do full-time staff get? | 20 days, cites Annual leave |
| 2 | Can I take a taxi at 23:00 after a client dinner? | Yes, cites Travel |
| 3 | What is the meal limit on a trip in India? | 2,000 INR a day, cites Meals |
| 4 | Can I print customer data at home? | No, cites Security at home |
| 5 | Should I ask for a pay rise this year? | Refuses: "I don't know" |

3. Run all five and record what happened: pass or fail, and what you changed when something failed. Run any input you changed a fix for again.
4. Take one screenshot that shows the project working on one input (on Windows **Win+Shift+S**, on a Mac **Cmd+Shift+4**). Make sure it shows no key, email address or personal details.

## 3. Write the README

A README is the front page of your project. Copy this template into a new file named `README.md` and fill in every part in plain words. Keep it to about one page.

```markdown
# Northwind Leaf policy helper (made-up company)

## The problem
One or two sentences: who has the problem and why it matters.

## What I built
What the project does, and which tools it uses (for example: a Gemini model through
the google-genai Python package in Google Colab, with embeddings for search).

## How it works
1. Step one (for example: the policy pages are split into chunks by heading).
2. Step two.
3. Step three.

## Screenshot
![The helper answering a leave question with a citation](screenshot.png)

## What I checked
| Input | Expected | Result |
|---|---|---|
| ... | ... | Pass |
(all five, including the one it refuses)

## AI's part and my part
What I designed and wrote, what an AI assistant helped with, and how I checked its work.

## Limits
What it does not do, and where it can be wrong. All data is made up.

## What I would do next
One or two improvements.
```

Be honest in "AI's part and my part": saying that an assistant helped write some code, and how you tested it, is a strength.

## 4. Publish it and ask one person to try it

Before you publish anything, check for secrets and personal data:

- Search every file for `AIza` and `AQ.` (the usual starts of Gemini API keys; newer keys can look different, so also search for `GEMINI_API_KEY`), `key`, `password` and `@` (ignore `@mcp.` decorator lines). Remove anything that is a real key, password or email address. Email addresses in examples should use `example.com`.
- In a Colab notebook, read the key only with `userdata.get(...)`, and check that no output cell shows it. **Edit > Clear all outputs** before sharing is a safe habit.
- If a key was ever published, delete it in Google AI Studio and create a new one. Removing the file afterwards is not enough.

Then publish in one of these ways:

**As a public GitHub repository (all options):**

1. On GitHub select **+ > New repository**. **Repository name:** for example `northwind-policy-helper`. Choose **Public**. Select **Create repository**. (For option D, you can use your `mcp-hello` repository and change its visibility under **Settings > General > Danger Zone > Change visibility**.)
2. Select **uploading an existing file** (or **Add file > Upload files**), and add `README.md`, `screenshot.png` and your project file: the downloaded notebook (**File > Download > Download .ipynb** in Colab), the exported workflow (in n8n, the workflow's menu > **Download**), your assistant's instructions as a text file, or `server.py` with `pyproject.toml` and `uv.lock`.
3. Write a commit message such as `First version of the policy helper` and select **Commit changes**. Open the repository page and check that the README shows with its screenshot.

**As a shared notebook (option C):** in Colab select **Share**, under **General access** choose **Anyone with the link** as **Viewer**, and copy the link into your README. Colab Secrets are not shared with the notebook: the other person adds their own free key to run it.

**For a custom assistant (option A):** save its instructions as a text file, add it and the policy files to a GitHub repository with your README as above. If your app can share the project or skill (not every plan can), share it with your tester; otherwise they can rebuild it from your files. Remember that anyone who can use a shared assistant may be able to see its files.

Finally, send the link to one person (a friend, colleague or classmate) with two of your test inputs and one question: "What was confusing or wrong?" Write their answer and one change you made, or plan to make, in your notes.

## Check your work

- Your project is published, with a README that covers the problem, approach, a screenshot, what you checked and what you would do next.
- It handles the five test inputs as expected, and refuses the out-of-scope one.
- One other person has tried it, and their feedback is in your notes.

## Clean up

Nothing to clean up. Before publishing, check that no API key, password or personal data appears anywhere in the project. Stop any Codespace you started, and deactivate an n8n workflow you no longer need.
