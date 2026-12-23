# Tailoring your resume to each job, and using AI without inventing anything

You find a job that fits you well. It asks for "GitHub Actions", "Terraform" and "monitoring with Prometheus". Your resume says "CI tools", "infrastructure automation" and "observability". You have used all three tools, but a recruiter searching for the job's words won't find yours. Ten minutes of tailoring would fix that.

Then you paste your resume into an AI assistant and ask it to "make it stronger". It returns a polished version that says you "led a Kubernetes migration for 50 microservices". You never did. If you send that, the interviewer will ask about it.

This page covers both: how to tailor honestly, and how to use AI as an editor without letting it invent anything.

## One base resume, a short tailored copy per job

Keep one **base resume** with everything true and relevant: all your roles, projects and bullets. For each application, make a **tailored copy**. The base stays complete; the copy is focused.

Store both somewhere you can find them again, with the job name in the file name, so you know exactly what you sent each company.

## What tailoring means

Tailoring changes emphasis and wording. It never changes facts.

- **Mirror the job's words for skills you really have.** If the job says "GitHub Actions" and you used it, write "GitHub Actions", not "CI tools". If it says "AWS" and you used EC2 and S3, name them.
- **Reorder bullets.** Put the bullets closest to the job first in each role.
- **Adjust the summary.** Name the target role and the two or three skills this job cares about most.
- **Trim what's irrelevant.** A bullet about a tool the job doesn't mention can move down or out of the copy.

What tailoring is not: adding a skill you don't have because the job asks for it.

## The keyword table

Before you edit, make a small table. Take the ten most important keywords from the job description and check each against your resume:

| Job keyword | Where my resume shows it |
|---|---|
| GitHub Actions | Project: devops-portfolio-app, first bullet |
| Docker | Skills; project bullet 2 |
| Terraform | gap |
| Prometheus | Project: monitoring bullet |
| Linux | Experience: support role, bullets 1 and 3 |
| On-call | Experience: support role, bullet 2 (reword to say "on-call") |

Every keyword is either **matched** (with a place in your resume) or marked **gap**. A matched keyword whose wording differs gets reworded. A gap stays a gap in the resume. It can go on your learning plan, and you can mention it honestly in an interview ("I haven't used Terraform at work yet; I'm learning it through a project").

## Using AI as an editor

AI assistants are useful for:

- Tightening long bullets
- Fixing grammar and spelling
- Suggesting stronger verbs
- Spotting repeated words

They are risky because they produce confident, fluent text, and that can include details you never gave them. Make the rule explicit in your prompt:

```text
Edit the three resume bullets below for clarity and strong verbs.
Rules: do not add skills, tools, numbers, job titles or results that are not
already in the text. Keep each bullet under two lines. If a bullet is unclear,
ask me a question instead of guessing.

1. Responsible for building pipelines for the team using GitHub Actions.
2. Worked on Docker images for some internal Python services.
3. Helped with monitoring setup using Prometheus and Grafana.
```

Then compare every suggestion with your original, line by line.

## Privacy and secrets

Never paste other people's personal data into a public AI tool: colleagues' names, customers' details, references' phone numbers. Never paste your employer's confidential information: internal hostnames, architecture details, client names or anything under an agreement. Remove them before you paste, or describe the work in general terms.

## Read every edit as an interview question

For each AI suggestion, ask: "If the interviewer points at this line, can I explain it?" If an edit adds a number you didn't measure, a tool you didn't use or a scope you didn't have, reject it. Keep only edits that are true, even if the false version sounds better.

Premium Career members on WebMagic Informatica can also run the site's ATS check and CV tailoring against a specific job. These are optional helpers; the same rules apply: check every suggestion before you keep it.

## Worked example

The job asks for GitHub Actions, Docker, AWS, Terraform and on-call. Sana's keyword table shows four matches and one gap (Terraform). She reorders her project bullets so the pipeline bullet comes first, changes "CI tools" to "GitHub Actions", and rewrites her summary to name DevOps and AWS. She asks an AI assistant to tighten three bullets with the "do not add facts" rule. It suggests "Built GitHub Actions pipelines for 20 services". She built one pipeline for one service, so she rejects it and keeps her own wording with one better verb.

## Try it

1. Pick one job description and list its ten most important keywords.
2. For each, note where your resume shows it, or write "gap".
3. Copy your base resume and reorder and reword it for that job, without adding any skill you don't have.
4. Optionally, ask an AI assistant to tighten three bullets with the "do not add facts" rule, and keep only edits that are true.

## Common mistakes

- Sending the same resume to every job.
- Adding a skill to match a job because "everyone does".
- Accepting AI edits without comparing them with the original.
- Pasting colleagues' names or employer details into a public AI tool.
- Losing track of which version went to which company.

## Key terms

- **Base resume:** your complete, true resume that every tailored copy starts from.
- **Tailored copy:** a version focused on one job, with reordered and reworded content but no new claims.
- **Keyword table:** a list of a job's key terms and where your resume shows each, or "gap".
- **Gap:** a keyword the job asks for that your experience doesn't cover yet.
