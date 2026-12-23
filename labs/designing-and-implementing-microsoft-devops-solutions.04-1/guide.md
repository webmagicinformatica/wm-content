# Lab: Protect main in Azure Repos and GitHub, then send a change through both

## Goal

Protect the `main` branch with Azure Repos branch policies and a GitHub ruleset, then see each platform block a change until its rules are met.

## Where and cost

- Your free Azure DevOps organization and GitHub account, in the browser.
- About 30 minutes. Nothing here costs money.

## Before you start

Continue with `az401-lab` and `az401-app` from the earlier labs. You need Project Administrator in Azure DevOps and admin rights on the GitHub repository. A second account (a friend's, or a second test account) helps with approvals but isn't required.

## Import the repository into Azure Repos

1. In `az401-lab`, go to **Repos > Files**. Open the repository list at the top and select **Import repository**.
2. Set **Repository type** to **Git**, paste the clone URL `https://github.com/<your-account>/az401-app.git` and set **Name** to `az401-app`. Select **Import**.
3. When the import finishes, the files from GitHub appear.

## Add branch policies on main

1. Go to **Repos > Branches**, find `main`, select **More options (...)** > **Branch policies**.
2. Turn on **Require a minimum number of reviewers**. Set **Minimum number of reviewers** to `1` and leave **Allow requestors to approve their own changes** cleared.
3. Turn on **Check for linked work items** and choose **Required**.
4. Turn on **Check for comment resolution** and choose **Required**.
5. Turn on **Limit merge types** and keep only **Squash merge** selected.
6. The policies save as you change them.

## Send a change through Azure Repos

1. Go to **Repos > Files**, open `README.md`, select **Edit**, add a line, then **Commit**. In the commit dialog, change the branch name to `readme-policy` (a new branch, because `main` now refuses direct pushes), keep **Create a pull request** selected and select **Commit**. A pull request form opens.
2. Select **Create**. On the pull request, select **Complete**. The button is unavailable, and the **Policies** panel lists what's missing: a reviewer and a linked work item.
3. Under **Work items**, select **+** and link one of your user stories.
4. Add a comment on a line of the change with **+ Add comment**, then mark it **Resolved**.
5. If you have a second account, ask it to **Approve**. Otherwise, approve it yourself and see that the policy still isn't met, because requestors can't approve their own changes. To finish the lab alone, temporarily select **Allow requestors to approve their own changes** in the reviewer policy, then clear it again after you complete the pull request.
6. When all required policies pass, select **Complete**; the only merge type offered is **Squash commit**.

## Create a ruleset in GitHub

1. In `az401-app`, go to **Settings > Rules > Rulesets** and select **New ruleset > New branch ruleset**.
2. Set:
   - **Ruleset name:** `protect-main`
   - **Enforcement status:** **Active**
   - **Target branches:** **Add target > Include default branch**
3. Under **Branch rules**, select:
   - **Restrict deletions** (on by default)
   - **Require a pull request before merging**, with **Required approvals** set to `1`
   - **Block force pushes** (on by default)
   - **Automatically request Copilot code review**, if your plan shows this option
4. Select **Create**.

## Open a pull request in GitHub

1. Edit `README.md` in the browser, choose **Create a new branch for this commit and start a pull request**, name the branch `ruleset-test` and select **Propose changes**, then **Create pull request**.
2. Scroll to the merge box. It shows **Review required** with one approving review needed, and **Merging is blocked**. If you enabled automatic Copilot code review, Copilot appears as a requested reviewer.
3. Leave the pull request open, or close it without merging.

## Check your work

- The Azure Repos pull request could only be completed after a linked work item, resolved comments and an approval, as a squash merge.
- The GitHub merge box lists the `protect-main` requirements.

## Clean up

Keep the branch policies and the ruleset: later labs use them. Close any open test pull requests if you like. Nothing here costs money.
