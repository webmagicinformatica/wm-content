# Lab: Git between two servers

**Goal**

Share a Git repository between your two servers the way a team shares configuration files: a bare repository on node2, a working clone on node1 reached over SSH, a commit on `main`, a change on a `feature` branch merged back, and a fresh clone that proves everything arrived.

**Where and cost**

- **Environment:** your lab servers node1 and node2 (Ubuntu, Multipass on your computer).
- **Time:** about 12 minutes.
- **Cost:** free.

**Before you start**

- Both servers are running (`multipass list` shows them as `Running`).
- From node1, `ssh node2 hostname` prints `node2` without a password, as set up when you built the lab.
- Git is installed on Ubuntu Server by default. If `git --version` reports that the command is not found, run `sudo apt install -y git` (on Rocky Linux: `sudo dnf install -y git`).

## Create the bare repository on node2

1. Open a shell on node1 and go to node2, as in the exam:

   ```bash
   multipass shell node1
   ssh node2
   ```

2. Create a folder for repositories that user `ubuntu` owns, then the bare repository with `main` as its first branch:

   ```bash
   sudo mkdir -p /srv/git
   sudo chown ubuntu:ubuntu /srv/git
   git init --bare --initial-branch=main /srv/git/configs.git
   ```

   Git prints `Initialized empty Git repository in /srv/git/configs.git/`.

3. Check it, then go back to node1:

   ```bash
   ls /srv/git/configs.git
   exit
   ```

   You see `HEAD`, `config`, `hooks`, `objects` and `refs`, but no working files: that is what "bare" means. The prompt shows `node1` again.

## Clone over SSH, commit and push to main

1. On node1, set the identity Git writes into every commit (once per user):

   ```bash
   git config --global user.name "Lab Admin"
   git config --global user.email admin@example.com
   ```

2. Clone the repository over SSH:

   ```bash
   cd ~
   git clone node2:/srv/git/configs.git
   cd configs
   ```

   Git prints `Cloning into 'configs'...` and the warning `You appear to have cloned an empty repository.` That is expected.

3. Add a file and commit it:

   ```bash
   echo "Welcome to the LFCS lab" > motd.txt
   git status
   git add motd.txt
   git commit -m "Add motd"
   ```

   `git status` lists `motd.txt` under `Untracked files`. The commit prints `[master (root-commit) ...] Add motd` (or `[main (root-commit) ...]`, depending on your Git settings); the next step makes sure the branch is called `main`.

4. Check the branch name, then push:

   ```bash
   git branch --show-current
   git push -u origin main
   ```

   It prints `master` or `main`. Over SSH, Git often cannot learn the branch name of an empty repository, so it uses `master`. In that case, rename the branch before you push, with `git branch -M main`. The push ends with `* [new branch]      main -> main` and `branch 'main' set up to track 'origin/main'`.

## Branch, merge and push again

1. Create a branch called `feature`, switch to it, and change the file:

   ```bash
   git switch -c feature
   echo "Maintenance window: Sundays 02:00 UTC" >> motd.txt
   git diff
   git commit -am "Add maintenance window"
   ```

   `git switch` prints `Switched to a new branch 'feature'`. `git diff` shows the new line with a `+`. The `-a` option stages changes to files Git already tracks, so no separate `git add` is needed here.

2. Merge the branch into `main` and push:

   ```bash
   git switch main
   git merge feature
   git push
   ```

   The merge reports `Fast-forward`, because `main` had no new commits of its own. The push shows `main -> main`.

3. Look at the history:

   ```bash
   git log --oneline --graph --all
   ```

   You see two commits. The newest one is labelled `HEAD -> main, origin/main, feature`.

4. Optional: push the branch too, so it exists on node2 as well, with `git push origin feature`.

## Prove it with a fresh clone

1. Clone again into a new folder:

   ```bash
   git clone node2:/srv/git/configs.git /tmp/check
   cd /tmp/check
   git log --oneline
   cat motd.txt
   ```

   `git log --oneline` prints two lines, `Add maintenance window` and `Add motd`. `cat` shows both lines of the file, including the maintenance window.

**Check your work**

On node1, run:

```bash
git -C /tmp/check log --oneline
grep Maintenance /tmp/check/motd.txt
```

The lab is done when `git log --oneline` in `/tmp/check` shows both commits and `motd.txt` holds the line added on the `feature` branch. If the second commit is missing, go back to `~/configs`, run `git status` and `git log --oneline origin/main`, and push again.

**Clean up**

Delete the check clone on node1:

```bash
cd ~
rm -rf /tmp/check
```

Keep the bare repository `/srv/git/configs.git` on node2 and your clone in `~/configs` on node1: the final mock exam can use them.
