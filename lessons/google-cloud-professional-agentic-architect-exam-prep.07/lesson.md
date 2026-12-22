# Coding agents on Google Cloud: Antigravity, Claude Code and Gemini CLI

Your team has a list of small jobs nobody wants: a function with no tests, a slow script, a dependency that is two versions behind. Someone suggests handing them to a coding agent. Before you agree, you need three answers. Which agent? Where does it run? Who checks its work?

## What a coding agent does

A **coding agent** is an AI assistant that works on your code, not just next to it. Autocomplete suggests the next few lines. An agent carries a task from start to finish:

- **Reads the repository**: the files, the structure and the tests.
- **Plans**: it breaks your request into steps and decides which files to change.
- **Edits files and runs commands** in a terminal, such as installing a package or starting a build.
- **Runs the tests** and reads the results.

## The plan, edit, test loop

Every coding agent runs the same loop:

1. Your request becomes a plan.
2. The agent edits a file.
3. It tests the change by running the test suite or the command you named.
4. If a test fails, it reads the error and goes back to planning. It may go round the loop several times.
5. When the tests pass, it stops and hands you a **diff**: the list of lines it added and removed. The diff is what you review.

## Three coding agents the exam names

| Agent | What it is | Where you use it | Model |
|---|---|---|---|
| Antigravity | Google's agent-first development environment | Desktop app, CLI or SDK | Check the current documentation for supported models |
| Claude Code on Google Cloud | Anthropic's coding agent for the terminal | Your terminal or Cloud Shell | Claude models served through Agent Platform in your project |
| Gemini CLI | Open-source agent for the terminal | Already installed in Cloud Shell, or your own terminal | Gemini models, through your Google account or Agent Platform |

**Antigravity** comes as a desktop app, a CLI and an SDK, so you can work with agents interactively or build them into your own tools. In the app, agents work across the editor, the terminal and a browser, and they show you plans and other artifacts you can review and comment on.

**Claude Code** can be pointed at Claude models served through Agent Platform (formerly Vertex AI), so its requests run in your own Google Cloud project. The Claude models must first be enabled for your project in Model Garden.

**Gemini CLI** uses Gemini models. It is already installed in Cloud Shell, so you can start it in a browser with nothing to set up. Check the current documentation for usage limits.

## Worked example: one task, two terminals

The task: add a unit test for one function. In Cloud Shell, change into the project folder and start Gemini CLI:

```bash
cd ~/my-app
gemini
```

For Claude Code, after installing it (see Anthropic's documentation), you set three environment variables: use Agent Platform, which region to call, and which project to bill. The variable names still say Vertex, the platform's former name.

```bash
export CLAUDE_CODE_USE_VERTEX=1
export CLOUD_ML_REGION=global
export ANTHROPIC_VERTEX_PROJECT_ID=agent-lab-xy
claude
```

Check the current documentation for the supported regions and the exact setup steps. Both agents then show a plan, ask before writing files and finish with a diff. Antigravity does the same in its app, with the plan as a reviewable artifact.

## Where the model runs, what data leaves, who approves

Before you pick an agent for a team, ask three questions.

- **Where does the model run?** Through Agent Platform, requests go to your Google Cloud project, under your billing, quotas, access controls and logs. A personal sign-in follows that product's own terms, so check them.
- **What data leaves?** The agent sends file contents and command output to the model as context. A secret in a file it reads can leave with it. Keep secrets out of the repository.
- **Who approves actions?** By default these agents ask before editing files or running commands. Loosen that only for safe, read-only steps. Limiting tools in detail is covered when we look at configuring a coding agent.

## A review habit

- **Keep tasks small**, with one clear goal, so each change is easy to check.
- **Read every diff** before you accept it. An agent can be confident and still wrong.
- **Run the tests yourself.** If the tests pass before and after, you have evidence the behaviour didn't change.

You stay accountable for what gets merged, not the agent.

## Try it

Use Cloud Shell in your lab project. Gemini CLI is free to start there; check the current documentation for usage limits.

1. Open Cloud Shell and create a small repository:

```bash
mkdir -p ~/agent-try && cd ~/agent-try
git init -q
git config user.name "Lab User"
git config user.email "lab@example.com"
cat > calc.py <<'EOF'
def add(a, b):
    return a + b
EOF
git add calc.py && git commit -qm "Add calc"
```

2. Start the agent with `gemini` and sign in if asked.
3. Type: `Add a test for add() in calc.py using the unittest module. Show me your plan first.`
4. Read the plan. Approve the file write; refuse any command you don't understand. Leave with `/quit`.
5. Review and test the change:

```bash
git status
python3 -m unittest -v
```

`git status` lists the new test file as untracked, and the test run ends with `OK`.

6. Clean up: `cd ~ && rm -rf ~/agent-try`.

## Exam tips

- If a scenario needs coding-agent traffic billed, logged and controlled in the company's own project, choose models served through Agent Platform, such as Claude Code on Agent Platform, over a personal sign-in.
- A coding agent reads, plans, edits, runs commands and tests in a loop; autocomplete only suggests lines.
- Gemini CLI in Cloud Shell is the no-install option in a browser.
- Approval before edits and commands is the safe default; loosen it only for read-only steps.
- The human reviewer stays accountable: small tasks, read the diff, run the tests.

## Key terms

- **Coding agent**: an AI assistant that reads a repository, plans, edits files, runs commands and tests.
- **Diff**: the lines a change added and removed.
- **Antigravity**: Google's agent-first development environment (app, CLI and SDK).
- **Agent Platform**: Google Cloud's platform for models and agents, formerly Vertex AI.
- **Cloud Shell**: a browser terminal in Google Cloud with tools such as Gemini CLI installed.
- **Approval prompt**: the agent asking you before it edits a file or runs a command.
