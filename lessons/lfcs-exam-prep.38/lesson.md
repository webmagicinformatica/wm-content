# Git for system administrators: clone, commit, branch and push

On Friday someone changed a configuration file, and on Monday a service will not start. Nobody remembers what the file looked like before. If that folder had been a Git repository, one command would show you the exact lines that changed, who changed them and why. That is the reason administrators use Git, and the reason the LFCS exam lists "basic Git operations" under Essential Commands. Git is installed on every exam host.

## Why admins use Git

- **Configuration history**: every change to files such as nginx or Netplan configs is recorded, and you can go back to any earlier version.
- **Runbooks and scripts**: the team's procedures and helper scripts live in one place that everyone can update.
- **Infrastructure as code**: playbooks, unit files and templates are reviewed and versioned like software.

## Set up and get a repository

Git records a name and an email address in every commit. Set them once per user; they are stored in `~/.gitconfig`:

```bash
git config --global user.name "Lab Admin"
git config --global user.email admin@example.com
git config --global --list
```

To start tracking a folder, run `git init` inside it. To copy an existing repository, use `git clone`. The source can be one of several kinds:

| Source | Example |
|---|---|
| HTTPS | `git clone https://git.example.com/team/configs.git` |
| SSH (short form) | `git clone node2:/srv/git/configs.git` |
| SSH (URL form) | `git clone ssh://ubuntu@node2/srv/git/configs.git` |
| Local path | `git clone /srv/git/configs.git /tmp/configs` |

A **bare repository** has no working files, only the history. It is the shared copy that everyone pushes to. Create one with `git init --bare --initial-branch=main /srv/git/configs.git`, and reach it over SSH with the same keys you already use for `ssh`.

## The everyday cycle

Git has three places: the **working tree** (your files), the **staging area** (what goes into the next commit) and the **repository** (the saved history).

```bash
git status                 # what changed, what is staged
git diff                   # unstaged changes, line by line
git add motd.txt           # stage a file
git diff --staged          # what the next commit will contain
git commit -m "Add motd"   # save a snapshot with a message
git log --oneline          # one line per commit
```

The order matters: edit, `add`, `commit`, and only then `push`. A file you edited but did not add is not in the commit.

## Branches and merging

A **branch** is a movable name for a line of commits. Work on a branch keeps `main` clean until the change is ready.

```bash
git branch                 # list branches, * marks the current one
git switch -c feature      # create and switch (older form: git checkout -b feature)
git switch main            # go back
git merge feature          # bring feature's commits into main
```

If `main` has no new commits since you branched, the merge is a **fast-forward**: Git just moves `main` forward. If both branches changed the same lines, you get a **conflict**. Git marks the file like this:

```text
<<<<<<< HEAD
Maintenance: Saturdays
=======
Maintenance: Sundays
>>>>>>> feature
```

Edit the file so it holds the text you want, delete the three marker lines, then `git add` the file and run `git commit` to finish the merge.

## Remotes: push, pull and fetch

A **remote** is a named link to another copy of the repository. `git clone` creates one called `origin` for you.

```bash
git remote -v                                   # list remotes and their URLs
git remote add origin node2:/srv/git/configs.git  # only for a repo made with git init
git push -u origin main                         # send main and remember the link
git pull                                        # fetch and merge the remote's new commits
git fetch                                       # download new commits without merging
```

After `push -u` once, a plain `git push` or `git pull` on that branch knows where to go.

## Undoing changes

| Goal | Command |
|---|---|
| Throw away an unstaged edit | `git restore motd.txt` |
| Unstage a file, keep the edit | `git restore --staged motd.txt` |
| Undo the last local commit, keep the changes | `git reset --soft HEAD~1` |
| Undo a commit that is already pushed | `git revert <commit>` |

`git reset` rewrites history, so use it only on commits you have not pushed. `git revert` adds a new commit that reverses an old one, which is safe on a shared branch. A `.gitignore` file lists patterns, such as `*.bak` or `secrets/`, that Git should never track.

## Worked example

node2 holds a bare repository. On node1 you clone it, change a file on a branch, merge and push:

```bash
git clone node2:/srv/git/configs.git
cd configs
git switch -c feature
echo "Maintenance: Sundays 02:00 UTC" >> motd.txt
git add motd.txt
git commit -m "Add maintenance window"
git switch main
git merge feature
git push
git log --oneline --graph --all
```

The last command draws the commits as a graph, with `main`, `feature` and `origin/main` all pointing at the new commit.

## Try it

On any Linux machine with Git:

1. Create a bare repository: `git init --bare --initial-branch=main /tmp/demo.git`.
2. Clone it: `git clone /tmp/demo.git /tmp/demo`, then `cd /tmp/demo`.
3. Create `notes.txt`, then `git add notes.txt` and `git commit -m "First"`.
4. Run `git push -u origin main`, then `git log --oneline`.
5. Run `git switch -c test`, edit the file, commit, switch back to `main` and `git merge test`.
6. Clean up: `rm -rf /tmp/demo /tmp/demo.git`.

## Exam tips

- Set `user.name` and `user.email` first; a commit without an identity can fail and waste time. (EC)
- Read the task for the exact branch name and remote URL, and check with `git branch` and `git remote -v` before you push. (EC)
- After pushing, prove it: `git log --oneline origin/main` or a fresh clone into a temporary folder. (EC)
- Use `git revert` for a pushed commit; `git reset --hard` throws work away. (EC)
- `man git-merge`, `man git-revert` and `man gitignore` are all available in the exam. (EC)

## Key terms

- **Repository**: a folder plus its full history of commits.
- **Commit**: a saved snapshot with an author, a date and a message.
- **Staging area**: the list of changes that the next commit will contain.
- **Branch**: a movable name for a line of commits.
- **Remote**: a named link, such as `origin`, to another copy of the repository.
- **Bare repository**: a repository with history but no working files, used as the shared copy.
