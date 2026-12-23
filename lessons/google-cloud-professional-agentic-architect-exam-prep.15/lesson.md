# Agents CLI: skills, plugins, and agent mode vs human mode

You have built a support-desk agent with the Agent Development Kit (ADK). Now three teams want their own versions. Each needs slightly different skills, and each must be deployed and kept up to date. Doing that by clicking through the console for every agent is slow and hard to repeat. Agents CLI in Agent Platform moves this work to the terminal. There it can be scripted, reviewed, and run by a coding agent as well as by you.

## What Agents CLI is for

Agents CLI is the command-line tool in Agent Platform for the whole life of an agent:

- **Create** a new agent project with the expected layout.
- **Run** and test the agent locally while you build it.
- **Deploy** it to a managed runtime such as Agent Runtime (formerly Agent Engine).
- **Manage** deployed agents: list them, roll out changes and retire the ones nobody needs.

Why use a terminal tool for this? You can save commands in scripts and keep them in the repository. You can review them like code and repeat them exactly. You can't do any of that with a series of console clicks.

> Agents CLI is new and changes quickly. This lesson teaches the ideas and the decisions, not the syntax. For exact command names, flags and output, run the CLI with `--help` and check the current Agent Platform documentation.

## Skills and plugins

The two words sound alike, but they do different jobs.

| | Skill | Plugin |
|---|---|---|
| What it is | Packaged instructions, sometimes with scripts, for one job | Behaviour added across the whole agent |
| When it applies | Loaded when a task needs it | Runs around every relevant call |
| Example | Look up a support ticket | Log every tool call, or check a policy |

A **skill** teaches an agent how to do one kind of task. The agent loads it only when the task needs it, so the agent's main instructions stay short the rest of the time. Teams can share skills through Skill Registry, so many agents can reuse one reviewed skill instead of each keeping its own copy.

A **plugin** changes behaviour across the whole agent, whatever the task. It hooks in around calls. That makes it the right place for cross-cutting work such as logging, metrics or a policy check.

With Agents CLI, you add skills and plugins to an agent's configuration instead of copying code between projects by hand. For the exact way to add, list or remove them, check `--help` and the current documentation.

A simple rule: if it describes *how to do a task*, make it a skill. If it must happen *on every call*, make it a plugin.

## Agent mode vs human mode

The exam guide names these two modes directly. The question behind them is simple: who is driving the CLI? In the Agents CLI reference, you choose between them with flags:

| | Human mode | Agent mode |
|---|---|---|
| Who drives | A person types the commands | A coding agent, such as Antigravity, runs the commands |
| How you get it | Add `-i` (`--interactive`): the CLI prompts for missing values and asks for confirmations | The default (the reference calls it programmatic mode): every required value is passed as a flag, and the CLI does not stop to ask |
| Confirmations | You answer them at the keyboard | Add `-y` (`--yes`, `--auto-approve`) to skip prompts and use the defaults |

For example, `agents-cli create my-agent -i` walks a person through the choices, while `agents-cli create my-agent -y` creates the project with the defaults and never waits for a keypress.

The mode changes how the CLI talks to its caller. It does not change what the caller is allowed to do. In agent mode, the coding agent should still work with scoped, short-lived credentials and least-privilege roles, and `-y` should not replace a person reviewing what it deploys. Flags can change between releases, so check `agents-cli --help` and the current Agents CLI reference.

## Pairing Agents CLI with Antigravity

Antigravity is Google's agent-first development environment (CLI, SDK and app). The exam guide pairs it with Agents CLI to **build, scale, govern and optimise** deployed agents. The loop looks like this:

1. You give Antigravity a goal, for example "add a refund skill to the support-desk agent".
2. Antigravity drives Agents CLI in agent mode: it passes every value as a flag, so the CLI never stops to ask.
3. The CLI builds and deploys the change, then reports status back in a form the coding agent can read.
4. Antigravity shows you the changes, and you approve or reject them.

Governance stays with you: registered skills, scoped identities and a person reviewing each deployment.

## Worked example: the support-desk agent from the terminal

The session below follows the support-desk agent from a new project to a deployed agent. It describes each step rather than giving commands, because the command names change. Find each one in `--help`.

| Step | What you do | Why |
|---|---|---|
| 1 | Create the support-desk agent project | You get the expected layout |
| 2 | Add a ticket lookup skill | The agent learns one job, loaded only when needed |
| 3 | Add a logging plugin | Every tool call is recorded |
| 4 | Run the agent locally and try a few tickets | You catch mistakes before deploying |
| 5 | Deploy it to Agent Runtime | It runs on a managed runtime |
| 6 | List your deployed agents | You confirm it is there |

If Antigravity runs these steps for you, it uses agent mode and passes every value as a flag. If you type them yourself, you can add `-i` and answer the prompts. The steps and the result are the same either way.

## Try it

1. Open Cloud Shell in your lab project.
2. Check the current Agent Platform documentation for how to install or open Agents CLI in your environment.
3. Run the CLI's top-level help (`--help`). Find the commands for creating, running, deploying and listing agents.
4. Run `agents-cli create --help` and find the `-i` (`--interactive`) and `-y` (`--auto-approve`) options. Note which one a person would use and which one a coding agent would use.
5. Create a test agent project in a new folder named `cli-test` in your home directory, as the documentation shows. Do not deploy it.
6. Clean up: delete the folder with `rm -rf ~/cli-test`. Nothing was deployed, so nothing else needs removing.

## Exam tips

- If a scenario has a coding agent such as Antigravity running the CLI unattended, think **agent mode** (all values as flags, `-y` to skip prompts). If a person is at the keyboard, think **human mode** (`-i` for interactive prompts).
- Separate skills from plugins: a skill is task knowledge loaded when needed; a plugin is behaviour applied across every relevant call (logging, policy checks).
- Agent mode does not grant extra permissions. Least privilege, scoped credentials and human review still apply.
- Agents CLI covers the agent lifecycle from the terminal: create, run, deploy, manage. Paired with Antigravity, it helps build, scale, govern and optimise deployed agents.
- Don't memorise flags. The exam tests decisions, and the commands change quickly.

## Key terms

- **Agents CLI**: the command-line tool in Agent Platform to create, run, deploy and manage agents.
- **Skill**: packaged instructions, sometimes with scripts, for one job, loaded when a task needs it.
- **Plugin**: an extension that adds behaviour across the whole agent, around its calls.
- **Human mode**: the CLI used by a person, with interactive prompts and confirmations (`-i`, `--interactive`).
- **Agent mode**: the CLI used by a coding agent: every value passed as a flag (the reference calls this programmatic mode), with `-y` (`--auto-approve`) to skip prompts.
- **Antigravity**: Google's agent-first development environment (CLI, SDK and app).
- **Skill Registry**: a place to share skills across agents.
