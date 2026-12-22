"""The planned outline of AI Coding Assistants for Engineers (wm-lms BLUEPRINT, CB13-02).

Planned in a Claude session; the lessons, scripts, quizzes and labs are written in the session too (owner, 22 Dec:
no API key), in the generator's formats. Run once to write courses/<slug>.yaml and the lesson and lab meta files
(re-running keeps keys by title; written work is never retitled):

    python3 generator/inputs/outlines/ai-coding-assistants-for-engineers.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tools.curriculum.core import validate_outline  # noqa: E402
from tools.curriculum.library import save_outline  # noqa: E402

SLUG = "ai-coding-assistants-for-engineers"

WHERE = "GitHub Codespaces in your browser, on your own copy of the lab repository"


def L(title, minutes, after, covers, show, *, analogy=""):
    item = {"ref": None, "kind": "course", "title": title, "minutes": minutes, "after": after, "covers": covers, "show": show, "exam": []}
    if analogy:
        item["analogy"] = analogy
    return item


def R(ref, title):
    """A shared library lesson reused as written: its title, length and brief are the library's. It keeps its one
    existing video, whose renderer job names no course (checked 22 Dec: course_title is "")."""
    meta = json.loads((ROOT / "lessons" / ref / "meta.json").read_text(encoding="utf-8"))
    assert meta["title"] == title, (ref, meta["title"])
    brief = meta.get("brief") or {}
    item = {"ref": ref, "kind": "reuse", "title": meta["title"], "minutes": meta["minutes"],
            **{k: brief[k] for k in ("after", "covers", "show", "analogy") if k in brief}, "exam": []}
    item.setdefault("after", meta["title"])
    return item


def LAB(title, after_lesson, minutes, steps, done_when, cleanup, *, where=WHERE, ui="60%", env="codespaces"):
    return {"title": title, "env": env, "where": where, "ui_share": ui, "minutes": minutes, "after_lesson": after_lesson,
            "steps": steps, "done_when": done_when, "cleanup": cleanup}


S = []

# ------------------------------------------------------------------------------------------------ 1
S.append({
    "title": "Start here: AI coding assistants today",
    "lessons": [
        L("The AI coding assistant landscape: completions, chat, agents and cloud agents", 6,
          "Place any AI coding tool on the ladder from completions to chat, IDE agents, terminal agents and cloud agents, and say what each level is good for.",
          ["the four shapes of tool: inline completions, chat in the editor, agents that edit files and run commands (in the IDE or the terminal), and cloud or background agents that work on a branch and open a pull request",
           "the autonomy ladder: the more the tool does on its own, the more you need clear instructions, tests and review",
           "the main tools by shape, vendor-neutral: GitHub Copilot, Claude Code, OpenAI Codex, Grok Build (Cursor until its rename in November 2026), Google's Gemini CLI and Antigravity CLI, and others; names, plans and features change fast (Cursor's rename and Copilot's switch to AI credits both happened in 2026), so learn the patterns, not the menus",
           "what stays the engineer's job: deciding what to build, owning the design, reviewing every change, and being accountable for what ships",
           "what the research says, honestly: speed-ups are real for some tasks and absent or negative for others (METR's 2025 study found experienced open-source developers 19% slower with early-2025 tools while they believed they were faster; DORA 2025 calls AI an amplifier of how good a team already is); quality depends on review and tests",
           "how this course works: one small lab repository in a GitHub Codespace, free tiers, and the same patterns applied with several tools"],
          "a ladder diagram with completions at the bottom and cloud agents at the top, each rung with an example tool and 'who presses the button'.",
          analogy="Completions are a colleague finishing your sentence; an agent is a colleague you hand a ticket to. You review both, but differently."),
        R("core-ai.02", "How an LLM writes answers: next-token prediction"),
        R("core-ai.03", "Tokens and context windows"),
        L("Choosing and setting up your tools: IDE assistants, terminal agents and plans", 6,
          "Choose a sensible starting set of AI coding tools for yourself or a team, and know what to check before using one at work.",
          ["IDE assistants (Copilot in VS Code, JetBrains and others; Grok Build, formerly Cursor, as an AI-first editor) vs terminal agents (Claude Code, Codex CLI, Copilot CLI, Gemini CLI and Antigravity CLI)",
           "plans in general terms: free tiers with monthly limits, individual paid plans, business plans with admin controls and data protections; never rely on remembered prices or limits, check each vendor's current plans page",
           "the free option used in the labs: GitHub Copilot Free, which includes completions, chat, agent mode and Copilot CLI within monthly limits; Claude Code has no free plan, Codex's free plans cover only its desktop app, and Gemini CLI's free individual tier ended in June 2026 (Google moved those users to Antigravity CLI): other tools are shown but optional",
           "at work: use only tools your company approves, through the company account, because business plans change what data is kept and who can administer it",
           "a quick evaluation checklist: languages and IDEs you use, privacy terms, admin controls, model choice, instruction files, MCP support, cost model"],
          "a two-column comparison of IDE assistants and terminal agents, then a checklist card 'before you use it at work'."),
    ],
    "labs": [
        LAB("Lab: Create the lab repository in a Codespace and turn on Copilot Free", 4, 12,
            ["Create a new private GitHub repository named `ai-assist-lab` with a README, and open it in a Codespace.",
             "Run the setup script from the guide to create the small Python `shoplite` package (pricing, discounts and CSV import) and its tests, then commit and push.",
             "Run `python -m pytest` and note the baseline: one test fails because of a planted bug that later labs fix.",
             "Turn on Copilot Free at github.com/settings/copilot (or use the plan you already have) and check the Copilot icon in the Codespace status bar; ask chat one question about the repository."],
            "The repository exists with the `shoplite` package pushed, pytest shows the expected one failure, and Copilot Chat answered a question about the code.",
            "Stop the Codespace when you finish (Codespaces > ... > Stop codespace); keep the repository and the Codespace for the next labs.",
            ui="50%"),
    ],
    "quiz": {"focus": [
        "Telling a completion, an IDE agent, a terminal agent and a cloud agent apart in a scenario",
        "Why more autonomy needs better instructions, tests and review",
        "What remains the engineer's responsibility when an agent writes the code",
        "Why an LLM can produce fluent but wrong code (next-token prediction)",
        "What happens when a conversation or task exceeds the context window",
        "Why token counts matter for cost and for what the model can see",
        "Choosing between an IDE assistant and a terminal agent for a task",
        "Why to use only company-approved tools and accounts at work",
        "Where to find current limits and prices of a plan",
        "What a reported productivity speed-up does and does not tell you",
    ]},
})

# ------------------------------------------------------------------------------------------------ 2
S.append({
    "title": "Context: how assistants see your code",
    "lessons": [
        L("What the assistant actually sees: context, indexing and retrieval", 6,
          "Explain how an assistant builds the context for a request (open files, selections, search, indexes, tool results) and use that to get better answers.",
          ["the model knows only what is in its training data plus what the tool puts in the context window for this request",
           "sources of context: the current file and cursor, open tabs, your selection, files you mention explicitly, workspace or codebase search, a remote index, terminal output, tool results",
           "agents gather their own context by reading files, searching and running commands, which costs tokens and time",
           "why answers go wrong: the right file was not in context, stale context from a long chat, or too much irrelevant context",
           "habits that help: point at the exact files and symbols, start a new chat for a new task, keep files small and well named, summarise long sessions",
           "ignore files and content exclusions keep some files out of context, and their limits (Copilot content exclusion is a Business and Enterprise feature and GitHub says it is not a security boundary)"],
          "a request flowing into a context box assembled from the open file, a selection, two search hits and a terminal error, with the context window filling up.",
          analogy="Asking an assistant about code it can't see is like asking a colleague on the phone to fix a bug in a file you haven't sent them."),
        L("Project instruction files: AGENTS.md, CLAUDE.md, Copilot instructions and rules", 7,
          "Write a short project instruction file that tells any assistant how to build, test and style the code, and know which file each tool reads.",
          ["why instruction files exist: the assistant starts every session knowing nothing about your project's commands and conventions",
           "the common files: AGENTS.md (an open format stewarded by the Agentic AI Foundation under the Linux Foundation, read by Copilot, Codex, Grok Build, recent Claude Code versions and many others), CLAUDE.md for Claude Code (user, project and local scopes, @imports), .github/copilot-instructions.md and path-specific .github/instructions/*.instructions.md files for Copilot, rules in .cursor/rules for Grok Build (formerly Cursor), GEMINI.md for Gemini CLI; check each tool's docs for exactly which files it reads",
           "what to put in: how to install, build, test and lint; the project layout; coding conventions; what not to touch; how to verify a change",
           "keep it short, specific and true; it is loaded into context every time, so every line costs tokens and wrong lines mislead",
           "one source of truth: keep the facts in AGENTS.md and point the tool-specific files at it where the tool allows",
           "personal vs project vs organisation instructions, and never putting secrets in them"],
          "an AGENTS.md file on screen with sections Setup, Test, Style and Don't, and arrows to the tools that read it.",
          analogy="An instruction file is the onboarding page you would give a new contractor on day one."),
        R("core-ai.12", "Choosing a model: quality, speed and cost"),
    ],
    "labs": [
        LAB("Lab: Write an AGENTS.md and Copilot instructions, and see the answers change", 2, 12,
            ["Ask Copilot Chat in Ask mode how to run the tests and add a discount rule, and save the answer.",
             "Create `AGENTS.md` with setup, test, style and 'don't' sections for `shoplite`, and `.github/copilot-instructions.md` that points to it with the key rules.",
             "Start a new chat and ask the same questions; compare the answers and check that the response lists the instructions file in its references.",
             "Commit and push both files."],
            "AGENTS.md and .github/copilot-instructions.md are pushed, and the second answer uses the project's own test command and conventions.",
            "Nothing to clean up; keep the files for the next labs and stop the Codespace if you take a break."),
    ],
    "quiz": {"focus": [
        "Why an assistant gives a generic answer about code it hasn't been shown",
        "Which sources an IDE assistant can add to the context of a request",
        "Why starting a new chat helps after a long session",
        "How an agent gathers its own context, and what it costs",
        "What belongs in a project instruction file",
        "Why instruction files should be short and accurate",
        "Which file a given tool reads (AGENTS.md, CLAUDE.md, copilot-instructions.md, .cursor/rules, GEMINI.md)",
        "Never putting secrets in instruction files",
        "Choosing a faster, cheaper model vs a stronger one for a coding task",
        "How content exclusions or ignore files limit what the assistant sees",
    ]},
})

# ------------------------------------------------------------------------------------------------ 3
S.append({
    "title": "Prompting for code: plan first, then build",
    "lessons": [
        L("Prompting for code: goal, context, constraints and a way to check", 6,
          "Write coding prompts that state the goal, point at the right context, set constraints and say how the result will be checked.",
          ["a weak prompt vs a strong one for the same change, side by side",
           "goal: the behaviour you want, not just 'fix it'; context: files, functions, error messages, examples of input and output",
           "constraints: language version, libraries allowed or not, style, performance, what must not change",
           "a way to check: the test to pass, the command to run, the acceptance criteria",
           "ask for options or questions first when the task is unclear; ask for one small step at a time",
           "iterating: correct the assistant with specifics, and start again when the thread has gone wrong"],
          "a weak prompt rewritten line by line into a four-part coding prompt, with each part highlighted.",
          analogy="A good coding prompt reads like a good ticket: what, where, within which limits, and how we'll know it's done."),
        L("Plan first, then build: specs, task lists and small steps", 6,
          "Use a plan step (plan mode or an explicit 'plan only' prompt) to agree on an approach and a task list before the assistant edits any file.",
          ["why agents go wrong on big tasks: they start editing before the approach is agreed",
           "plan first: ask for a plan only, with the files to change, the steps and the risks; read it and correct it",
           "plan modes in tools (for example Claude Code's plan mode, Copilot's Plan agent and Ask mode in VS Code, plan modes in other terminal agents) vs simply asking for a plan in chat",
           "a short spec file for bigger work: problem, acceptance criteria, out of scope; keep it in the repository",
           "build in small steps: one step, run the tests, review the diff, commit, next step",
           "when to stop and do it yourself: the assistant keeps circling, or the change needs judgement it doesn't have"],
          "a three-stage flow plan, build, verify, with a task list being ticked off and a commit after each step."),
        L("Completions and inline edits: when to accept, edit or reject", 5,
          "Use inline completions and inline edit requests efficiently, accepting partially, cycling alternatives and rejecting suggestions that don't fit.",
          ["completions use the code around the cursor: good names, a clear comment or a function signature steer them",
           "accept all, accept word by word or line by line, cycle alternatives; next edit suggestions that predict your next change",
           "inline chat or inline edit for a selected block: 'add type hints', 'handle the empty case'",
           "reject fast: suggestions that invent APIs, change behaviour you didn't ask for or don't match the project style",
           "the danger of accepting by reflex: read every line you accept, as if a colleague typed it",
           "turning completions off for some files or languages when they distract"],
          "an editor with grey ghost text, a partial accept, and an inline edit diff with accept and discard buttons."),
    ],
    "labs": [
        LAB("Lab: Plan, then build a bulk-discount rule in small steps", 2, 15,
            ["Write a short spec in `docs/specs/bulk-discount.md`: 10% off when a line has 10 or more units, with acceptance criteria.",
             "Ask Copilot Chat (Ask or Plan mode) for a plan only: files to change, steps, tests; correct anything wrong.",
             "Implement step one with an inline edit or chat, run pytest, review the diff and commit.",
             "Implement the remaining steps the same way, with a test for exactly 9 and exactly 10 units."],
            "The bulk-discount rule and its boundary tests pass, the spec is in docs/specs, and the history shows small commits.",
            "Nothing to clean up; push your commits and stop the Codespace if you take a break."),
    ],
    "quiz": {"focus": [
        "Rewriting a vague coding prompt into one with goal, context, constraints and a check",
        "Why giving the failing test or error message improves a fix",
        "Asking for one small step at a time on a bigger change",
        "When to start a new conversation instead of correcting again",
        "What a plan-first step should contain",
        "Why agents go wrong when they edit before the approach is agreed",
        "What a short spec file adds for a bigger task",
        "Working in small steps: test, review, commit",
        "Accepting a completion partially vs whole",
        "A suggestion that calls an API that does not exist",
    ]},
})

# ------------------------------------------------------------------------------------------------ 4
S.append({
    "title": "Agents in the IDE and the terminal",
    "lessons": [
        R("core-ai.09", "Agents and tool calling"),
        L("Agent mode in the IDE: the edit, run and fix loop", 6,
          "Run an IDE agent on a well-scoped task, follow its edit, run and fix loop, and approve or stop its actions.",
          ["what an IDE agent does: reads files, plans, edits several files, runs terminal commands and tests, reads the results and tries again",
           "Copilot's agent in VS Code and Grok Build's agent as examples; other IDEs have similar modes",
           "approvals: the agent asks before running commands; what auto-approve settings change, and why to keep them narrow",
           "reviewing the changes: the diff view, keep or undo per file, checkpoints to roll back",
           "good tasks for an agent: a failing test to fix, a small feature with tests, a mechanical refactor; poor tasks: vague goals, big redesigns",
           "limits: agent requests use the plan's allowance (Copilot counts usage in AI credits since June 2026; inline completions don't use credits); check the current plan docs"],
          "the agent loop as a circle: read, plan, edit, run tests, read output, with an approval gate before 'run'."),
        L("Terminal agents: Claude Code, Codex CLI, Copilot CLI and others", 7,
          "Install and drive a terminal coding agent safely, and know how the main ones compare.",
          ["what a terminal agent is: an agent in your shell that reads the repository, edits files and runs commands, with you approving",
           "the main ones: Claude Code, OpenAI Codex CLI, GitHub Copilot CLI (the `copilot` command, included in every Copilot plan, Free too), and Google's Gemini CLI and Antigravity CLI; each needs its own account or plan, check current docs for install and plans",
           "a typical session: start in the repository root, describe the task, read the plan, approve edits and commands, review with git diff",
           "the shared ideas: an instruction file (AGENTS.md, CLAUDE.md, GEMINI.md), slash commands, approval or permission modes (for example Claude Code's default, acceptEdits and plan modes; Codex's read-only and workspace-write sandbox), a non-interactive mode for scripts",
           "context management: clear or compact the conversation, resume a session, keep tasks small",
           "always work on a branch with a clean working tree so you can see and undo everything"],
          "a terminal split in two: the agent proposing a change and asking to run pytest, and git diff showing the result."),
        L("Permissions, approvals and sandboxes for coding agents", 7,
          "Configure an agent's permissions so it can do its job without being able to damage your machine, data or accounts.",
          ["the risk: an agent runs commands with your user's rights, so a wrong command or a prompt injection can delete files, leak secrets or push code",
           "approval modes: ask before every action, auto-approve edits, auto-approve listed commands; full auto (for example Copilot CLI's --allow-all, Codex's --yolo, Claude Code's bypassPermissions) only inside a sandbox",
           "allow and deny lists for commands and files, for example allow running tests, deny reading .env or running git push (Claude Code: permissions allow, ask and deny rules in .claude/settings.json, deny wins)",
           "sandboxes: dev containers, Codespaces, VMs and the tools' own sandboxing that limits file and network access (Codex sandbox modes, Claude Code /sandbox); vendors say their built-in sandboxes are not a full security boundary, so layer them",
           "credentials: no production keys in the agent's environment; short-lived, least-privilege tokens when it needs any",
           "watch and keep a record: review the transcript, and know how to stop the agent at once"],
          "a layered diagram: agent inside approvals, inside allow and deny rules, inside a sandbox with no production credentials.",
          analogy="Give the agent the keys to the workshop, not to the house, and stay in the room while it uses the power tools."),
    ],
    "labs": [
        LAB("Lab: Fix the failing test with agent mode in VS Code", 2, 15,
            ["Create a branch `fix/total-rounding` and run pytest to see the failing test.",
             "In Copilot Chat switch to Agent mode and ask it to find and fix the cause of the failing test without changing the tests.",
             "Approve or refuse each command it wants to run; read its explanation of the cause.",
             "Review the diff file by file, keep or undo changes, run pytest yourself, then commit and push the branch."],
            "pytest passes on the branch, the fix is in the code (not in the test), and you can explain the bug in one sentence.",
            "Nothing to clean up; keep the branch for the next lab and stop the Codespace if you take a break."),
        LAB("Lab: Run a terminal agent with approvals on", 4, 15,
            ["Install GitHub Copilot CLI in the Codespace terminal, start it with `copilot` in the repository root, trust the folder for this session and sign in with `/login` (learners with Claude Code or Codex CLI may use those instead).",
             "Ask it a read-only question first: how CSV import works and which tests cover it; check that it follows AGENTS.md.",
             "Ask it to reject negative or zero quantities in `Line` with a clear error and a test; answer each approval prompt yourself (allow once, never 'allow all').",
             "Review `git diff`, run pytest yourself and commit."],
            "The validation and its test are committed, and you approved every edit and command the agent ran.",
            "Exit Copilot CLI; nothing else to clean up. Stop the Codespace if you take a break."),
    ],
    "quiz": {"focus": [
        "What separates an agent from a chat answer (tool calls in a loop)",
        "What an IDE agent does between your request and its final answer",
        "Choosing a good task for agent mode",
        "What auto-approving terminal commands changes",
        "Using checkpoints or undo to roll back an agent's edits",
        "Why to start a terminal agent on a branch with a clean working tree",
        "What the non-interactive mode of a terminal agent is for",
        "A deny rule that keeps an agent away from .env files",
        "Why full-auto mode belongs inside a sandbox",
        "Keeping production credentials out of an agent's environment",
    ]},
})

# ------------------------------------------------------------------------------------------------ 5
S.append({
    "title": "Extending agents: MCP, custom commands, skills and hooks",
    "lessons": [
        R("core-ai.10", "MCP in one picture"),
        L("Connecting tools with MCP: servers, scopes and trust", 6,
          "Add an MCP server to a coding assistant for one project, scope its access, and decide whether a server can be trusted.",
          ["what MCP servers give a coding agent: issue trackers, documentation, databases, browsers, cloud APIs",
           "where servers are configured: per project (for example .vscode/mcp.json for VS Code, .mcp.json for Claude Code, .cursor/mcp.json for Grok Build) or per user; check each tool's docs",
           "local (stdio) servers run on your machine with your rights; remote servers are reached over HTTP with their own sign-in",
           "trust: install only servers from sources you trust, read what tools they expose, pin versions, give them the least access",
           "risks: the MCP specification treats tools as arbitrary code execution and tool descriptions from untrusted servers as untrusted; descriptions and results can carry prompt injection ('tool poisoning'); a server with write access multiplies the damage; tokens must be issued for that server, never passed through",
           "keep the tool list small: every tool description takes context and gives the model another way to go wrong"],
          "an agent in the middle with MCP plugs to a docs server (read-only) and an issue tracker (scoped token), and a red plug to an unknown server."),
        L("Reusable workflows: skills, custom commands, custom agents and hooks", 7,
          "Turn a prompt you repeat into a shared skill or custom command, and know when custom agents and hooks are the better tool.",
          ["custom commands and prompt files: a saved prompt run by name (older Copilot .prompt.md files, Gemini CLI commands); several tools now fold these into skills",
           "skills: a folder with a SKILL.md (name, description, instructions) and optional scripts, an open Agent Skills format; the agent loads one only when the task needs it, and in some tools you can run it by name (Copilot reads .github/skills, .claude/skills or .agents/skills; Claude Code .claude/skills)",
           "subagents or custom agents: a focused helper with its own instructions, model and tool list, for example a reviewer or a test writer (Claude Code .claude/agents, Copilot custom agents)",
           "hooks: commands the tool runs at set points (for example before or after a tool call), such as running the formatter after every edit or blocking edits to protected files; they run every time, unlike instructions the model may skip",
           "choosing: instruction file for always-true facts, skill or command for a repeated task, custom agent for a role with its own tools, hook for something that must always happen",
           "review shared commands and hooks like code: they run with your rights"],
          "four cards side by side: instruction file, skill, custom agent, hook, each with 'when it runs' and an example."),
    ],
    "labs": [
        LAB("Lab: Share a 'write tests' skill and use it from two tools", 3, 15,
            ["Create `.github/skills/write-tests/SKILL.md` with a name, a description and instructions to write pytest tests for a named function: normal, boundary and error cases, following AGENTS.md.",
             "In VS Code, ask the Copilot agent to write tests for `apply_discount`, check that it used the skill, and review the tests before keeping them.",
             "In Copilot CLI, ask for tests for `parse_csv` the same way and review them.",
             "Run pytest, keep only tests that are correct and useful, and commit the skill and the tests."],
            "The skill is committed, both tools used it, and the new tests pass and check real behaviour.",
            "Nothing to clean up; stop the Codespace if you take a break."),
    ],
    "quiz": {"focus": [
        "What MCP standardises between an agent and a tool",
        "What an MCP server can add to a coding agent",
        "Project-level vs user-level MCP configuration",
        "Why a local stdio MCP server runs with your rights",
        "Prompt injection through MCP tool descriptions or results",
        "Why fewer tools can give better results",
        "Choosing a skill for a repeated task",
        "What a custom agent adds compared with a skill",
        "Why a hook is more reliable than an instruction for formatting",
        "Reviewing shared commands and hooks like code",
    ]},
})

# ------------------------------------------------------------------------------------------------ 6
S.append({
    "title": "Reviewing AI-written code",
    "lessons": [
        R("core-ai.05", "Hallucinations and how to catch them"),
        L("Reviewing AI-written code: a checklist that catches real bugs", 7,
          "Review an AI-generated change with a short checklist that catches the mistakes assistants typically make.",
          ["you are the author of record: if you merge it, you own it, whoever typed it",
           "read the diff, not the chat: what changed, in which files, and is every change asked for",
           "the checklist: does it do what was asked; invented APIs or options; edge cases and errors; tests that really test; security (input, auth, secrets, injection); dependencies added; style and naming; dead code",
           "typical AI mistakes: plausible but wrong library calls, silently changed behaviour, weakened or deleted tests, over-broad exception handling, copied patterns that don't fit",
           "run it: tests, linter, type checker, and try the feature by hand",
           "ask the assistant to explain or critique its own change, but verify the explanation yourself"],
          "a pull request diff with checklist ticks next to findings: an invented parameter, a deleted assertion, a bare except."),
        L("Small diffs and clean history: committing AI work with Git", 5,
          "Keep AI-assisted work reviewable with branches, small commits, clear messages and easy rollback.",
          ["one task per branch; a clean working tree before you start an agent",
           "review and stage hunk by hunk (git add -p) instead of committing everything the agent touched",
           "small commits after each verified step make bisecting and reverting easy",
           "commit messages written or checked by you: what and why, not 'AI changes'",
           "undo quickly: git restore, git stash, git reset to the last good commit, git revert after a push",
           "disclosing AI assistance if your team or project asks for it, for example a trailer or a pull request note"],
          "a git log with small, well-named commits next to one giant 'agent changes' commit, and git add -p choosing hunks."),
        L("AI code review bots: what they catch and what they miss", 5,
          "Use an AI reviewer on pull requests as a first pass, and know which findings to trust and what still needs a human.",
          ["AI review options: Copilot code review on GitHub (automatic reviews possible on paid plans), Bugbot in Grok Build (billed by usage), Codex review, and running an agent with a review prompt in CI",
           "what they catch well: obvious bugs, missing null checks, typos, inconsistent naming, simple security smells",
           "what they miss: whether the change is the right change, product and business rules, architecture, cross-service effects",
           "noise: false positives and confident wrong suggestions; triage, don't obey",
           "AI review is in addition to human review and required checks, never instead of them",
           "use instruction files to teach the reviewer your team's rules"],
          "a pull request with three AI review comments marked useful, noise and wrong, and a human approval still required."),
    ],
    "labs": [
        LAB("Lab: Review an AI change and catch what it got wrong", 2, 15,
            ["Create a branch and run the setup snippet from the guide, which adds an AI-written `export_report` function with planted problems.",
             "Review the diff with the checklist and write down every problem you find before running anything.",
             "Run pytest and a quick check with `python -m pyflakes` or the editor's problems view, and compare with your list.",
             "Ask Copilot Chat to review the same diff, compare its findings with yours, fix the real problems and commit in small steps with `git add -p`."],
            "Every planted problem is found and fixed, tests pass, and the branch history has small commits with clear messages.",
            "Nothing to clean up; push the branch and stop the Codespace if you take a break."),
    ],
    "quiz": {"focus": [
        "Why fluent AI output can still be wrong",
        "Who owns an AI-written change once it is merged",
        "Reviewing the diff rather than the chat",
        "Spotting a weakened or deleted test in an AI change",
        "An invented function or option in a suggestion",
        "Why small commits make AI-assisted work easier to undo",
        "What git add -p is for",
        "Undoing an agent's unpushed changes vs pushed ones",
        "What AI code review is good at and what it misses",
        "Why AI review never replaces required human review",
    ]},
})

# ------------------------------------------------------------------------------------------------ 7
S.append({
    "title": "Tests, debugging and refactoring with AI",
    "lessons": [
        L("Tests first with an assistant: write the test, then let the agent pass it", 6,
          "Use test-driven development with an assistant: agree the tests, then let the agent write code until they pass, without letting it change the tests.",
          ["tests are the best instruction you can give an agent: precise, runnable and objective",
           "the loop: write or review failing tests that express the requirement, commit them, then ask the agent to make them pass without editing tests",
           "guard the tests: say so in the prompt and the instruction file, and check the diff for test changes",
           "let the agent run the tests itself and read failures; stop it if it loops",
           "property-style checks and examples from the spec make the target harder to game",
           "when not to: exploratory spikes where you don't yet know the behaviour"],
          "red, green, refactor with a lock icon on the test file while the agent edits only the source file."),
        L("Generating useful tests: edge cases, not tautologies", 6,
          "Ask an assistant for tests that find bugs (boundaries, errors, odd inputs) and reject tests that only restate the code.",
          ["the trap: tests generated from the code assert what the code does, bugs included",
           "generate tests from the requirement or spec instead, and name the cases you want: boundaries, empty and huge inputs, invalid input, errors, time zones and rounding",
           "parametrised tests keep many cases readable",
           "check a generated test can fail: break the code on purpose and see the test go red",
           "coverage as a hint, not a goal; mocking only at the edges",
           "keep test style consistent with the project via the instruction file"],
          "a tautological test next to a boundary-value test, then the code broken on purpose and only the second test failing."),
        L("Debugging with AI: reproduce, hypothesise, verify", 6,
          "Debug with an assistant by giving it the evidence, asking for hypotheses, and verifying each one instead of accepting the first fix.",
          ["give evidence, not a summary: the full error and stack trace, the input, what you expected, what changed recently",
           "reproduce first: a failing test or a one-line command that shows the bug",
           "ask for ranked hypotheses and how to test each, not just 'fix it'",
           "verify: add logging or a debugger breakpoint, confirm the cause, then fix",
           "beware fixes that hide the symptom: catching and ignoring the error, special-casing the test input",
           "keep the reproduction as a regression test"],
          "a stack trace going in, three ranked hypotheses coming out, one confirmed with a log line, and a regression test added."),
        L("Refactoring and legacy code with an assistant", 6,
          "Use an assistant to understand unfamiliar code and refactor it safely behind tests, one small step at a time.",
          ["start by asking for an explanation and a map of the code: entry points, data flow, side effects",
           "characterisation tests first: pin the current behaviour before changing anything",
           "refactor in small, behaviour-preserving steps: rename, extract function, remove duplication; run tests after each",
           "translations and upgrades (language versions, frameworks): plan, do one module, verify, then repeat",
           "ask the assistant to list risks and what it is unsure about",
           "large mechanical changes: let the agent do them on a branch, review by sampling plus tests"],
          "a tangled function, a safety net of characterisation tests drawn under it, then the function split into three clear ones."),
    ],
    "labs": [
        LAB("Lab: Test first, then let the agent implement a coupon code", 1, 15,
            ["On a new branch, write failing pytest tests for a `apply_coupon` rule from the guide's requirements (valid, expired, unknown and case-insensitive codes) and commit them.",
             "Ask the agent (Copilot agent mode or your terminal agent) to implement `apply_coupon` so the tests pass, without editing the test file.",
             "Check the diff: no test changes; run pytest.",
             "Break the code on purpose to see each test can fail, restore it, and commit."],
            "apply_coupon passes the tests written first, the test file was not changed by the agent, and each test was seen failing once.",
            "Nothing to clean up; push the branch and stop the Codespace if you take a break."),
        LAB("Lab: Debug a CSV import bug from its stack trace", 3, 12,
            ["Run the guide's command that imports `data/orders_eu.csv` and copy the full stack trace.",
             "Give the agent the trace, the input line and what you expected, and ask for ranked hypotheses and how to test each.",
             "Confirm the cause yourself with a quick check, then write a regression test that fails.",
             "Let the agent fix the code, run pytest, and commit the fix with the regression test."],
            "The EU-format CSV imports correctly, a regression test covers it, and the commit message states the cause.",
            "Nothing to clean up; push the branch and stop the Codespace if you take a break."),
    ],
    "quiz": {"focus": [
        "Why tests are a strong instruction for an agent",
        "Stopping an agent from editing tests to make them pass",
        "When test-first with an agent is not worth it",
        "Why tests generated from the code can lock in bugs",
        "Checking that a generated test can fail",
        "What evidence to give an assistant when debugging",
        "Asking for ranked hypotheses instead of a fix",
        "A fix that hides the symptom",
        "Characterisation tests before refactoring legacy code",
        "Reviewing a large mechanical change made by an agent",
    ]},
})

# ------------------------------------------------------------------------------------------------ 8
S.append({
    "title": "Security, secrets and licensing",
    "lessons": [
        R("core-ai-risk.01", "Privacy, bias and copyright: what not to share"),
        R("core-ai-risk.02", "Prompt injection explained"),
        L("Security flaws in AI-generated code: what to look for", 7,
          "Spot the security mistakes AI-generated code commonly contains and catch them with review and automated scanning.",
          ["independent studies have found security flaws in a large share of AI-generated code: in Veracode's 2025 GenAI Code Security Report about 45% of generated code samples failed its security tests; treat AI code as untrusted until reviewed",
           "common flaws: injection (SQL, shell, path), missing input validation, weak or home-made crypto, hard-coded secrets, insecure defaults such as debug mode or open CORS, missing auth checks, unsafe deserialisation",
           "ask for secure code explicitly and name the rules (parameterised queries, validation, least privilege) in the instruction file",
           "automate: code scanning (for example CodeQL), linters with security rules (for example Bandit for Python), dependency and secret scanning in CI",
           "agents reading untrusted content (issues, web pages, files) can be steered by prompt injection; never let them act on secrets or production",
           "security review is a human job for auth, payments and data handling code"],
          "an AI suggestion with three flaws highlighted (string-built SQL, a hard-coded key, debug=True), each with its fix."),
        L("Secrets and data: keeping keys and customer data out of prompts and agents", 6,
          "Keep secrets and sensitive data out of prompts, instruction files, agent environments and commits.",
          ["what leaks: pasting a .env or a production log into chat, an agent reading .env, an agent printing a token into a transcript, AI-written code with a hard-coded key",
           "rules: no real secrets or customer data in prompts; use fake or masked data; follow your company's data policy",
           "technical guards: ignore and exclusion settings for secret files, deny rules for agents, secrets in a secret manager not in files",
           "catch mistakes: secret scanning and push protection on the repository, pre-commit secret scanners",
           "if a secret leaks: revoke and rotate it first, then clean up history",
           "business plans and data retention: know what your tool keeps and whether it is used for training; check the vendor's current terms"],
          "a flow from developer to AI tool with three red leaks (pasted .env, agent reading .env, hard-coded key) and a guard on each."),
        L("Hallucinated packages and the software supply chain", 5,
          "Check every dependency an assistant suggests before installing it, and know how attackers exploit invented package names.",
          ["assistants sometimes suggest packages that don't exist (a USENIX Security 2025 study of 16 models found hallucinated packages in at least 5.2% of commercial-model samples and 21.7% of open-source-model ones); attackers can register those names with malicious code ('slopsquatting')",
           "before installing: does the package exist, is it the one you meant, who maintains it, how widely is it used, when was it last released",
           "agents that run install commands by themselves: require approval for installs",
           "lock files, pinned versions, a private mirror or allow list where your company has one",
           "dependency scanning and alerts (for example Dependabot, pip-audit, npm audit)",
           "prefer the standard library or an already-approved dependency when it is enough"],
          "an assistant suggesting 'pip install fastjson-utils', a check on the package index showing it brand new with one release, and the install refused."),
        L("Licensing and ownership: public code matching, attribution and policy", 6,
          "Explain the licensing questions around AI-generated code and apply the controls tools and companies use to manage them.",
          ["models are trained on public code; occasionally a suggestion can closely match existing licensed code",
           "tool controls: blocking suggestions that match public code, or showing code references with the source and licence (GitHub Copilot's public code policy compares suggestions with public code on GitHub); check what your tool offers",
           "licence obligations still apply to copied code: attribution, copyleft terms; when a match is shown, check the licence before keeping it",
           "company policy: approved tools and plans, what may be generated, disclosure, and any vendor IP indemnity terms on business plans (check the current terms with your legal team)",
           "this is general information, not legal advice; ask your company's legal or open-source office",
           "keep provenance: pull request notes or commit trailers where your policy asks for them"],
          "a suggestion with a 'matches public code' notice showing the repository and licence, and a decision tree keep, attribute or rewrite."),
    ],
    "labs": [
        LAB("Lab: Scan AI-written code for security issues and risky dependencies", 6, 15,
            ["Create a branch and add the guide's AI-written `admin_report.py`, which builds SQL from strings, hard-codes a fake key and runs with debug on.",
             "Install and run Bandit, read each finding, and fix the code with the assistant's help (parameterised query, key from an environment variable, debug off).",
             "Run the `detect-secrets` scanner on the repository, see it flag the hard-coded key, and move the key to an environment variable.",
             "Ask the assistant for a library to parse dates, verify the suggested package on PyPI before installing, run pip-audit, then commit."],
            "Bandit reports no high-severity issues in admin_report.py, no secret is committed, and every new dependency was checked before installing.",
            "Nothing to clean up (the key in the lab was fake); stop the Codespace if you take a break."),
    ],
    "quiz": {"focus": [
        "What not to paste into an AI tool",
        "Prompt injection through content an agent reads",
        "Treating AI-generated code as untrusted until reviewed",
        "Spotting SQL injection in a generated query",
        "Automated scanning that catches security flaws",
        "What to do first when a secret leaks",
        "Keeping an agent away from secret files",
        "What slopsquatting is and how to avoid it",
        "What to do when a suggestion matches public code",
        "Where licensing and indemnity questions should go in a company",
    ]},
})

# ------------------------------------------------------------------------------------------------ 9
S.append({
    "title": "Agents on the team: cloud agents, CI and team practice",
    "lessons": [
        L("Cloud and background agents: from issue to pull request", 6,
          "Hand a well-written issue to a cloud or background agent, then review its pull request like any other contributor's.",
          ["what cloud agents are: agents that run in a hosted environment, work on a branch and open a pull request (for example GitHub Copilot cloud agent, formerly called coding agent, on paid plans, working in a cloud environment with GitHub Actions as one option; Codex cloud; Grok Build cloud agents; Claude Code on the web); availability depends on the plan and some features are in preview",
           "the issue is the prompt: context, acceptance criteria, files involved, how to test",
           "their environment: a setup file or script installs dependencies; network and secrets are restricted by design",
           "review the pull request: diff, tests, CI results, the agent's session log; ask for changes in comments",
           "branch protections and required reviews still apply; the agent's pull request never merges itself",
           "good fits: small, well-defined issues, test coverage, dependency bumps, docs; poor fits: unclear or cross-cutting work"],
          "an issue card flowing to an agent in the cloud, then a draft pull request with CI checks and a human reviewer."),
        L("Agents in CI: headless runs and GitHub Actions", 6,
          "Run a coding agent non-interactively in a script or GitHub Actions workflow with tight permissions, and know where it is useful.",
          ["non-interactive modes: for example `claude -p`, `codex exec` and `copilot --prompt`: a prompt in, a result out, with the tools it may use set up front",
           "uses: pull request review comments, triage labels, release notes, fixing lint, generating a first draft for a human",
           "permissions: the workflow's GITHUB_TOKEN with the least permissions, API keys as encrypted secrets, a restricted tool list",
           "never run an agent with write access on untrusted input such as pull requests from forks or issue text from strangers (prompt injection)",
           "cost and noise: limit when it runs, cap turns or spend, and measure whether people use the output",
           "official actions exist for some tools (for example anthropics/claude-code-action); pin versions and read what they do"],
          "a GitHub Actions workflow file with the agent step, the permissions block highlighted and secrets referenced, not pasted."),
        L("A team playbook for AI coding assistants", 7,
          "Write a short team playbook that sets tools, rules, review and measurement for AI-assisted development.",
          ["approved tools and accounts; what data may go in; who administers seats and policies",
           "shared context in the repository: AGENTS.md and tool files, skills, custom agents, MCP configuration, reviewed like code",
           "rules of review: AI-written code gets the same or more review; tests required; no merging what you don't understand",
           "learning and juniors: use assistants to learn, explain and explore, but practise the fundamentals; pair on reviews",
           "measure: cycle time, change failure rate, review time and developer surveys, not lines of code or acceptance rates alone",
           "revisit every few months: tools, plans and models change quickly"],
          "a one-page playbook with six headings, then a small dashboard of team metrics before and after."),
        L("Capstone: ship a feature end to end with an AI assistant", 6,
          "Combine everything into one workflow: issue, plan, tests, agent build, review, security checks and pull request.",
          ["the workflow on one page: write the issue, plan, tests first, build in small steps with an agent, review the diff, run scanners, open a pull request with a clear description",
           "where each tool fits: completions while you type, chat to plan, an agent for the edit-run-fix loop, an AI reviewer as first pass",
           "checkpoints where a human decides: the plan, the tests, the final diff, the merge",
           "the capstone feature: an order summary report in `shoplite`, done the same way in the lab",
           "how to keep improving: update the instruction file when the agent makes the same mistake twice",
           "where to go next: keep up with tool changes from their official docs and changelogs"],
          "the full workflow as a horizontal timeline with a human checkpoint icon at four points."),
    ],
    "labs": [
        LAB("Lab: Capstone: ship an order summary feature through a pull request", 4, 20,
            ["Open an issue in your repository for an `order_summary` report (requirements in the guide) and create a branch for it.",
             "Plan with the assistant, write the failing tests first and commit them, then let an agent implement the feature in small steps.",
             "Review the diff with the checklist, run pytest and Bandit, update AGENTS.md with one lesson learned.",
             "Open a pull request that links the issue, describes the change and notes the AI assistance, review it yourself on GitHub, and merge it."],
            "The pull request is merged, its tests pass on main, and the issue is closed by the merge.",
            "Delete the Codespace when you have finished the course (github.com/codespaces > ... > Delete) so it stops using storage; keep or delete the repository as you like."),
    ],
    "quiz": {"focus": [
        "What a cloud agent does with an assigned issue",
        "Writing an issue a cloud agent can act on",
        "Why branch protections still apply to an agent's pull request",
        "What a non-interactive agent run is",
        "Least-privilege permissions for an agent in GitHub Actions",
        "Running an agent on pull requests from forks",
        "What belongs in a team playbook for AI tools",
        "Metrics that show real impact vs vanity metrics",
        "Where a human must decide in an AI-assisted workflow",
        "Updating the instruction file when the agent repeats a mistake",
    ]},
})


OUTLINE = {
    "slug": SLUG,
    "title": "AI Coding Assistants for Engineers",
    "subtitle": "Use GitHub Copilot, Claude Code, Codex and Grok Build (formerly Cursor) well: context, prompting, agents, review, tests, security and team practice",
    "level": "intermediate",
    "project": "A small Python package, shoplite (prices, discounts, coupons and CSV import), in the learner's own GitHub "
               "repository and Codespace, improved across the labs with an instruction file, plan-first changes, an IDE "
               "agent and a terminal agent, a reusable skill, test-first work, debugging, security scanning and a "
               "final feature shipped through a pull request",
    "prerequisites": ["git-for-beginners"],
    "page": {
        "description": (
            "<p>AI coding assistants now write a lot of code. <strong>AI Coding Assistants for Engineers</strong> is "
            "about using them well on real engineering work: giving them the right context, prompting with a plan, "
            "running agents in the IDE and the terminal safely, and reviewing, testing and securing what they produce. "
            "It is vendor-neutral: the same patterns are shown with GitHub Copilot, Claude Code, OpenAI Codex, "
            "Grok Build (formerly Cursor) and Gemini CLI, so you can apply them with the tools your team uses.</p>"
            "<p>Each section has short video lessons, a 10-question quiz with explained answers and guided labs in a "
            "GitHub Codespace on free tiers. Across the labs you improve one small Python project: an instruction file, "
            "plan-first changes, agent mode and a terminal agent, a reusable skill, tests first, debugging, "
            "security scanning, and a final feature shipped through a pull request.</p>"
        ),
        "highlights": [
            "Vendor-neutral: GitHub Copilot, Claude Code, Codex, Grok Build (formerly Cursor) and more",
            "Project instruction files (AGENTS.md, CLAUDE.md, Copilot instructions) that make answers better",
            "Agents in the IDE and the terminal, with permissions, approvals and sandboxes",
            "Reviewing, testing and debugging AI-written code with checklists that catch real bugs",
            "Security, secrets, hallucinated packages and licensing, with automated scanning",
            "Guided labs in a GitHub Codespace on free tiers, ending with a feature shipped by pull request",
        ],
        "who_this_is_for": [
            "Software, cloud and DevOps engineers who use or are starting to use AI coding assistants",
            "Tech leads who want clear team rules for AI-assisted development",
            "Engineers who want faster work without giving up code quality and security",
        ],
        "prerequisites": [
            "You can read and write basic code (the labs use simple Python)",
            "Basic Git and GitHub: commit, branch, push and pull requests",
            "A free GitHub account; the labs use free tiers and need no credit card",
        ],
        "learning_outcomes": [
            "Choose the right kind of AI coding tool for a task: completions, chat, IDE agent, terminal agent or cloud agent",
            "Give assistants the right context with project instruction files such as AGENTS.md",
            "Prompt for code with a goal, context, constraints and a check, and plan before building",
            "Run IDE and terminal agents with safe permissions, approvals and sandboxes",
            "Extend agents with MCP servers, skills, custom agents and hooks",
            "Review, test and debug AI-written code, and keep history small and reversible",
            "Prevent security flaws, secret leaks, hallucinated dependencies and licensing problems",
            "Set up team practices for AI assistants, including cloud agents and agents in CI",
        ],
        "seo_title": "AI Coding Assistants Course: Copilot, Claude Code, Codex",
        "seo_description": "Use AI coding assistants well: context, prompting, IDE and terminal agents, code review, tests, security and team practice, with hands-on labs.",
        "tools": ["GitHub Copilot", "Claude Code", "OpenAI Codex", "Grok Build", "GitHub Codespaces", "VS Code"],
    },
    "sections": S,
    "notes": [
        "Vendor-neutral course for working engineers. Show patterns with several tools (GitHub Copilot, Claude Code, OpenAI Codex CLI and cloud, Grok Build, Gemini CLI and Antigravity CLI) and say that menus and features change: point to each tool's official documentation. Never invent prices, request limits, model names or plan contents; describe plans qualitatively (free tier with monthly limits, paid individual plans, business plans with admin and data controls) and say 'check the current plans page'.",
        "Facts checked against official docs on 22 Dec 2026: Cursor was renamed Grok Build on 30 Nov 2026 (docs at docs.grok.com/build; rules in .cursor/rules/*.mdc; reads AGENTS.md; Cloud Agents on Premium plans and above, Bugbot billed by usage) - write 'Grok Build (formerly Cursor)' at first mention. GitHub Copilot: plans Free, Pro, Pro+, Max, Business, Enterprise; usage counted in AI credits since 1 June 2026 (premium requests retired); Free includes completions, chat, limited agent mode, MCP and Copilot CLI; the coding agent is now called Copilot cloud agent (paid plans; assign an issue, which is in public preview; works in a cloud environment, GitHub Actions being one option; opens a PR); Copilot CLI is the `copilot` command (npm install -g @github/copilot, needs Node 22+, or curl -fsSL https://gh.io/copilot-install | bash), sign in with /login, approval prompts per tool, --allow-all/--yolo only in a sandbox, --prompt for non-interactive use; instruction files .github/copilot-instructions.md, .github/instructions/*.instructions.md (applyTo), AGENTS.md (nearest wins); Agent Skills in .github/skills, .claude/skills or .agents/skills, used by VS Code agent mode, Copilot CLI and the cloud agent; content exclusion is Business/Enterprise only and not a security boundary. Claude Code: no free plan (Pro, Max, Team, Enterprise or API billing); native installer; CLAUDE.md scopes and @imports, also reads AGENTS.md when there is no CLAUDE.md; permission modes default, acceptEdits, plan, auto, dontAsk, bypassPermissions; allow/ask/deny rules in .claude/settings.json (deny wins); hooks; subagents in .claude/agents; skills in .claude/skills (custom slash commands merged into skills); claude mcp add, .mcp.json; claude -p; /rewind checkpoints; /sandbox. Codex CLI: npm install -g @openai/codex; sign in with a ChatGPT plan (Plus and above include the CLI) or an API key; sandbox read-only / workspace-write / danger-full-access; reads AGENTS.md; codex exec. Gemini CLI: the free individual tier ended 18 June 2026 (users moved to Antigravity CLI, agy); still works with paid licences or API keys; GEMINI.md. MCP: spec stewarded with AGENTS.md by the Agentic AI Foundation (Linux Foundation); tools are arbitrary code execution; untrusted tool descriptions; no token passthrough; least privilege.",
        "Labs run in GitHub Codespaces on the learner's own private repository `ai-assist-lab`, created in lab 01-1 from a setup script in the guide (a small stdlib-only Python package `shoplite` with pytest tests and one planted rounding bug; the exact files are in the lab guide). Tools: GitHub Copilot Free in the Codespace (chat, Plan and Agent in VS Code) and GitHub Copilot CLI as the free terminal agent; learners who already have Claude Code or Codex CLI may use those instead. Personal accounts get a monthly free Codespaces allowance (check the current billing docs). No step needs a credit card. Each lab picks up the repository where the previous lab left it.",
        "Research claims are stated with their source named: Veracode 2025 GenAI Code Security Report (about 45% of generated code samples failed security tests); USENIX Security 2025 package hallucination study (at least 5.2% commercial, 21.7% open-source models); METR July 2025 study (experienced OSS developers 19% slower with early-2025 tools, believing they were faster); DORA 2025 (AI as an amplifier). No other numbers.",
        "Lessons are course-only and may say 'next, we'll look at ...' by topic; reused library lessons (core-ai.02, .03, .05, .09, .10, .12, core-ai-risk.01, .02) keep their videos, whose jobs name no course.",
    ],
    "source": "planned in a Claude session; content written in the session (owner, 22 Dec: no API key)",
}


def main() -> int:
    errs = validate_outline(OUTLINE)
    if errs:
        print("problems:\n  " + "\n  ".join(errs))
        return 1
    save_outline(OUTLINE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
