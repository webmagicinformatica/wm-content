# Release branches and Git worktrees: parallel work for people and coding agents

You are halfway through a feature when a customer on version 1.4 reports a bug. You stash your changes, switch branches, wait for the dependencies to reinstall, fix the bug, switch back and hope nothing was lost. Now imagine two coding agents also working in the same folder. A clear branching strategy and Git worktrees remove most of that pain.

## Three strategies

- **Feature branches**: each piece of work gets its own branch from `main`, for example `feature/order-export`, and returns through a pull request. Simple and widely used.
- **Release branches**: when a version is ready, you cut a branch such as `release/1.4`. Only fixes go into it, while `main` moves on to the next version. Fix a bug on `main` first, then **cherry-pick** the commit into each supported release branch, so the fix isn't lost from the next release.
- **Trunk-based development**: everyone merges small changes to `main` at least daily, using **short-lived branches** of a day or two. Unfinished features hide behind **feature flags**, so `main` is always releasable.

A cherry-pick copies one commit onto another branch:

```bash
git switch release/1.4
git cherry-pick -x 3f2a9c1
```

The `-x` option adds a line to the message that records the original commit, which helps traceability.

## Choosing a strategy

| Question | Points to |
|---|---|
| Do you release many times a day from one version? | Trunk-based with feature flags |
| Must you support several versions at once, such as 1.4 and 1.5? | Release branches |
| Is the team large, with uneven CI maturity? | Feature branches with strict pull request rules |
| Is your automated testing strong and fast? | Shorter branches, closer to trunk-based |

Many teams combine them: short-lived feature branches, trunk-based merging to `main`, and release branches only for versions that customers still run.

## Git worktrees

A **worktree** is an extra working folder attached to the same repository. Each worktree has its own checked-out branch, its own staged changes and its own files, but all of them share one object store and one set of branches.

```bash
git worktree add ../app-hotfix release/1.4
git worktree list
git worktree remove ../app-hotfix
git worktree prune
```

- `git worktree add ../app-hotfix release/1.4` creates the folder `../app-hotfix` with `release/1.4` checked out, ready for you to cherry-pick a fix that is already on `main`. Your feature work in the main folder is untouched.
- `git worktree add -b fix/login ../app-login main` creates a new branch from `main` in a new folder.
- `git worktree list` shows every worktree, its path and its branch.
- `git worktree remove` deletes a worktree folder; it refuses if there are uncommitted changes unless you add `--force`.
- `git worktree prune` cleans up records of worktrees whose folders were deleted by hand.

Because the objects are shared, a new worktree is quick to create and uses far less disk than a second clone.

## Why worktrees matter with agents

When several agents work on one clone in the same folder, they overwrite each other's edits. With worktrees:

- each agent session works in **its own folder and branch**, so edits never clash;
- a person can keep working in the main folder while an agent works in another;
- each result comes back through a normal pull request.

VS Code can start a background agent session in its own worktree, so you can run several sessions in parallel and review each one separately. Copilot cloud agent gets the same isolation in a different way: it runs in its own environment on GitHub and works on a `copilot/` branch.

## Limits to know

- **One branch, one worktree.** A branch can be checked out in only one worktree at a time. Git refuses a second checkout unless forced, and forcing it causes confusion.
- **Files only.** Worktrees isolate files, not ports, databases, services or credentials. Two sessions that both start a dev server on the same port will collide.
- **Not a security boundary.** An agent in a worktree can still read other folders and use your credentials. Limit what it may run and reach with its own settings.
- **Clean up.** Remove finished worktrees with `git worktree remove`, and run `git worktree prune` after deleting folders by hand.

## Naming and branch rules

Make names match the strategy, so rules can target them:

- `feature/*` and `fix/*` for short-lived work, deleted after merge;
- `release/*` for supported versions, protected so only reviewed pull requests can change them;
- `copilot/*` for agent work, which branch rules can treat differently.

In Azure Repos, branch policies can apply to a folder such as `release/*`. In GitHub, rulesets target branches by pattern.

## Try it

1. In any test repository, create a branch: `git branch release/1.0`.
2. Run `git worktree add ../demo-release release/1.0` and open the new folder.
3. Make and commit a small change there, then run `git worktree list` from the original folder.
4. Clean up: `git worktree remove ../demo-release` and `git branch -D release/1.0`.

## Exam tips

- Release branches support several live versions; cherry-pick fixes between them and `main`.
- Trunk-based development needs short-lived branches and feature flags.
- A branch can be checked out in only one worktree at a time.
- Worktrees isolate files, not runtime resources or permissions.
- Clean up with `git worktree remove` or `git worktree prune`.

## Key terms

- **Release branch**: a branch for one version that receives only fixes.
- **Cherry-pick**: copying a single commit onto another branch.
- **Feature flag**: a setting that turns a feature on or off without a deployment.
- **Worktree**: an extra working folder that shares one repository's objects and branches.
