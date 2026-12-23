# Lab: Tailor your resume to one job description

**Goal:** Tailor your base resume to one real job. You build a keyword table that marks each of the job's ten most important keywords as matched or a gap, then make a tailored copy of your resume that changes order and wording but adds no new claims. Optionally, you use an AI assistant as an editor with a strict "do not add facts" rule.

**Where and cost:** Your private `career-kit` repository on github.com, in a web browser, plus any AI assistant if you do the optional step. Allow about 15 minutes. Free.

## Before you start

- Continue in `career-kit` from the previous lab: you need `resume.md` and `job-descriptions.md`.
- Choose a short name for the job, in lowercase with hyphens, such as `junior-devops-acme`. This lab calls it `<role>`; replace it with your name everywhere.

## Step 1: List the job's ten most important keywords

1. Open `job-descriptions.md` and pick the job that fits you best. If you saved its link, open the full description too.
2. Pick its ten most important keywords. Start with tools and skills from the responsibilities and must-haves, then add the strongest nice-to-haves. Use the job's exact wording, for example `GitHub Actions` rather than `CI`.
3. Go to the repository's main page and click **Add file > Create new file**.
4. In **Name your file...**, type `tailoring/<role>.md`. When you type the `/`, GitHub turns `tailoring` into a folder.
5. Paste this template and fill in the ten keywords:

```markdown
# Tailoring: Junior DevOps Engineer at Acme (example)

Job: https://example.com/jobs/123

| # | Job keyword | Where my resume shows it |
|---|---|---|
| 1 | Linux | |
| 2 | Docker | |
| 3 | GitHub Actions | |
| 4 | Python | |
| 5 | AWS | |
| 6 | Terraform | |
| 7 | Monitoring | |
| 8 | On-call | |
| 9 | Bash | |
| 10 | Documentation | |
```

## Step 2: Match each keyword or mark it as a gap

1. Open `resume.md` in another tab.
2. For each keyword, write where your resume shows it, for example `Skills; Projects: portfolio app, bullet 1`. If the resume shows the skill under different words, note it, for example `Support role, bullet 2 (says "out-of-hours support"; reword to "on-call")`.
3. If your resume doesn't show the skill and you don't have it, write `gap`. Don't soften it.
4. Under the table, add a short list of the gaps and one action for each, or link them to the plan in your `career-kit` README.
5. Click **Commit changes...**, set **Commit message:** `Add keyword table for <role>`, and click **Commit changes**.

## Step 3: Make the tailored copy

1. Open `resume.md` and click the **Copy raw file** button (the copy icon above the file content). This copies the Markdown, not the rendered page.
2. Go to the repository's main page, click **Add file > Create new file** and type `tailoring/<role>-resume.md`. Paste the copied text.
3. Tailor it, using your keyword table:
   - **Summary:** name this job's role and the two or three matched keywords it cares about most.
   - **Wording:** where the table says "reword", use the job's exact term for a skill you really have.
   - **Order:** in each project and role, move the bullets closest to this job to the top. Move the most relevant project to the top of **Projects**.
   - **Trim:** move down or remove bullets about tools this job never mentions.
4. Leave every gap out. Don't add a skill, tool, number, title or result that isn't already in `resume.md`.
5. Commit with **Commit message:** `Tailor resume for <role>`.

## Step 4 (optional): Tighten three bullets with an AI assistant

1. Copy three bullets from the tailored resume. Remove colleagues' names, client names, internal hostnames and anything confidential first.
2. Paste them into an AI assistant with this prompt:

```text
Edit the three resume bullets below for clarity and strong verbs.
Rules: do not add facts. Do not add skills, tools, numbers, job titles or
results that are not already in the text. Keep each bullet under two lines.
If a bullet is unclear, ask me a question instead of guessing.

1. <bullet 1>
2. <bullet 2>
3. <bullet 3>
```

3. Compare each suggestion with your original, line by line. Reject any edit that adds a number you didn't measure, a tool you didn't use or a bigger scope than you had. Keep only edits that are true and that you could explain in an interview.
4. Paste the accepted edits into `tailoring/<role>-resume.md` with **Edit this file**, and commit with `Tighten three bullets`.

## Check your work

- The `tailoring/` folder holds `<role>.md` with a keyword table of ten keywords, each matched to a place in your resume or marked `gap`.
- It also holds `<role>-resume.md`, a tailored resume that changes order and wording compared with `resume.md` but adds no new claims. Every gap from the table is still absent.
- Your base `resume.md` is unchanged.

## Clean up

None. Keep `resume.md` as your base and the `tailoring/` folder as a record of what you sent to each job.
