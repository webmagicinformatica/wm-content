# Lab: Cut a release branch, fix it with a hotfix in a Git worktree, and carry the fix back to main

## Goal

Practise a release-branch strategy: protect `release/*` branches, fix a bug on the release line from a second working folder (`git worktree`) without disturbing your work on `main`, and bring the same fix back to `main` with `git cherry-pick`.

## Where and cost

- A local clone of `az401-app` (your computer or Cloud Shell), GitHub and Azure DevOps in the browser.
- About 30 minutes. Nothing here costs money.

## Before you start

- Lab 04-1 is done: `main` is protected by the `protect-main` ruleset in GitHub and by branch policies in Azure Repos.
- Working alone? `protect-main` needs an approval you can't give yourself. Add **Repository admin** to its **Bypass list** (**Settings > Rules > Rulesets > protect-main**) and merge with **Merge without waiting for requirements to be met**.
- Git 2.25 or later (`git --version`).
- Watch the lessons on branching strategies and Git worktree in this section.

## Step 1: Cut the release branch and protect it

1. In your clone:

   ```bash
   git switch main && git pull
   git switch -c release/1.0
   git push -u origin release/1.0
   ```

2. In GitHub, open **Settings > Rules > Rulesets > protect-main**. Under **Target branches** select **Add target > Include by pattern**, enter `release/*` and select **Add Inclusion pattern**, then **Save changes**. Release branches now need a pull request too.
3. In Azure DevOps, open **Project settings > Repositories > az401-app > Policies**. Under **Branch Policies** select **+**, choose **Protect current and future branches matching a specified pattern**, enter `release/*` and select **Create**. Turn on **Require a minimum number of reviewers** (1) and save.

## Step 2: Keep working on main

Simulate unfinished work on `main` that must not ship in 1.0:

```bash
git switch main
git switch -c feature/new-header
echo "Work in progress: new header" > header.txt
git add header.txt && git commit -m "feat: start new header (not for 1.0)"
```

Leave this branch checked out. You're in the middle of something.

## Step 3: Hotfix the release line from a second folder

A bug is reported in 1.0. Instead of stashing your work, add a second working folder on the release branch:

```bash
git fetch origin
git worktree add ../az401-hotfix -b hotfix/1.0.1 origin/release/1.0
git worktree list
```

`git worktree list` shows two folders: your clone on `feature/new-header` and `../az401-hotfix` on `hotfix/1.0.1`. Both share one repository, so commits made in one are visible in the other.

Fix the "bug" in the hotfix folder:

```bash
cd ../az401-hotfix
echo "Support: open an issue in this repository." >> README.md
git commit -am "fix: add support line to README"
git push -u origin hotfix/1.0.1
gh pr create --base release/1.0 --head hotfix/1.0.1 --title "fix: support line (1.0.1)" --body "Hotfix for the 1.0 release line."
```

Merge the pull request into `release/1.0` in GitHub (with the bypass if you're alone). Use **Create a merge commit** or **Squash and merge**; note the commit's short hash on `release/1.0` afterwards:

```bash
git fetch origin
git log origin/release/1.0 --oneline -1
```

## Step 4: Carry the fix back to main

A fix made only on a release branch comes back in the next release as a bug. Cherry-pick it onto a branch from `main`, still from the hotfix folder:

```bash
git switch -c hotfix/1.0.1-to-main origin/main
git cherry-pick -x <hash from step 3>
git push -u origin hotfix/1.0.1-to-main
gh pr create --base main --title "fix: support line (from release/1.0)" --body "Cherry-picked from release/1.0."
```

`-x` adds a line `(cherry picked from commit ...)` to the message, so the two commits can be traced to each other. Merge the pull request.

If you merged with a merge commit in step 3, cherry-pick the fix commit itself (the one with the message `fix: add support line to README`), not the merge commit.

## Step 5: Remove the worktree

```bash
cd ../az401-app        # or the folder name of your main clone
git worktree remove ../az401-hotfix
git worktree list
```

Only your main clone is listed. Your `feature/new-header` work was never touched.

## Check your work

- `release/1.0` and `main` both contain the support line in `README.md`.
- `git log origin/main --grep "cherry picked" --oneline` shows the cherry-picked commit.
- `header.txt` exists only on `feature/new-header`, not on `release/1.0`.
- GitHub's `protect-main` ruleset targets the default branch and `release/*`; Azure Repos has a policy for `release/*`.

## Clean up

Delete the hotfix branches (GitHub offers **Delete branch** after merging). Your clone is still on `feature/new-header`, and Git can't delete the branch you're on, so switch first: `git switch main`, then `git branch -D feature/new-header`. Keep `release/1.0` and the rules if you like. Nothing here costs money.

## Troubleshooting

- **`fatal: 'hotfix/1.0.1' is already checked out`:** a branch can be checked out in only one worktree. Use another branch name or remove the old worktree.
- **Cherry-pick conflict:** edit the conflicting file, then `git add` it and run `git cherry-pick --continue`. `git cherry-pick --abort` returns to where you started.
- **`git worktree remove` refuses:** the folder has uncommitted changes. Commit or discard them, or add `--force` if you're sure.
- **Push to `release/1.0` rejected:** that's the ruleset working. Always change release branches through a pull request.
