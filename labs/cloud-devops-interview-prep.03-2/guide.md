# Lab: Draft your LinkedIn headline, About and three outreach messages

**Goal:** Draft your LinkedIn headline, About section and three outreach messages in your private `career-kit` repository, where you can edit them calmly and keep versions. Then, if you want, copy them into LinkedIn.

**Where and cost:** Your private `career-kit` repository on github.com, plus LinkedIn in a browser or the app (optional). Allow about 15 minutes. Free.

## Before you start

- Continue in your `career-kit` repository from earlier labs. Open `skills-map.md` and `job-descriptions.md` in separate tabs; you will reuse their keywords and one job.
- Have the link to your GitHub profile (`https://github.com/<your-username>`) from the profile README lab.
- Use first names only for the people in your messages, and don't paste anyone's phone number or email address. Even a private repository is not the place for other people's personal data.

## Step 1: Create `linkedin.md` with two headlines

1. In `career-kit`, select **Add file > Create new file**.
2. **Name your file:** `linkedin.md`
3. Paste this skeleton:

   ```markdown
   # LinkedIn drafts

   ## Headline options
   1.
   2.

   ## About

   ## Messages
   ### 1. Asking for advice
   ### 2. Asking for a referral
   ### 3. Saying thank you
   ```

4. Open `skills-map.md` and pick the three or four skills with the highest "times seen" that you can honestly discuss.
5. Write two headline options under **Headline options**, using the pattern **target role + three or four tools + one proof point or focus**. For example:

   ```text
   1. Aspiring DevOps engineer | Linux, Docker, GitHub Actions, Python | Building a CI/CD portfolio project
   2. Support engineer moving into cloud | Linux, AWS basics, Bash scripting, monitoring
   ```

   Every tool you name is a likely interview question, so keep only what is true.

## Step 2: Write a three-paragraph About section

Under **About**, write three short paragraphs:

1. **What you do:** your current role or studies, and the role you are aiming for.
2. **Proof, with links:** two or three things you built or improved, each with a link. Use at least two links, such as your GitHub profile and a repository. Projects you build later can be added when they exist.
3. **What you are looking for:** the role, the work mode (office, hybrid or remote) and the locations.

Example:

```text
I work in IT support, where I troubleshoot Linux servers and write Bash scripts that save my team
time every week. I'm now moving into DevOps.

I'm building a containerised Flask app with a GitHub Actions pipeline that tests, builds and
publishes images: https://github.com/asha-dev/devops-portfolio-app
More of my work: https://github.com/asha-dev

I'm looking for junior DevOps or cloud engineer roles in Bengaluru or Pune, hybrid or remote.
```

Replace `asha-dev` with your username, and every detail with your own.

## Step 3: Write three outreach messages

Each message makes **one specific request** and stays under about a hundred words.

1. **Asking for advice** (someone you don't know well). Mention something specific about them, say what you are working on, and ask two short questions.

   ```text
   Hi Karthik, I liked your post about moving your team's builds to GitHub Actions.
   I'm preparing for junior DevOps roles and building a project with a similar pipeline.
   Could I ask you two quick questions about what your team looks for in new hires?
   ```

2. **Asking for a referral** (someone you know). Pick one job from `job-descriptions.md`. Include who you are, the exact job title with its link or ID, why you fit in two lines, that your resume is attached, and an easy way to say no.

   ```text
   Hi Priya, I'm Asha. We were in the same batch at college.
   I'm applying for the Junior DevOps Engineer role at your company (job ID 12345):
   https://example.com/careers/12345
   I've built a containerised app with a CI/CD pipeline, and I manage Linux servers at work.
   Would you be willing to refer me? My resume is attached.
   If you're not comfortable referring, no problem at all. Thank you for reading.
   ```

3. **Saying thank you** (whatever the outcome). Name what they did and close the loop.

   ```text
   Hi Priya, thank you for referring me for the Junior DevOps Engineer role.
   I've had the first interview, and your tip about preparing a project walkthrough helped.
   I'll let you know how it goes.
   ```

4. Select **Commit changes...**, enter **Commit message:** `Draft LinkedIn headline, About and messages`, keep **Commit directly to the `main` branch**, and select **Commit changes**.

**Fallback in a terminal** (a Codespace or your laptop, inside a clone of `career-kit`): create the file with any editor, then run `git add linkedin.md`, `git commit -m "Draft LinkedIn headline, About and messages"` and `git push`.

## Step 4 (optional): Paste into LinkedIn and check on your phone

1. On LinkedIn, open your profile and select the pencil icon in the intro card (top of the profile). Paste your chosen headline into **Headline** and select **Save**. A counter shows if you go over the length limit.
2. On the **About** section, select the pencil icon, paste your About text and select **Save**. If you have no About section yet, use **Add profile section** and look for About. LinkedIn moves menus from time to time, so check LinkedIn Help if a label differs.
3. Open your profile in the LinkedIn app on your phone. Check that the headline is readable in full, the About paragraphs are short, and the links work.
4. If something is cut off or hard to read, shorten it in `linkedin.md` first, commit, then paste it again.

## Check your work

- `linkedin.md` holds two headline options.
- It has an About section of three paragraphs with at least two links.
- It has three short outreach messages (advice, referral, thank you), and each makes one specific request.

## Clean up

None. Keep `linkedin.md` in `career-kit` and update it whenever your projects or target role change.
