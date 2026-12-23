# Lab: Write five STAR stories from your projects

**Goal:** Build `story-bank.md` in your private `career-kit` repository: a themes table and five complete STAR stories (situation, task, action, result), one for each theme. You then practise two of them out loud.

**Where and cost:** Your private `career-kit` repository on github.com, in the browser. Allow about 15 minutes. Free: private repositories and web editing are included in a free GitHub account.

## Before you start

- Sign in to github.com and open your `career-kit` repository (`https://github.com/<your-username>/career-kit`).
- Have your resume, answer bank and the portfolio app's runbook and postmortem nearby as sources of stories.
- Keep a timer handy (your phone is fine) for the last step.
- Don't include colleagues' full names, customer names or employer secrets; use roles such as "a senior developer".

## Step 1: Create `story-bank.md` with the themes table

1. On the repository's **Code** tab, click **Add file > Create new file**.
2. In the **Name your file...** box, type: `story-bank.md`
3. Paste this starting content into the editor:

   ```markdown
   # STAR story bank

   | Theme | Story title | Source (work, study, project) | Also fits |
   |---|---|---|---|
   | Failure | | | |
   | Conflict | | | |
   | Deadline | | | |
   | Learning | | | |
   | Improvement | | | |

   ## Failure: <story title>

   - **Situation:**
   - **Task:**
   - **Action:**
   - **Result:**

   ## Conflict: <story title>

   - **Situation:**
   - **Task:**
   - **Action:**
   - **Result:**

   ## Deadline: <story title>

   - **Situation:**
   - **Task:**
   - **Action:**
   - **Result:**

   ## Learning: <story title>

   - **Situation:**
   - **Task:**
   - **Action:**
   - **Result:**

   ## Improvement: <story title>

   - **Situation:**
   - **Task:**
   - **Action:**
   - **Result:**
   ```

4. Click **Commit changes...**. In the dialog, set **Commit message:** `Add STAR story bank template`, leave **Commit directly to the `main` branch** selected, and click **Commit changes**.

The file opens on github.com and the table renders with five empty rows.

## Step 2: Choose a story for each theme

1. On the `story-bank.md` page, click the **pencil icon** (**Edit this file**) at the top right of the file.
2. For each theme row, fill in **Story title**, **Source** and **Also fits** (other themes the same story could answer). Some ideas:

   | Theme | Where to look |
   |---|---|
   | Failure | A bug you shipped, a missed step, or the outage you caused on purpose in your portfolio app and wrote up in the postmortem |
   | Conflict | A disagreement in a group project, with a teammate, or with a customer in any job |
   | Deadline | A demo, exam project or release with little time left |
   | Learning | A tool you had to pick up quickly, such as Docker, GitHub Actions or Prometheus |
   | Improvement | A manual task you automated, such as replacing hand-built images with a pipeline |

3. Replace each `<story title>` in the `##` headings with the same title you used in the table.

Stories from college, internships, personal projects or non-tech jobs are fine when you have little work experience. They must be true.

## Step 3: Write the five STAR stories

Still in the editor, fill in the four lines under each heading:

1. **Situation:** one or two sentences of context: where, when, who was involved.
2. **Task:** one sentence on what you were responsible for.
3. **Action:** the longest part. Three to five short sentences on what you did, in order, and why. Start sentences with "I".
4. **Result:** what changed afterwards, in words or with a figure you can explain, plus one line on what you learned.

Here is a filled example of the shape (write your own, don't copy it):

```markdown
## Learning: Adding monitoring to my portfolio app

- **Situation:** My portfolio app had a pipeline but no monitoring, and I had never used Prometheus.
- **Task:** I wanted the app to show request rate, errors and latency on a dashboard.
- **Action:** I read the Prometheus client documentation and added a `/metrics` endpoint with a counter and a histogram. I wrote a Docker Compose file with the app, Prometheus and Grafana, and checked the target was UP. When the latency panel was empty, I found my query used the wrong metric name and fixed it.
- **Result:** The dashboard now shows all three signals, and a screenshot is in the README. I learned to check raw `/metrics` output before writing queries.
```

When all five stories are written, click **Commit changes...**, set **Commit message:** `Write five STAR stories`, keep **Commit directly to the `main` branch**, and click **Commit changes**.

## Step 4: Check each story

Open `story-bank.md` and read each story against this checklist. Click the pencil icon again to fix anything that fails:

- The **Action** is the longest of the four parts.
- The action says **"I"**, not only "we". It is fine to mention the team, but your own part must be clear.
- The **Result** says what changed, not only "it worked out", and has no number you couldn't explain.
- Nobody is blamed in the failure or conflict story.

Commit any fixes with the message `Tighten STAR stories`.

## Step 5: Practise two stories out loud

1. Pick two stories, ideally the failure story and one other.
2. Start a two-minute timer and tell the first story out loud, as if to an interviewer. Don't read it word for word; use the bullets as prompts.
3. If you ran over, cut the situation, not the action. Try again.
4. Repeat for the second story.

## Check your work

- `story-bank.md` is in the root of `career-kit` and the themes table renders with all five themes filled in.
- There are five complete STAR stories, one per theme: failure, conflict, deadline, learning and improvement.
- Each story has a clear action (the longest part, written with "I") and a result that says what changed.
- You told two of the stories out loud in under two minutes each.

## Clean up

None. Keep `story-bank.md` in `career-kit` and add stories as you finish projects; aim for six to eight in total, so you also cover a story about helping someone. The repository stays private.
