# AI-assisted development with Kiro: specs, steering, hooks, code review and security scanning

You ask an AI assistant to "add password reset to the app". Thirty seconds later you have 400 lines of code. It compiles. But does it expire the reset link? Does it log the token? Does it use a library that doesn't exist? AI-assisted development is now part of a developer's daily work, and part of what employers expect. The skill isn't getting code quickly; it's getting **correct, secure** code you understand.

## What AI-assisted development covers

- **Code generation** from a description, a spec or a comment.
- **Intelligent completion** as you type.
- **Automated code review**: an agent reads a change and points out bugs, risks and style problems.
- **Refactoring suggestions**: simpler structure, removed duplication, newer APIs.
- **Security scanning**: secrets, vulnerable dependencies and insecure patterns.

## Kiro

**Kiro** is AWS's agentic development environment: an IDE and a command-line tool (Kiro CLI) where an AI agent can read your project, plan work, edit files and run commands, with you approving the steps. It supports quick conversational changes ("vibe" requests) for small fixes and experiments, and a more structured **spec-driven** workflow for features other people will build on and maintain.

Amazon Q Developer's IDE plugins and paid subscriptions reach **end of support on 30 April 2027**, and new sign-ups closed in May 2026; AWS points developers to Kiro.

## Spec-driven development

For a real feature, Kiro turns a one-line prompt into a **spec** before writing code. A spec is three Markdown files in `.kiro/specs/<feature>/`:

| File | What it holds |
|---|---|
| `requirements.md` | user stories with acceptance criteria ("WHEN a user requests a reset THEN the system SHALL email a link that expires in 30 minutes") |
| `design.md` | the technical design: components, data models, APIs, error handling, testing approach |
| `tasks.md` | a numbered list of small implementation tasks, each traced to requirements |

You review and edit each file before moving on, then run the tasks one at a time and review each change. The spec is where you catch "the link never expires" **before** any code exists, and it stays in the repository as living documentation.

## Steering files

**Steering files** in `.kiro/steering/` are Markdown files that give the agent lasting project knowledge: the product's purpose, the tech stack, folder structure and your rules ("use the AWS SDK for Python, boto3", "all handlers log in JSON", "never log tokens"). They can apply always, only to matching files, or only when you include them. Steering means you don't repeat the same instructions in every prompt, and the agent's output follows your team's conventions.

## Agent hooks

**Agent hooks** run an agent action automatically when something happens in the IDE: a file is saved, created or deleted, a prompt is submitted, or the agent finishes, or you trigger one by hand. Examples:

- When a handler file is saved, update its unit tests.
- When any file is saved, scan it for hard-coded secrets and warn.
- When an API changes, update the README.

Hooks turn good habits into automation that runs every time.

## MCP servers

The **Model Context Protocol (MCP)** connects the agent to tools and data. You configure MCP servers in Kiro, for example the **AWS Documentation** MCP server (so answers cite current docs) or the **AWS API** MCP server (so the agent can run AWS CLI calls you approve). Give MCP servers the least privilege they need, as you would any tool.

## Reviewing AI output: you own the code

Generated code is a draft from a fast but fallible colleague:

- **Read every diff**; don't accept changes you can't explain.
- **Run the tests** and add tests for the acceptance criteria.
- Check for **invented APIs** or parameters, **insecure defaults** (wildcard IAM policies, public buckets, disabled TLS checks) and **leaked secrets**.
- Check new **dependencies**: do they exist, are they maintained, are their licences acceptable?

## Security scanning in the loop

Combine the agent's own review with tools that don't guess: secret scanning before commit (a hook or a pre-commit tool), dependency scanning in the pipeline, and **Amazon Inspector**, which scans AWS Lambda functions and container images in Amazon ECR for vulnerabilities.

## Worked example

Prompt: "Add password reset." Kiro writes `requirements.md`; you add "the link expires after 30 minutes and can be used once". `design.md` stores a hashed token with a TTL in DynamoDB. `tasks.md` lists five tasks. A steering file says "never log tokens", so the generated handler logs only the request ID. A save hook updates the unit test each time you edit the handler, and a second hook flags an access key someone pasted into a test file.

## Try it

You can practise the file layout in CloudShell, then open the folder in Kiro on your own computer if you use it.

```bash
mkdir -p demo/.kiro/steering demo/.kiro/specs/password-reset && cd demo
printf "# Tech\n- Python 3 and boto3\n- Never log tokens or secrets\n" > .kiro/steering/tech.md
printf "WHEN a user requests a reset THEN the system SHALL email a link that expires in 30 minutes\n" \
  > .kiro/specs/password-reset/requirements.md
echo 'KEY = "AKIAIOSFODNN7EXAMPLE"' > app.py
grep -rnE "AKIA[0-9A-Z]{16}" . && echo "secret found"
```

1. The `grep` line is the kind of check a save hook runs: it finds AWS's documented example key.
2. Clean up: `cd .. && rm -rf demo`.

## Exam tips

- Turning a prompt into requirements, design and tasks before code: **spec-driven development** in Kiro.
- Project rules the agent always follows: **steering files**. Automatic actions on file events: **agent hooks**.
- Connecting the agent to docs and tools: **MCP servers**.
- AI output must be reviewed, tested and scanned; the developer stays responsible.
- Vulnerabilities in Lambda code and container images: **Amazon Inspector**.

## Key terms

- **Spec**: requirements, design and tasks files that guide the agent.
- **Steering file**: lasting project context and rules for the agent.
- **Agent hook**: an automated agent action triggered by an IDE event.
- **MCP**: a protocol that connects AI agents to tools and data.
