# Lab: Create your career repository and skills map

**Goal:** Create a private `career-kit` repository on GitHub that will hold your whole job-search kit. In it you save the key lines from three job descriptions, build a skills map with at least 12 skills, and write a three-point plan for your biggest gaps.

**Where and cost:** Your own GitHub account on github.com, in a web browser. Allow about 15 minutes. Private repositories are free on a personal GitHub account; nothing in this lab costs money.

## Before you start

- You need a GitHub account. If you don't have one, sign up at github.com with the free plan.
- Decide your target role (for example "junior DevOps engineer" or "cloud support engineer").
- Open three job descriptions for that role in other browser tabs, from a job portal, LinkedIn or company careers pages.

## Step 1: Create the `career-kit` repository

1. Sign in to github.com.
2. Click the **+** menu at the top right, then **New repository**.
3. Fill in the form:
   - **Repository name:** `career-kit`
   - **Description:** `My job-search kit: skills map, resume and practice`
   - Visibility: **Private**
   - Turn on **Add README** (on some layouts it is a checkbox called **Add a README file**).
4. Click **Create repository**. You land on the repository page, which shows `README.md` with the title `career-kit`.

If you prefer the GitHub CLI and have it installed and signed in, this does the same thing:

```bash
gh repo create career-kit --private --add-readme --description "My job-search kit: skills map, resume and practice"
```

The command prints the URL of the new repository.

## Step 2: Save the key lines from three job descriptions

1. On the repository page, click **Add file > Create new file**.
2. In **Name your file...**, type `job-descriptions.md`.
3. Paste and adapt this template, filling in each job's key lines. Copy only the title, responsibilities, must-haves, nice-to-haves, experience and work mode. Leave out recruiter names, email addresses, phone numbers, salary details shared privately and anything marked confidential.

```markdown
# Job descriptions for my target role

## Job 1: Junior DevOps Engineer (product company, Bengaluru, hybrid)
- Link: https://example.com/jobs/123
- Responsibilities: build CI/CD pipelines, containerise services, support releases
- Must-haves: Linux, Git, Docker, a CI/CD tool, scripting (Bash or Python)
- Nice-to-haves: Kubernetes, Terraform, AWS
- Experience: 0-2 years

## Job 2: ...

## Job 3: ...
```

4. Click **Commit changes...**. In the dialog, keep **Commit directly to the main branch** selected, set **Commit message:** `Add three job descriptions`, then click **Commit changes**.

## Step 3: Build the skills map

1. Go back to the repository's main page (click `career-kit` at the top).
2. Click **Add file > Create new file** and name it `skills-map.md`.
3. Count how many of your three descriptions mention each skill. Then fill in the table below, with at least 12 rows. Use the four levels from the lesson: none, learning, used in a project, used at work. Put a link or a short note in the evidence column, or "none yet".

```markdown
# Skills map: junior DevOps engineer

| Skill | Times seen (of 3) | My level | Evidence |
|---|---|---|---|
| Linux | 3 | Used at work | Support role: log checks and service restarts |
| Git | 3 | Used in a project | https://github.com/your-username/your-project |
| Docker | 3 | Learning | none yet |
| CI/CD (GitHub Actions) | 3 | Learning | none yet |
| Bash scripting | 3 | Used at work | Wrote scripts for daily disk checks |
| Python | 2 | Learning | none yet |
| AWS | 2 | None | none yet |
| Terraform | 2 | None | none yet |
| Kubernetes | 2 | None | none yet |
| Networking (DNS, HTTP) | 2 | Used at work | Support tickets |
| Monitoring (Prometheus, Grafana) | 1 | None | none yet |
| Communication and documentation | 3 | Used at work | Wrote runbooks for the support team |
```

4. Sort the rows so the skills seen most often are at the top.
5. Commit with **Commit message:** `Add skills map`.
6. Open `skills-map.md`. GitHub renders the Markdown as a table with four columns. If you see raw pipes and dashes instead, check that the header row and the `|---|` row have the same number of columns.

## Step 4: Write your plan in the README

1. A **gap** is a skill that appears often where your level is "none" or "learning". Pick the three biggest gaps from the top of your map.
2. Open `README.md` and click the pencil icon (**Edit this file**).
3. Replace the contents with something like this, using your own role and gaps:

```markdown
# career-kit

My job-search kit for **junior DevOps engineer** roles.

## Files
- [Job descriptions](job-descriptions.md)
- [Skills map](skills-map.md)

## My plan
1. **Docker** (seen 3 of 3, learning): containerise a small web app and publish the image.
2. **CI/CD** (seen 3 of 3, learning): build a GitHub Actions pipeline that tests and builds the app.
3. **Terraform** (seen 2 of 3, none): finish a Terraform course and add a small Terraform folder to a project.
```

4. Click **Commit changes...**, set **Commit message:** `Add my plan`, and click **Commit changes**.

## Check your work

- The repository `career-kit` is marked **Private** next to its name.
- It holds `job-descriptions.md` with key lines from three job descriptions and no personal data or company secrets.
- `skills-map.md` renders as a table with at least 12 skills, each with times seen, your level and evidence.
- `README.md` has a **My plan** section with three actions, one for each of your biggest gaps.

## Clean up

None: you keep this repository for the whole course. Every later lab adds files to `career-kit`, so don't delete or rename it.
