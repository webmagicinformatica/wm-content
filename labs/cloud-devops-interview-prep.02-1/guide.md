# Lab: Write your resume in Markdown

**Goal:** Write your resume as `resume.md` in your `career-kit` repository, with the standard sections in the order that suits you, a three-line summary for your target role and at least six impact bullets. A Markdown resume is easy to edit, keeps a history of every change, and becomes the base you tailor for each job.

**Where and cost:** Your private `career-kit` repository on github.com, in a web browser. Allow about 15 minutes. Free.

## Before you start

- Continue in the private `career-kit` repository you created with your skills map. Keep `skills-map.md` open in another tab: its keywords and evidence links feed your resume.
- Have your current resume, if you have one, open for reference.

## Step 1: Create `resume.md` with the sections

1. Open `career-kit` on github.com and click **Add file > Create new file**.
2. In **Name your file...**, type `resume.md`.
3. Paste this skeleton. It uses the career-switcher order (projects before experience). If you are a fresher, move the `## Education` block up to sit right after `## Projects`. If you have relevant cloud or DevOps experience, move the `## Experience` block above `## Projects`.

```markdown
# Your Name

City, Country · you@example.com · +91 00000 00000 · [LinkedIn](https://www.linkedin.com/in/your-profile) · [GitHub](https://github.com/your-username)

## Summary

## Skills

- **Cloud:** 
- **Containers:** 
- **CI/CD:** 
- **IaC:** 
- **Scripting:** 
- **Monitoring:** 

## Projects

### Project name · [repository](https://github.com/your-username/project)
One line on what it is and the problem it solves. Tools: 
- 

## Experience

### Job title · Employer · City · Month Year to Month Year
- 

## Certifications

- Certification name, issuer, year

## Education

- Degree, institution, year
```

4. Replace the placeholders in the contact line with your real city, email, phone and profile links. Keep them in the body of the file, not in a header.
5. In **Skills**, list only tools you could discuss for two minutes. Delete any group where you have nothing honest to write. Write "basics" where that's the truth, for example `Kubernetes basics`.
6. Click **Commit changes...**, set **Commit message:** `Add resume skeleton`, and click **Commit changes**.

## Step 2: Write a three-line summary

1. Open `resume.md` and click the pencil icon (**Edit this file**).
2. Under `## Summary`, write three short lines: your target role, your strongest two or three skills with evidence, and what you're looking for. For example:

```markdown
Junior DevOps engineer with hands-on experience building CI/CD pipelines in GitHub Actions and containerising Python apps with Docker.
Two years of Linux and networking support, including on-call and writing runbooks.
Looking for a DevOps or cloud role in Pune or remote.
```

3. Check that the role you name matches the target role in your `career-kit` README.

## Step 3: Write at least six impact bullets

1. Still in the editor, add bullets under your projects and roles. Aim for at least six in total.
2. Write each one with the pattern: **strong verb + what you did + tools + scope + result**. For example:

```markdown
- Containerised a Flask web app with Docker and a non-root user, so it runs the same way on any machine.
- Built a GitHub Actions pipeline that runs pytest on every pull request and stops broken changes reaching main.
- Resolved Linux and networking tickets for about 40 internal users and wrote five runbooks the team now follows.
- Automated a daily disk-usage check with a Bash script and cron, replacing a manual morning task.
```

3. Use only results you can explain. If you didn't measure something, describe the real outcome in words ("replacing a manual task", "so new joiners could follow it") instead of inventing a percentage.
4. Keep each bullet to one idea and at most two lines. Put the bullet most relevant to your target role first in each project or role.
5. Make sure every bullet names at least one tool and ends with a result.
6. Click **Commit changes...**, set **Commit message:** `Add summary and impact bullets`, and click **Commit changes**.

## Step 4: Preview and read it top to bottom

1. Open `resume.md` on github.com. GitHub renders it with headings, bold text and links.
2. Read it from top to bottom as a recruiter would. Ask:
   - Does the top third show my name, contact links, summary and key skills?
   - Is my strongest evidence (projects or experience) in the first section after skills?
   - Does any line repeat another, or claim something I can't explain?
3. Click each link to check that it opens the right page.
4. Check the length: it should fit on one page for early-career experience, or two for longer experience. Remove anything you would leave off a resume: photo, date of birth, marital status, full address, unrelated hobbies or "references available on request".
5. Fix anything you find with **Edit this file**, and commit with a short message such as `Tighten resume`.

## Check your work

- `resume.md` has every section: contact, summary, skills, projects, experience, certifications and education, in the order that suits your experience (delete a section only if you truly have nothing for it, such as certifications).
- The summary is three lines aimed at your target role.
- There are at least six impact bullets, and each one names a tool and a result, with no invented numbers.
- The file renders cleanly on github.com and every link works.

## Clean up

None: you keep the resume in `career-kit`. The next lab tailors a copy of it to one job, so leave `resume.md` where it is.
