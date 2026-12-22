# Configuring a coding agent: MCP servers, custom skills and tool access

You ask a coding agent to check which APIs are enabled in your project. It can read your files, but it has no way to reach your cloud. And if you did give it access, what would stop it from running a delete command? Configuration answers both questions.

## What you configure and why

Out of the box, a coding agent can read files, edit them and run shell commands. Everything beyond that comes from four settings:

- **MCP servers**: the extra tools the agent can reach.
- **Skills**: packaged know-how the agent loads only when a task needs it.
- **Tool access**: rules that allow, ask about or deny each tool and command.
- **Credentials**: the identity the agent and its tools run as.

The first two make the agent more capable. The last two keep it safe.

## MCP servers: local and remote

The **Model Context Protocol (MCP)** is a standard way for an agent to discover and call tools that a server offers. You list servers in a configuration file. Each server has a name and a way to reach it.

| | Local server | Remote server |
|---|---|---|
| Transport | standard input and output (**stdio**) | **HTTP** |
| Where it runs | a process the agent starts on your machine | a service at a URL |
| Credentials | your local login, unless you change it | headers or OAuth set for that server |
| Typical use | wrapping a CLI or local files | shared or managed services |

In Claude Code, a project-level `.mcp.json` file looks like this:

```json
{
  "mcpServers": {
    "gcloud": {
      "command": "npx",
      "args": ["-y", "@google-cloud/gcloud-mcp"]
    },
    "docs": {
      "type": "http",
      "url": "https://mcp.example.com/mcp"
    }
  }
}
```

The `gcloud` entry is a local server. The agent starts it with `npx` and talks to it over stdio. The `docs` entry is a remote server; its URL is a placeholder, so replace it with a real endpoint from the server's documentation.

Other agents use the same idea with different files. Gemini CLI reads an `mcpServers` block in its `settings.json`, with options to include or exclude tools per server. Antigravity has its own MCP settings. File names and fields change, so check each agent's current documentation.

## Google Cloud MCP servers

Google publishes MCP servers that let an agent read and manage cloud resources:

- The **gcloud MCP server**, a local server that runs gcloud commands for the agent. Check its README for the current install command.
- **Managed remote MCP servers** for some Google Cloud services, reached over HTTP.
- **MCP Toolbox for Databases**, an open-source server for database tools.

The list grows over time. Check the current Google Cloud documentation for which services have servers and their endpoints.

## Custom skills

A **skill** is a folder with a `SKILL.md` file and any scripts it needs. At the start, the agent reads only each skill's name and description. When a request matches the description, it loads the full instructions. This keeps the agent's context small.

```markdown
---
name: run-tests
description: Run the project's unit tests with pytest and summarise failures. Use after changing Python code.
---
# Run tests
1. Run `python -m pytest -q` from the repository root.
2. If tests fail, show the failing test names and the first error line.
3. Do not edit tests to make them pass.
```

Write the description as a clear trigger. Claude Code reads project skills from `.claude/skills/<name>/SKILL.md`; check your agent's documentation for its folder. Keep skills in the repository so they are reviewed like code.

## Allow, ask and deny

Connecting a tool is half the job. You also decide when the agent may use it. Claude Code keeps three lists in `.claude/settings.json`:

```json
{
  "permissions": {
    "allow": ["Bash(npm run test:*)", "mcp__gcloud"],
    "ask": ["Bash(git push:*)"],
    "deny": ["Bash(rm:*)", "Read(./.env)"]
  }
}
```

- **allow**: runs without a prompt (the test command and every tool from the `gcloud` server).
- **ask**: the agent stops and waits for your approval.
- **deny**: always blocked, even if the model asks.

In the default mode, most actions that are not on a list fall back to an approval prompt. Gemini CLI and Antigravity have their own allow lists, deny lists and approval settings.

## Scoping credentials

Permission rules control what the agent **tries**. Credentials control what actually **succeeds**. A local MCP server runs with your own login, so if you are a project owner, so is the agent.

- Create a **service account** with only the roles the task needs.
- Tell gcloud to **impersonate** it. You get short-lived tokens and no key file.
- Never put keys or tokens in the configuration file, a skill or a prompt.

## Worked example: one tool call

1. You ask: "List the APIs enabled in my project."
2. The model picks a tool from the `gcloud` server.
3. The agent checks its rules. `mcp__gcloud` is on the allow list, so there is no prompt.
4. The server runs gcloud as the read-only service account.
5. The list comes back and the agent answers. If the agent tried to create a bucket, IAM would refuse it.

## Try it

This uses Cloud Shell in your lab project and costs nothing.

1. Set variables:

```bash
PROJECT_ID=$(gcloud config get-value project)
ME=$(gcloud config get-value account)
SA="agent-reader@${PROJECT_ID}.iam.gserviceaccount.com"
```

2. Create the service account, give it the Viewer role and let yourself impersonate it:

```bash
gcloud services enable iamcredentials.googleapis.com
gcloud iam service-accounts create agent-reader --display-name="Coding agent read-only"
gcloud projects add-iam-policy-binding "$PROJECT_ID" --member="serviceAccount:${SA}" --role="roles/viewer"
gcloud iam service-accounts add-iam-policy-binding "$SA" --member="user:${ME}" --role="roles/iam.serviceAccountTokenCreator"
```

3. Wait a minute or two for the roles to apply, then switch gcloud to the service account:

```bash
gcloud config set auth/impersonate_service_account "$SA"
```

4. Run a read and a write. The first lists your enabled APIs, with a warning that impersonation is in use. The second fails with a permission denied error:

```bash
gcloud services list --enabled
gcloud storage buckets create "gs://${PROJECT_ID}-agent-test" --location=us-central1
```

Any gcloud-based MCP server started now inherits the same limits.

5. Clean up:

```bash
gcloud config unset auth/impersonate_service_account
gcloud projects remove-iam-policy-binding "$PROJECT_ID" --member="serviceAccount:${SA}" --role="roles/viewer"
gcloud iam service-accounts delete "$SA" --quiet
```

## Exam tips

- Local MCP servers use stdio and run on the machine; remote servers are reached over HTTP. Match the transport to where the server lives.
- Instructions and skills guide the model. Only permission rules and IAM enforce limits.
- For risky commands such as pushes or deletes, prefer **ask** or **deny** over **allow**.
- When a scenario asks for the strongest limit on cloud changes, look for a narrowly scoped identity, not a better prompt.
- Skills load full instructions only when relevant, so a good description decides when they are used.

## Key terms

- **MCP server**: a program that offers tools to an agent through the Model Context Protocol.
- **stdio**: standard input and output, the transport for local MCP servers.
- **Skill**: a folder of instructions and scripts the agent loads when a task matches its description.
- **Allow, ask and deny lists**: rules that decide whether a tool runs, waits for approval or is blocked.
- **Impersonation**: acting as a service account with short-lived tokens instead of a key file.
