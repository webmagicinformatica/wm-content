# Small diffs and clean history: committing AI work with Git

An agent has been working for twenty minutes. It fixed the bug you asked about, but it also reformatted two files, renamed a helper and added a test you have not read yet. Now you have one giant change. If something breaks next week, which part caused it? And how do you undo only that part?

Git already has everything you need to keep AI work reviewable and easy to undo. The habits matter more with an assistant, because it can change many files in seconds.

## One task per branch, from a clean start

- **One task, one branch.** Create a branch before you start the agent, for example `git switch -c fix/total-rounding`. If the work goes wrong, you can throw the branch away and `main` is untouched.
- **A clean working tree first.** Run `git status` before you start. If it lists changes, commit or stash them. Then everything Git shows afterwards is the agent's work, and nothing of yours gets mixed in or lost.

## Stage hunk by hunk with git add -p

`git add .` stages everything the agent touched, including the changes you never asked for. `git add -p` (short for `--patch`) shows each hunk, one block of changed lines, and asks what to do with it:

```bash
git add -p
```

For each hunk, Git asks `Stage this hunk?` and offers keys. The ones you need most:

| Key | Meaning |
|---|---|
| `y` | stage this hunk |
| `n` | skip it for now |
| `s` | split it into smaller hunks, when possible |
| `e` | edit the hunk by hand |
| `q` | quit; nothing else is staged |

The exact list varies a little between Git versions; press `?` to see it. This is also a second review: you read every hunk before it goes into a commit. Note that `git add -p` works on files Git already tracks. For a new file the agent created, use `git add <file>` after you have read it, or `git add -N <file>` first so `-p` can show it.

Check what you staged with `git diff --staged` before you commit.

## Small commits after each verified step

Commit after each step that works: one change, tests run, diff reviewed. Small commits pay off later:

- **Reverting** one commit removes one idea, not a whole afternoon of work.
- **Bisecting** (`git bisect`, which finds the commit that introduced a bug by testing commits in between) gives a precise answer when each commit is small.
- **Reviewers** can read the history as a story, one step at a time.

## Commit messages written by you

"AI changes" or "updates" tells nobody anything. Write, or at least check, every message yourself: what changed and why.

```text
Round money half up with Decimal.quantize

money() rounded through float, so 2.675 became 2.67.
```

If the assistant drafts the message, read it against the diff. It may describe what it meant to do rather than what it did.

## Undo quickly

Pick the tool by where the change is:

| Situation | Command | What it does |
|---|---|---|
| Unstaged edits to a file | `git restore <file>` | Puts the file back as it was in the last commit |
| Staged by mistake | `git restore --staged <file>` | Unstages, keeps the edit |
| Want to set work aside | `git stash` (`-u` includes new files) | Saves changes and cleans the tree; `git stash pop` brings them back |
| Bad commits, not pushed | `git reset --hard <good-commit>` | Moves the branch back and discards later changes |
| Bad commit, already pushed | `git revert <commit>` | Adds a new commit that undoes it, without rewriting shared history |

`git reset --hard` deletes uncommitted work for good, so run `git status` first. New files an agent created are untracked, and `git restore` leaves them alone: `git clean -n` lists them and `git clean -f` deletes them.

Several agents also offer their own checkpoints or a rewind command. They are useful inside a session, but Git is the record that lasts.

## A worked example

An agent fixed the rounding bug and also reformatted `csv_import.py`. You want only the fix:

```bash
git switch -c fix/total-rounding
# ... the agent works ...
git status
git add -p                    # y for the fix hunks, n for the reformatting
git diff --staged
python -m pytest
git commit -m "Round money half up with Decimal.quantize"
git restore shoplite/csv_import.py   # drop the reformatting
```

One clear commit goes in, and the change you didn't ask for is gone.

## Saying that an AI helped

Some teams and open-source projects ask you to disclose AI assistance. Follow their rule. Common forms are a trailer line at the end of the commit message, or a note in the pull request description. Git can add a trailer for you, for example `git commit --trailer "Assisted-by: GitHub Copilot"`; use the exact wording your project asks for. Disclosure does not move responsibility: you are still the author of record.

## Try it

1. In a terminal, create a scratch repository:

   ```bash
   mkdir undo-demo && cd undo-demo && git init
   printf 'a\nb\nc\nd\ne\nf\ng\nh\ni\nj\n' > notes.txt
   git add notes.txt && git commit -m "Add notes"
   ```

2. Change the first and the last line: `sed -i '1s/a/A/; 10s/j/J/' notes.txt`.
3. Run `git add -p`. Answer `y` for the first hunk and `n` for the second.
4. Run `git commit -m "Capitalise the first line"`, then `git diff`: only the last line is still changed.
5. Run `git restore notes.txt` and `git status`: the tree is clean.
6. Run `git revert --no-edit HEAD` and `git log --oneline`: a new commit undoes the first one, and the first line is `a` again.
7. Clean up: `cd ..` and `rm -rf undo-demo`.

## Common mistakes

- Running `git add .` after an agent session and committing changes nobody read.
- Starting an agent on a dirty working tree, then losing track of which changes were yours.
- Using `git reset --hard` or a force push on a branch others already pulled, instead of `git revert`.
- Accepting an AI-written commit message without checking it against the diff.

## Key terms

- **Working tree**: the files on disk, including changes not yet committed.
- **Hunk**: one block of changed lines in a diff.
- **Staging area**: the set of changes the next commit will contain.
- **Revert**: a new commit that undoes an earlier one.
- **Trailer**: a `Key: value` line at the end of a commit message.
