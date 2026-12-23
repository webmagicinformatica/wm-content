# Git hooks that check code: pre-commit, commit-msg and server-side checks

A developer commits a file with an API key in it, pushes, and the key is in the repository's history within seconds. A linter would have caught the badly formatted code too, but it only ran in CI ten minutes later. Git hooks move those checks to the moment of the commit, on the developer's own machine, before anything leaves it.

## What a Git hook is

A **hook** is a script that Git runs at a fixed point in its work. Client-side hooks live in `.git/hooks` in each clone. Git ships sample files there ending in `.sample`; a hook runs when a file has the exact hook name and is executable.

The three hooks that check code:

| Hook | When it runs | Typical checks |
|---|---|---|
| `pre-commit` | Before Git creates the commit | Linters, formatters, secret scanners |
| `commit-msg` | After you write the message; Git passes the message file path as the first argument | Message format, such as Conventional Commits |
| `pre-push` | Before Git sends commits to the remote | Unit tests, slower checks |

If the script exits with a **non-zero** status, Git stops the operation and prints the script's output. Exit with zero and Git carries on.

## Sharing hooks with the team

The `.git` folder is never committed, so hooks in `.git/hooks` stay on one machine. Two common ways to share them:

- **`core.hooksPath`**: commit the hooks in a folder such as `.githooks`, and each developer runs `git config core.hooksPath .githooks` once.
- **The pre-commit framework**: commit a `.pre-commit-config.yaml` that lists hooks from other repositories, pinned to a release, and each developer runs `pre-commit install`. It downloads the tools and runs them only on the files you staged.

The two don't mix: `pre-commit install` refuses to run when `core.hooksPath` is set.

## Worked example

A `commit-msg` hook in `.githooks/commit-msg` that enforces Conventional Commits:

```sh
#!/bin/sh
pattern='^(feat|fix|docs|refactor|test|chore|ci)(\([a-z0-9-]+\))?: .+'
head -n 1 "$1" | grep -Eq "$pattern" && exit 0
echo "Use a Conventional Commit message, for example: fix(cart): handle empty cart" >&2
exit 1
```

Turn it on:

```bash
chmod +x .githooks/commit-msg
git config core.hooksPath .githooks
```

Now `git commit -m "stuff"` fails with the message, and `git commit -m "fix(cart): handle empty cart"` succeeds.

The same idea with the pre-commit framework, adding a formatter check and the gitleaks secret scanner:

```yaml
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v5.0.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
  - repo: https://github.com/gitleaks/gitleaks
    rev: v8.18.0
    hooks:
      - id: gitleaks
```

Run `pre-commit install`, then `pre-commit autoupdate` to move each `rev` to its latest release. `pre-commit run --all-files` checks the whole repository once, which is useful when you first add a hook.

## Hooks can be skipped

Client-side hooks are a convenience, not a control. Anyone can run `git commit --no-verify` or `git push --no-verify`, delete the hook, or simply never install it. So repeat every check that matters **on the server**, where nobody can skip it:

- **Azure Repos**: a **build validation** branch policy runs your pipeline, with the same lint and test steps, on every pull request.
- **GitHub**: **required status checks** in a ruleset make a workflow pass before merging.
- **Secrets**: **push protection** in GitHub secret scanning (and in GitHub Advanced Security for Azure DevOps) blocks a push that contains a recognised secret, even when the local hook was skipped.

The hook gives fast feedback; the server gives the guarantee.

## Hooks and coding agents

Agents that commit with Git run your hooks too, as long as the hooks are installed where they work. An agent session in your editor uses your clone, so it meets your hooks. For Copilot cloud agent, you can install them in its setup workflow, `.github/workflows/copilot-setup-steps.yml`, so they are present in the agent's environment. Where the agent's commits run them, a failing hook gives it the same quick feedback it gives you. Either way, the server-side checks below are what actually guard the branch.

Keep hooks **fast**: a few seconds for `pre-commit`, and only on staged files. Put slow test suites in `pre-push` or in the pipeline. Slow hooks tempt people, and agents, to use `--no-verify`.

## Try it

1. In a test repository, create `.githooks/commit-msg` with the script above and make it executable.
2. Run `git config core.hooksPath .githooks`.
3. Try `git commit --allow-empty -m "stuff"` and read the error, then `git commit --allow-empty -m "chore: test hook"`.
4. Clean up: `git config --unset core.hooksPath`, delete the `.githooks` folder and reset the test commit if you don't want it.

## Common mistakes

- Forgetting `chmod +x`, so Git silently ignores the hook.
- Expecting hooks in `.git/hooks` to reach teammates through a push.
- Treating a local hook as enforcement and not repeating the check on the server.
- Putting slow test suites in `pre-commit`.

## Exam tips

- `pre-commit` checks staged code, `commit-msg` checks the message, `pre-push` runs before a push; non-zero exit stops the operation.
- Share hooks with `core.hooksPath` or the pre-commit framework.
- `--no-verify` skips client hooks, so enforce with build validation or required status checks.
- Push protection blocks secrets on the server side.

## Key terms

- **Git hook**: a script Git runs at a set point, such as before a commit.
- **core.hooksPath**: a Git setting that points Git at a hooks folder you can commit.
- **Conventional Commits**: a message format such as `fix(cart): handle empty cart`.
- **Push protection**: a server-side check that blocks pushes containing secrets.
