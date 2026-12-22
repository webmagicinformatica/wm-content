# The AI coding assistant landscape: completions, chat, agents and cloud agents

You open your editor to fix a small bug. Grey text appears ahead of your cursor and offers to finish the line. A chat panel offers to explain the file. A button offers to let an agent do the whole job. And on GitHub, a colleague has assigned an issue to an AI that will open a pull request by itself.

All of these are called "AI coding assistants", but they are very different tools. Knowing which kind you are using tells you how much it will do on its own, and how carefully you need to check its work.

## What it is and why it matters

An **AI coding assistant** is a tool that uses a large language model to suggest, write or change code. The tools differ mainly in **autonomy**: how many steps the tool takes before you look at the result. A tool that suggests one line is easy to check. A tool that edits twenty files and runs commands needs a different kind of checking.

A simple way to remember the difference: a completion is a colleague finishing your sentence; an agent is a colleague you hand a ticket to. You review both, but differently.

## The four shapes of tool

| Shape | What it does | Who presses the button | Good for |
|---|---|---|---|
| Inline completions | Suggests the next few lines as you type | You, by pressing Tab to accept | Boilerplate and small, predictable code |
| Chat in the editor | Answers questions and proposes code in a side panel | You, by choosing to apply a suggestion | Explaining code, exploring options, small snippets |
| Agent (IDE or terminal) | Reads files, edits several of them, runs commands and tests in a loop | The agent, while you approve its edits and commands | Multi-file changes with a clear goal, fixing failing tests |
| Cloud or background agent | Works on its own branch on a remote machine and opens a pull request | The agent; you decide whether to merge | Well-defined issues you can review as a pull request |

Agents come in two places:

- An **IDE agent** works inside your editor. It shows its edits in the files you have open.
- A **terminal agent** runs from the command line in your repository folder. It can run any command your shell allows, so it works the same with any editor, on a remote server or in a script.

## The autonomy ladder

Put the shapes in order and you get a ladder: completions at the bottom, then chat, IDE agents, terminal agents, and cloud agents at the top.

The higher you go, the more the tool does between your checks. With a completion, you see every line before it exists. With a cloud agent, you may see nothing until a finished pull request arrives. So each step up the ladder needs three things more:

- **Clear instructions**: what to build, and the rules of your repository.
- **Tests**: an objective way to check that the change works.
- **Review**: reading the diff with care before it is merged.

## The main tools by shape

| Tool | Shapes it covers |
|---|---|
| GitHub Copilot | Completions, chat and agent mode in VS Code and other editors; Copilot CLI in the terminal; Copilot cloud agent on paid plans, which takes an assigned issue, works in a cloud environment and opens a pull request |
| Claude Code (Anthropic) | Terminal agent |
| OpenAI Codex | Codex CLI as a terminal agent; Codex cloud for tasks that run remotely |
| Grok Build (formerly Cursor) | An AI-first editor with completions, chat and an agent; Cloud Agents on higher plans |
| Gemini CLI and Antigravity CLI (Google) | Terminal agents |

There are many others, and the list changes quickly. Cursor was renamed Grok Build on 30 November 2026, and GitHub Copilot started counting usage in AI credits in June 2026. Both changes happened within months. So learn the patterns, not the menus, and check each tool's official documentation for current names and features.

## Worked example: one task on every rung

The task: an order line with a quantity of zero should be rejected.

1. **Completion**: you start writing the check yourself, and accept a line or two that the tool suggests.
2. **Chat**: you ask how to validate the field, read the proposed snippet, and apply it if it fits.
3. **Agent**: you describe the goal. The agent finds the class, edits it, adds a test and runs the test suite. You approve its edits and commands along the way.
4. **Cloud agent**: you write the goal in an issue and assign it. The agent works on a branch and opens a pull request. You read the diff, check that the new test really tests the rule, and only then merge.

The same small change carries very different risks on each rung. On the top rung, the pull request is the only place your review happens.

## What stays your job

However much the tool does, these stay with you:

- **Deciding what to build**: the tool can't know what your users or your team need.
- **Owning the design**: you live with it long after the task is closed.
- **Reviewing every change**: the agent writes code; you decide whether it is good.
- **Being accountable for what ships**: whoever typed it, it ships under your name.

## What the research says

Be careful with speed claims, in both directions.

- In a **July 2025 study by METR**, experienced open-source developers working on their own projects were **19% slower** with early-2025 AI tools, while they believed they were faster.
- The **DORA 2025** report describes AI as an **amplifier**: it magnifies how good a team already is, strengths and weaknesses alike.

Speed-ups are real for some tasks and absent or negative for others. A reported speed-up tells you about one group of people, one set of tasks and one set of tools, not about yours. And the quality of the result still depends on review and tests.

## How the labs work

The guided labs use one small private repository, `ai-assist-lab`, in a GitHub Codespace in your browser. It holds a small Python package called `shoplite`, which the labs improve step by step. You use free tiers: GitHub Copilot Free in the editor and GitHub Copilot CLI in the terminal. If you already have Claude Code or Codex CLI, you can use them instead. The patterns are the same.

## Try it

1. List the AI coding tools you use today, or have seen at work.
2. Place each one on the ladder: completion, chat, IDE agent, terminal agent or cloud agent. Some tools sit on several rungs.
3. For each rung, write down who presses the button: you, or the tool.
4. Pick one small task from your own work. Write one sentence on how you would check the result if a cloud agent did it.
5. Clean up: nothing to clean up; you only made notes.

## Common mistakes

- Reviewing an agent's pull request as lightly as a one-line completion.
- Giving an agent a vague goal with no tests to check against.
- Learning one tool's menus by heart instead of the patterns behind them.
- Treating a headline speed-up figure as a promise for your own team.

## Key terms

- **Inline completion**: a suggestion for the next few lines that appears as you type.
- **Agent**: a tool that reads files, edits code and runs commands in a loop towards a goal.
- **Terminal agent**: an agent you start from the command line in your repository.
- **Cloud agent**: an agent that works on a remote machine and on its own branch, and opens a pull request.
- **Autonomy**: how many steps a tool takes before you check the result.
