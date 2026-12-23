# Agent mode in the IDE: the edit, run and fix loop

A test fails on your branch. You could open the test, read the error, find the function, change it and run the tests again. Or you could describe the goal to an agent in your editor and watch it do those same steps, asking you before it runs anything. This page explains what an IDE agent does, how its loop works, how to keep control with approvals and review, and which tasks suit it.

## What an IDE agent does

Chat answers a question with text. An **agent** works toward a goal by calling tools in a loop. In an editor (an IDE, integrated development environment), an agent can:

- **read files** in your workspace and search the code;
- **plan** the steps it will take;
- **edit several files** in one task;
- **run terminal commands**, such as your test command;
- **read the output** and try again when something still fails.

Examples you will meet: the agent in GitHub Copilot Chat in VS Code (pick **Agent** from the mode list in the Chat view) and the agent in Grok Build (formerly Cursor). Other IDEs have similar modes. Menus and names change often, so check each tool's official documentation.

## The edit, run and fix loop

| Step | What the agent does |
|---|---|
| Read | Opens the files and errors that matter |
| Plan | Decides what to change |
| Edit | Changes one or more files |
| Run | Runs tests or another command, **after your approval** |
| Read output | Checks the result; if it still fails, plans again |

The loop ends when the goal is met, when the agent needs your input, or when you stop it. Every pass costs time and part of your plan's allowance, so a clear goal with a clear check (for example "all tests pass") keeps the loop short.

## Approvals and auto-approve

By default the agent **asks before it runs a terminal command**. You see the exact command and choose to allow or skip it. Read it before you allow it: a command runs with your user's rights.

Editors also offer **auto-approve settings**. They let some or all commands run without asking. That saves clicks, but it also removes the moment where you catch a wrong command. If you use auto-approve:

- keep it **narrow**: a short list of safe commands, such as running the tests, not every command;
- never auto-approve commands that delete files, push code or touch credentials;
- keep the stop button in reach; you can stop the agent at any time.

## Reviewing the changes

An agent's edits are a proposal until you accept them.

- **The diff view** shows each changed file, line by line.
- **Keep or undo per file.** VS Code lists the files the agent changed and lets you keep or undo each one. Undo anything you don't understand.
- **Checkpoints** record the state of your files at each step of the chat. Restoring a checkpoint rolls the files back to that point, which is useful when the agent went the wrong way.
- **Run the tests yourself** after you review. Don't rely only on the agent's summary.

Git is your second safety net: start on a branch, and you can always compare with `git diff` or throw the work away.

## Good and poor tasks

| Good for an agent | Poor for an agent |
|---|---|
| A failing test to fix | A vague goal ("make it better") |
| A small feature with tests | A big redesign across the system |
| A mechanical refactor (rename, move, update calls) | A change with no way to check it |

A good task has a clear finish line the agent can check by itself, usually a test command. A poor task leaves the agent guessing, and every guess is another loop.

## Limits

Agent requests use your plan's allowance. GitHub Copilot counts usage in **AI credits** since June 2026, and inline completions don't use credits. Copilot Free includes a limited agent mode with monthly limits. Plans and limits change, so check the current plan documentation for your tool.

## Worked example: fixing a failing test

In a small Python project, `python -m pytest` shows one failing test for a rounding function. You switch Copilot Chat to Agent mode and write:

```text
Find and fix the cause of the failing test in tests/test_pricing.py.
Don't change the tests. Explain the cause in one sentence.
```

A typical run looks like this:

1. **Read.** The agent opens the test and the function it calls.
2. **Run.** It asks to run `python -m pytest`. You read the command and allow it.
3. **Edit.** It changes the function in one file.
4. **Run again.** It asks to run the tests again. You allow it, and they pass.
5. **Report.** It explains the cause and lists the changed file.

You then open the diff, check that only the function changed and no test was touched, keep the file and run the tests yourself:

```bash
python -m pytest
git diff
```

## Try it

You need a repository with a test suite and an editor with an agent mode (for example VS Code with GitHub Copilot).

1. Create a branch: `git switch -c try/agent-loop`.
2. Run your tests and pick one small, checkable task, such as a failing test or a missing test for one function.
3. Open the Chat view and switch to Agent mode.
4. Describe the goal, the check ("the tests pass") and one limit ("don't change other files").
5. Read each command before you allow it. Skip any you don't want.
6. Review the diff file by file; keep or undo each file. Run the tests yourself.
7. Clean up: if you don't want the result, discard the changes with `git restore .` (and delete any new files the agent created; `git status` lists them), then switch back with `git switch -` and delete the branch with `git branch -D try/agent-loop`.

## Common mistakes

- Giving a vague goal with no check, then accepting whatever the agent stops on.
- Turning on auto-approve for every command to save clicks.
- Clicking keep on every file without reading the diff.
- Letting the agent change a test so that it passes, instead of fixing the code.
- Forgetting that each agent request uses part of the plan's allowance.

## Key terms

- **IDE agent**: an assistant in your editor that reads files, edits them and runs commands in a loop toward a goal.
- **Agent loop**: read, plan, edit, run, read the output, and repeat until done.
- **Approval**: your yes or no before the agent runs a command.
- **Auto-approve**: a setting that lets listed commands, or all commands, run without asking.
- **Checkpoint**: a saved state of your files at a step of the chat, which you can restore.
- **AI credits**: the unit GitHub Copilot uses to count usage since June 2026.
