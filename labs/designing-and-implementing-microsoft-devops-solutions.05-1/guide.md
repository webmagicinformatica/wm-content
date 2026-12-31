# Lab: Add a pre-commit hook, recover lost work and remove a file from history

## Goal

Block bad commits with a shared Git hook, bring back a deleted branch with the reflog, remove a file from a branch's history, and tag a release.

## Where and cost

- Your own computer (or a GitHub codespace) with Git, Python 3 and VS Code, plus your GitHub account.
- About 25 minutes. Nothing here costs money.
- Use **fake values only**. If a real secret ever leaks, revoke and rotate it first; rewriting history comes second.

## Before you start

Work in a local clone of `az401-app` from the earlier labs, on an up-to-date `main`:

```bash
cd az401-app
git switch main
git pull
```

## Add a shared pre-commit hook

1. Create the hook file `.githooks/pre-commit`:

   ```bash
   #!/bin/sh
   # Block commits that contain the marker TODO-SECRET in staged files.
   # .githooks is skipped, because this script itself contains the marker.
   if git diff --cached -U0 -- . ':(exclude).githooks' | grep -q 'TODO-SECRET'; then
     echo "pre-commit: staged changes contain TODO-SECRET. Remove it and try again."
     exit 1
   fi
   exit 0
   ```

2. Make it executable and tell Git to use the folder:

   ```bash
   chmod +x .githooks/pre-commit
   git config core.hooksPath .githooks
   ```

3. Prove it blocks a commit:

   ```bash
   echo "api_key = TODO-SECRET" > config.txt
   git add config.txt
   git commit -m "Add config"
   ```

   Git prints the hook's message and makes no commit.
4. Unstage and delete the file, then commit the hook itself so the team shares it:

   ```bash
   git restore --staged config.txt && rm config.txt
   git add .githooks/pre-commit
   git commit -m "Add shared pre-commit hook"
   git push
   ```

   If your ruleset blocks direct pushes to main, push to a branch and merge it by pull request instead. Each developer still runs `git config core.hooksPath .githooks` once.

## Recover a deleted branch

1. Create a branch with a commit, then delete it:

   ```bash
   git switch -c experiment
   echo "idea" > idea.txt
   git add idea.txt && git commit -m "Try an idea"
   git switch main
   git branch -D experiment
   ```

2. Find the lost commit:

   ```bash
   git reflog
   ```

   Look for the line `commit: Try an idea` and copy its short hash, for example `3f2c1ab`.
3. Restore the branch and check it:

   ```bash
   git branch experiment 3f2c1ab
   git log --oneline -1 experiment
   ```

   The output shows `Try an idea`.

## Remove a file from a branch's history

1. Install git-filter-repo: `python3 -m pip install --user git-filter-repo`. If pip refuses because the Python environment is externally managed, use `pipx install git-filter-repo` or your system's package manager instead. Run `git filter-repo --version` to check it works.
2. Commit a fake secret on a scratch branch and push it:

   ```bash
   git switch -c scratch-secret
   echo "password=not-a-real-password" > secrets.txt
   git add secrets.txt
   git commit --no-verify -m "Add secrets file"
   git push -u origin scratch-secret
   ```

3. git-filter-repo works on a fresh clone. Make one with only that branch:

   ```bash
   cd ..
   git clone --single-branch --branch scratch-secret https://github.com/<your-account>/az401-app.git az401-clean
   cd az401-clean
   git filter-repo --path secrets.txt --invert-paths
   ```

4. git-filter-repo removes the `origin` remote as a safety step. Add it back and force-push only the scratch branch:

   ```bash
   git remote add origin https://github.com/<your-account>/az401-app.git
   git push --force origin scratch-secret
   ```

5. Check: `git log --oneline --all -- secrets.txt` prints nothing.

## Tag a release

Back in your original clone:

```bash
cd ../az401-app
git switch main
git tag -a v0.1.0 -m "First practice release"
git push origin v0.1.0
```

The tag appears under **Tags** on the repository page in GitHub.

## Check your work

- The hook blocked the commit that contained `TODO-SECRET`.
- The `experiment` branch is back.
- `secrets.txt` no longer appears in the history of `scratch-secret`.
- Tag `v0.1.0` is on GitHub.

## Clean up

Delete the scratch branch on GitHub and locally, and remove the extra clone:

```bash
git push origin --delete scratch-secret
git branch -D scratch-secret experiment
rm -rf ../az401-clean
```

Keep the hook and the tag.
