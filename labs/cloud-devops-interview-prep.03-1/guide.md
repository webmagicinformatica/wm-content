# Lab: Build your GitHub profile README

**Goal:** Give your GitHub profile a README that tells visitors your target role, the tools you use, what you are building now and where to find your projects. Then pin your best repositories so they appear under it.

**Where and cost:** Your public GitHub profile on github.com, in a browser. Allow about 12 minutes. A public repository on a personal account is free.

## Before you start

- Sign in to github.com and note your exact username. It is shown when you select your profile picture (top right), and it is the last part of `https://github.com/<your-username>`.
- Open your `career-kit` repository in another tab. You will reuse your target role and the top tools from `skills-map.md`.
- Everything in this repository is **public**. Don't add your phone number, home address or anything from `career-kit` you want to keep private.

## Step 1: Create the special repository

1. On github.com, select **+** (top right) **> New repository**.
2. Fill in the form:
   - **Owner:** your personal account.
   - **Repository name:** your username, exactly, with the same spelling. If your username is `asha-dev`, type `asha-dev`. GitHub shows a note that this is a special repository whose README appears on your profile.
   - **Description:** `My GitHub profile`
   - **Visibility:** **Public**. A private repository does not show on your profile.
   - **Add README:** turn it on (a checkbox or a switch, depending on the page version).
3. Select **Create repository**.

You now have `<your-username>/<your-username>` with one file, `README.md`.

## Step 2: Write a short intro

1. In the new repository, select `README.md`, then the pencil icon (**Edit this file**).
2. Replace the content with your own version of this template. Keep it short: a visitor should read it in under a minute.

   ```markdown
   # Hi, I'm Asha

   I'm working towards a **DevOps engineer** role. I like automating builds and deployments
   and making services easy to run.

   **Tools I use:** Linux, Git, Docker, GitHub Actions, Python, Bash

   **What I'm building now:** a containerised Flask app with a CI/CD pipeline that tests,
   builds and publishes an image, then adds monitoring with Prometheus and Grafana.

   ## Projects

   - [devops-portfolio-app](https://github.com/asha-dev/devops-portfolio-app): containerised Flask app with a GitHub Actions pipeline (coming soon)
   - [Portfolio site](https://asha-dev.github.io): my resume and projects in one place (coming soon)

   ## Find me

   - LinkedIn: https://www.linkedin.com/in/your-custom-url
   ```

3. Change the details:
   - The **name** and **target role** from your skills map and plan.
   - **Tools I use:** only tools you can talk about in an interview. Use the same words that appear most often in your `skills-map.md`.
   - **What I'm building now:** one or two lines.
   - Replace `asha-dev` in both links with your username. The links are placeholders for projects you build later; "coming soon" tells visitors that.
   - Replace the LinkedIn URL with yours, or delete the **Find me** section.
4. Select the **Preview** tab to check the formatting.
5. Select **Commit changes...**. In the dialog:
   - **Commit message:** `Write profile intro and projects list`
   - Leave **Commit directly to the `main` branch** selected.
   - Select **Commit changes**.

**Fallback with the GitHub CLI** (for example in a Codespace or on your laptop with `gh` signed in):

```bash
gh repo create "$(gh api user --jq .login)" --public --add-readme --description "My GitHub profile"
gh repo clone "$(gh api user --jq .login)"
```

Then edit `README.md` in the cloned folder, and run `git add README.md`, `git commit -m "Write profile intro and projects list"` and `git push`.

## Step 3: Pin your best repositories

1. Select your profile picture **> Your profile**.
2. Below your README, in the **Popular repositories** or **Pinned** area, select **Customize your pins**.
3. Tick up to six **public** repositories or gists that best show your skills. If you have only a few repositories now, pin what you have; you will add `devops-portfolio-app` and your Pages site when they exist. Don't pin `career-kit`: it is private, so visitors can't open it.
4. Select **Save pins**.
5. Optional: drag the pinned cards to change their order, with your strongest project first.

## Step 4: Check the profile page

1. Open `https://github.com/<your-username>` in a private browser window, where you are not signed in. This is what a recruiter sees.
2. Read it from top to bottom. The README should be the first thing under your name, followed by your pinned repositories.
3. Open it on your phone as well, and check that the text is easy to read and nothing important is cut off.

If the README does not appear, check that the repository name matches your username exactly, that the repository is public, and that the file is named `README.md` in the root.

## Check your work

- Your profile page at `https://github.com/<your-username>` shows the README at the top.
- The README names your target role, the tools you use, what you are building now and a **Projects** list with links.
- Your pinned repositories appear below it.

## Clean up

None: keep the profile README and update it as you finish projects. When `devops-portfolio-app` and your portfolio site go live, remove "(coming soon)" and pin them.
