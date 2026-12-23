# Choosing and setting up your tools: IDE assistants, terminal agents and plans

Your team lead asks a simple question: which AI coding tool should we start with? You find editors, editor plugins, command line agents and a long list of plans, and every vendor's page looks different. You don't need to try them all. You need a sensible starting set, and a short list of things to check before any of it touches work code.

## What it is and why it matters

Most AI coding tools fall into two families: **IDE assistants**, which live in your editor, and **terminal agents**, which run from the command line. Each family is sold in similar plans. Choosing well means picking the family that fits how you work, starting on a plan you can actually use, and, at work, staying inside what your company allows.

## IDE assistants and terminal agents

| | IDE assistants | Terminal agents |
|---|---|---|
| Where they run | Inside your editor | From the command line, in your repository folder |
| Examples | GitHub Copilot in VS Code, JetBrains IDEs and other editors; Grok Build (formerly Cursor), an AI-first editor | Claude Code, Codex CLI, Copilot CLI, Gemini CLI, Antigravity CLI |
| Strong at | Completions and chat while you write and read code; agent mode for changes in the editor | Multi-step tasks across many files and commands; the same tool in any editor, on a remote server or in a script |

The line between them is not sharp. IDE assistants have agent modes, and many terminal agents also offer editor extensions. Pick by how you like to work: if you live in one editor, start there; if you work across editors and servers, or want to script tasks, add a terminal agent.

## Plans in general terms

Most tools are sold in three layers:

- **Free tiers** with monthly limits. When you reach a limit, you wait for the next month or upgrade.
- **Individual paid plans** with higher limits and more features.
- **Business plans** with admin controls and data protections, so a company can decide who uses the tool and what happens to its code.

Prices, limits and plan contents change often. Never rely on a number you remember, or one you read in a blog post. Check each vendor's **current plans page** before you decide.

## The free route used in the labs

The labs use **GitHub Copilot Free**. Within its monthly limits, it includes completions, chat, agent mode in the editor and **Copilot CLI** in the terminal. That is enough to practise every pattern on both families of tool.

Other tools appear in the lessons, but they are optional:

- **Claude Code** has no free plan.
- **Codex**'s free plans cover only its desktop app.
- **Gemini CLI**'s free individual tier ended in June 2026; Google moved those users to **Antigravity CLI**.

If you already pay for Claude Code or Codex CLI, you can use it in the labs instead. Check the current plans page for any of these before you rely on them.

## At work: approved tools, company account

At work, the rules are different:

- Use only the AI tools your company has **approved**.
- Use them through the **company account**, not your personal one, even if a personal plan is quicker to set up.

The reason is data. A business plan changes what data the vendor keeps and who can administer access. With a personal account, your employer has none of those controls, and company code ends up under terms nobody at work agreed to.

## Before you use it at work: a checklist

| Check | Question to ask |
|---|---|
| Languages and IDEs | Does it support the languages and editors your team uses? |
| Privacy terms | What happens to your code and prompts? |
| Admin controls | Can the company manage users and settings? |
| Model choice | Can you choose the model, or is it fixed? |
| Instruction files and MCP | Does it read project instruction files, and does it support MCP (Model Context Protocol), a standard way to connect tools and data? |
| Cost model | How is usage charged, and can you predict it? |

## Worked example: a starting set for one engineer

A sensible starting set: **Copilot Free in VS Code** for completions and chat, plus **Copilot CLI** as a terminal agent. Both run in a GitHub Codespace, so there is nothing to install on your own machine.

Copilot CLI needs Node.js 22 or later. In a terminal:

```bash
# Check Node: Copilot CLI needs 22 or later
node --version

# Install Copilot CLI
npm install -g @github/copilot

# Start it in the repository root
copilot
```

The first time, `copilot` asks whether you trust the folder, and you sign in with the `/login` command. After that, it asks for approval before it uses a tool, such as editing a file or running a command. Answer each prompt yourself, so that you see what it is about to do.

Copilot CLI also accepts a token from the `COPILOT_GITHUB_TOKEN`, `GH_TOKEN` or `GITHUB_TOKEN` environment variable, and a token there normally takes priority over your `/login`. A Codespace sets its own `GITHUB_TOKEN`, but GitHub's documentation makes an exception for it, so your `/login` account is used. Type `/user` to see which account is signed in, and unset `GH_TOKEN` or `COPILOT_GITHUB_TOKEN` in that terminal if you set one for another tool.

If `node --version` shows an older version, run `nvm install 22` where nvm is available, or use the install script described in GitHub's Copilot CLI documentation.

## Try it

1. Write down the editors and languages you use most.
2. Decide which family you would start with, and why: an IDE assistant, a terminal agent, or one of each.
3. Open the current plans page of one tool you are interested in. Note what its free tier includes and how usage is counted.
4. If you use AI tools at work, find out which ones your company has approved, and whether you have a company account.
5. Run through the checklist above for one tool.
6. Clean up: nothing to clean up; you only made notes.

## Common mistakes

- Using a personal account for company code because it was quicker to set up.
- Quoting a price or limit from memory instead of checking the current plans page.
- Choosing a tool before checking that it supports your languages and editors.
- Answering every approval prompt without reading it, or turning approvals off outside a sandbox.

## Key terms

- **IDE assistant**: an AI tool that runs inside your code editor.
- **Terminal agent**: an AI agent you start from the command line in your repository.
- **Free tier**: a no-cost plan with monthly limits.
- **Business plan**: a plan with admin controls and data protections for companies.
- **MCP (Model Context Protocol)**: a standard way to connect an AI tool to other tools and data.
- **Approval prompt**: a question an agent asks before it uses a tool, such as running a command.
