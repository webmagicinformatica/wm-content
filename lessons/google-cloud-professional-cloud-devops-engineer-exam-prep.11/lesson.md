# AI for DevOps: Gemini Cloud Assist, Antigravity, the Gemini CLI and MCP servers

A Cloud Run service starts returning 500 errors at 2 a.m. You could open the logs, the metrics and the deploy history one by one. Or you could ask an assistant, "Why is `hello-devops` failing?", and have it read those for you and suggest a fix. That speeds things up, as long as you control what the assistant can see and change.

## Gemini Cloud Assist

**Gemini Cloud Assist** is the AI assistant built into the Google Cloud console. You open it from the console and ask in plain language. Typical uses:

- **Design**: describe an application and get a suggested architecture, which can feed Application Design Center.
- **Explain**: ask what a resource is, how it is configured, or what an error message means.
- **Investigate**: start an investigation from an error or alert; it looks at logs, metrics and recent changes and suggests likely causes.
- **Cost**: ask what drives your bill or where you could save.

It works with **your** permissions: it can only see what you can see. Treat its answers as a strong first draft, and check them against the evidence.

## Antigravity

**Antigravity** is Google's agent-first development environment. It looks like a code editor, but the main idea is that **agents** do multi-step work: they plan a change, edit files across the codebase, run commands and tests, and report back with what they did, such as a plan, a list of tasks and the results.

The key habit is **review before you accept**. Read the plan, read the diff, look at the test results, and only then keep the change. Antigravity is new and changes quickly, so check the current documentation for its features and settings.

## The Gemini CLI

The **Gemini CLI** is an open-source AI agent for the terminal. You start it with `gemini`, then ask it to explain code, write a script, run commands or edit files. It is **preinstalled in Cloud Shell**, which makes it an easy place to try. Before it runs a command or changes a file, it shows you what it wants to do and asks for approval, unless you have told it to trust that tool.

## The Model Context Protocol (MCP)

An assistant on its own only knows what is in its prompt. The **Model Context Protocol (MCP)** is an open standard that lets an agent discover and call **tools** and read **data** that a server offers. An **MCP server** might offer tools such as "list services", "read logs" or "run a gcloud command". The agent (the **client**) decides when to call them, and the results come back into the conversation.

Google provides several MCP servers:

- The **gcloud MCP server**, a local server that runs gcloud commands for the agent.
- **Google Cloud managed MCP servers**: remote servers for individual Google Cloud services.
- **MCP Toolbox for Databases**, an open-source server for database tools.

Check the current documentation for which services have servers and how to reach them.

## Configuring an MCP server

You add servers in the agent's settings. In the Gemini CLI, that is an `mcpServers` block in `~/.gemini/settings.json` (or a project's `.gemini/settings.json`):

```json
{
  "mcpServers": {
    "gcloud": {
      "command": "npx",
      "args": ["-y", "@google-cloud/gcloud-mcp"]
    }
  }
}
```

The decisions that matter:

| Choice | Local server | Remote server |
|---|---|---|
| Where it runs | A process the agent starts on your machine | A service at a URL |
| How it talks | Standard input and output (stdio) | HTTP |
| Whose credentials | Your local login, unless you change it | Credentials sent with each request, such as OAuth |

- **Credentials**: a local gcloud server acts as whoever `gcloud` is signed in as. Never put keys or tokens in the settings file.
- **Read-only scope**: limit which tools are offered (the Gemini CLI can include or exclude tools per server), and give the identity read-only roles where you can.
- **Approval for changes**: keep confirmation on for anything that creates, changes or deletes. Don't mark a server as trusted just to avoid the prompts.

## Guardrails

Assistants make mistakes, and prompt injection (hostile instructions hidden in a file, web page or log line) can steer them. Two rules:

1. **Least privilege for the agent's identity.** Run tools as a dedicated service account with only the roles the task needs, using impersonation so there is no key file. Instructions in a prompt guide the agent; IAM is what actually stops it.
2. **Review every change it proposes.** Read the diff, run `terraform plan` on infrastructure changes, and let the normal pipeline, with its review and approval, apply them. An agent's change to production should go through the same process as a person's.

Cloud Audit Logs record what the agent's identity did, so you can check afterwards too.

## Worked example

An operator asks the Gemini CLI: "Why does `hello-devops` in us-central1 return 500 errors?" The CLI calls a tool on the gcloud MCP server to read recent error logs for the service, then another to list revisions. It finds that the errors started with the newest revision. It proposes a command to send all traffic back to the previous revision and asks for approval. The operator checks the evidence and approves; the code fix later goes through the normal pipeline. The CLI ran as a service account that can read logs and update traffic, and nothing else.

## Try it

In Cloud Shell (free):

1. Run `gemini --version` to check the CLI is there.
2. Run `gemini`, sign in if asked, and ask: "Explain what the gcloud config list command shows." Approve the command only if you are happy with it.
3. Type `/quit` to leave. Nothing to clean up.

## Exam tips

- Questions about explaining resources, investigating errors or cost questions **in the console** point to **Gemini Cloud Assist**.
- An **agent-first development environment** where agents plan, edit and test code is **Antigravity**.
- **MCP servers** expose tools and data to an agent; local servers use stdio, remote ones use HTTP.
- The strongest control over an assistant is a **least-privilege identity**, not a better prompt.
- AI-proposed infrastructure changes still go through **review, plan and the pipeline**.

## Key terms

- **Gemini Cloud Assist**: the AI assistant in the Google Cloud console.
- **Antigravity**: an agent-first development environment from Google.
- **Gemini CLI**: an open-source AI agent for the terminal, preinstalled in Cloud Shell.
- **MCP server**: a program that offers tools and data to an agent through the Model Context Protocol.
- **Prompt injection**: hostile instructions hidden in content an agent reads.
