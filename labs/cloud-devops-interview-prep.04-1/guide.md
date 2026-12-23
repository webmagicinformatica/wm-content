# Lab: Publish your portfolio site with GitHub Pages

**Goal:** Publish a simple portfolio site at `https://<your-username>.github.io` with your name, target role, a short About and a Projects list that links to your GitHub profile and repositories.

**Where and cost:** A new public repository on github.com, in a browser. Allow about 15 minutes, including a few minutes for the first deployment. GitHub Pages is free for public repositories.

## Before you start

- Sign in to github.com and note your exact username, as you did for the profile README.
- Open `linkedin.md` in `career-kit` in another tab. You can reuse your headline and About text.
- The site is public. Don't put your phone number, home address or date of birth on it.

## Step 1: Create the repository

1. Select **+** (top right) **> New repository**.
2. Fill in the form:
   - **Owner:** your personal account.
   - **Repository name:** `<your-username>.github.io`, all in lowercase. If your username is `Asha-Dev`, type `asha-dev.github.io`.
   - **Description:** `My portfolio site`
   - **Visibility:** **Public**
   - **Add README:** turn it on.
3. Select **Create repository**.

The name matters: a repository named `<your-username>.github.io` publishes at the root address `https://<your-username>.github.io`, not under a sub-path.

## Step 2: Add the site content

1. In the new repository, select **Add file > Create new file**.
2. **Name your file:** `_config.yml`
3. Paste this, changing the title to your name:

   ```yaml
   title: Asha Rao
   description: DevOps engineer in training
   theme: minima
   header_pages:
     - index.md
   ```

   `minima` is a simple theme that GitHub Pages supports and that works well on phones. `header_pages` keeps the menu to your home page, so the repository's README doesn't show up as a page link.

4. Select **Commit changes...**, enter **Commit message:** `Add site config`, keep **Commit directly to the `main` branch**, and select **Commit changes**.
5. Select **Add file > Create new file** again. **Name your file:** `index.md`
6. Paste this template and replace every detail with your own:

   ```markdown
   ---
   layout: default
   title: Home
   ---

   # Asha Rao

   **Target role:** DevOps engineer | Linux, Docker, GitHub Actions, Python

   ## About

   I work in IT support, where I troubleshoot Linux servers and automate routine tasks with Bash.
   I'm moving into DevOps and building projects that show how I test, ship and run software.

   ## Projects

   - [devops-portfolio-app](https://github.com/asha-dev/devops-portfolio-app): a containerised Flask app with a GitHub Actions pipeline that publishes to GitHub Container Registry (in progress)
   - More projects are on my [GitHub profile](https://github.com/asha-dev)

   ## Contact

   - GitHub: [asha-dev](https://github.com/asha-dev)
   - LinkedIn: [your profile](https://www.linkedin.com/in/your-custom-url)
   ```

   Replace `asha-dev` with your username in every link, and the LinkedIn URL with yours (or delete that line).

7. Select the **Preview** tab to check the text, then **Commit changes...** with **Commit message:** `Add home page`, and select **Commit changes**.

## Step 3: Publish from the main branch

1. In the repository, select **Settings**, then **Pages** in the left sidebar (under **Code and automation**).
2. Under **Build and deployment**:
   - **Source:** **Deploy from a branch**
   - **Branch:** `main` and `/ (root)`
   - Select **Save**. For a `<your-username>.github.io` repository these may already be set.
3. Select the **Actions** tab. A workflow run called **pages build and deployment** appears. Wait until it shows a green tick; this usually takes a minute or two.
4. Go back to **Settings > Pages**. The top of the page now says that your site is live, with the address `https://<your-username>.github.io` and a **Visit site** button.

If the run fails, open it and read the first error. A common cause is a mistake in `_config.yml`, such as a tab instead of spaces. Fix the file, commit, and a new run starts automatically.

## Step 4: Check it on your laptop and phone

1. Select **Visit site**, or open `https://<your-username>.github.io` yourself.
2. Check that your name, target role, About and Projects appear, and that every link opens the right page. Links to projects you haven't built yet will show GitHub's 404 page until you create them; that is expected for now.
3. Open the same address on your phone. The text should fit the screen with no sideways scrolling.
4. If something looks wrong, edit `index.md` on github.com (pencil icon), commit, and wait for the next **pages build and deployment** run to finish before you reload. Your browser may cache the old page, so reload fully if a change doesn't appear.
5. Optional: add the site link to your profile README's Projects list, your LinkedIn Featured section and your resume.

## Check your work

- `https://<your-username>.github.io` loads on your laptop and phone.
- It shows your name, target role, About and a Projects list.
- It links to your GitHub profile and your project repositories.

## Clean up

None: the site is your portfolio, so keep it. To remove it later, delete the repository (**Settings > General > Danger Zone > Delete this repository**), and the site goes offline.
