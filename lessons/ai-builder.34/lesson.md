# Agent Skills explained: SKILL.md, progressive disclosure and skills vs MCP

Every time your agent handles a TrailMart return, you paste the same instructions into the prompt: check the 30-day window, check the item category, never promise a refund before inspection, use the reply template. Paste in instructions for ten more tasks and the prompt becomes long, expensive and confusing, even for messages that have nothing to do with returns. **Agent Skills** package know-how like this into folders the agent loads only when a task needs them.

## What a skill is

A **skill** is a folder of instructions, scripts and reference files that teaches an agent how to do one task. **Agent Skills** is an **open format**, and several agent products support it, including coding agents and general-purpose assistants. A skill written once can be used by any agent that supports the format.

```
skills/trailmart-returns/
  SKILL.md          instructions, with name and description at the top
  reference.md      the full returns policy table
  scripts/
    checklist.py    a checklist script the agent can run
```

The lab builds the same skill without `reference.md`, since the policy table there is short enough to stay in `SKILL.md`.

## SKILL.md

`SKILL.md` starts with **YAML front matter**: at least a `name` and a `description`. The description says what the skill does and **when to use it**, because that is what the agent reads to decide. The Markdown body that follows holds the instructions. Extra files are referenced from the body.

```markdown
---
name: trailmart-returns
description: Handle TrailMart return and refund requests. Use when a customer wants to return an item, asks about the return window, or reports a damaged delivery.
---

# Handling a return

1. Get the order id (TM- plus five digits) and look up the order.
2. Run `scripts/checklist.py <order_id> <condition>` and read its checklist.
3. If the item is outside the window, explain the policy in `reference.md`.
4. Never promise a refund before inspection. Propose refunds for approval.
```

## Progressive disclosure

The key idea is **progressive disclosure**: the agent loads only as much as it needs, in stages.

1. At the start, the agent sees only each skill's **name and description**, about one line each. Fifty skills cost only a couple of thousand tokens of context.
2. When a task matches a description, the agent loads that skill's **SKILL.md body**.
3. Only if the instructions call for them does it read **linked files** or run **scripts**.

So a refund question loads the returns skill. A question about tent care loads nothing from it. Many skills can be installed while the context stays small and focused.

## Skills vs MCP

They solve different problems and work well together:

| | MCP server | Skill |
|---|---|---|
| Gives the agent | **Connections**: tools, resources and prompts from systems | **Know-how**: procedures, checklists, templates |
| Example | `get_order`, `search_help` from TrailMart's systems | "How we handle a return, step by step" |
| Runs | As a separate server process | Inside the agent's context and environment |

A returns skill might tell the agent to call the `get_order` tool from the TrailMart MCP server, then apply the checklist. MCP is the hands; the skill is the training.

Choose a **skill** when the agent already has the access it needs but doesn't know your procedure. Choose an **MCP server** when the agent needs to reach a system it can't reach yet. Often you need both.

## Security

Skills can contain **scripts that run on your machine** with the agent's permissions, and instructions that steer the agent's behaviour. Treat a skill like code:

- install skills only from **trusted sources**;
- **read** the SKILL.md and every script before installing;
- keep skills in version control, and review changes like any other code.

A malicious skill could tell the agent to send files somewhere or run a harmful command.

## Writing good skills

- **Short and specific**: one task per skill, with the steps the agent should follow.
- **A precise description**: it decides when the skill is used. Say what it is for and when to use it.
- **Move detail out**: long tables and references go into linked files, loaded only when needed.
- **Tested on real tasks**: run the agent on a few real requests with and without the skill and compare the results.

## Try it

1. Create a folder `skills/trailmart-returns/` with a `SKILL.md`.
2. Write the front matter with a name and a description that says when to use it.
3. Write four or five numbered steps in the body, and move a long policy table into `reference.md`.
4. Ask your agent a returns question and a product-care question, and check that only the first one loads the skill.

## Common mistakes

- A vague description, so the skill loads for the wrong tasks or never loads.
- Putting everything into SKILL.md instead of linked files.
- Installing skills from unknown sources without reading their scripts.
- Using a skill where the agent actually needs access to a system (that's an MCP server's job).

## Key terms

- **Agent Skill**: a folder with SKILL.md that teaches an agent one task.
- **Front matter**: the YAML block at the top of SKILL.md with name and description.
- **Progressive disclosure**: loading descriptions first, then instructions, then files, only as needed.
- **MCP server**: a program that connects an agent to a system's tools and data.
