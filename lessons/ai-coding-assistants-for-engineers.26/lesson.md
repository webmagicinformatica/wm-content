# A team playbook for AI coding assistants

Three engineers on one team use three different assistants. One pastes customer data into prompts, one refuses to use AI at all, and nobody is sure who pays for which seat. Each choice made sense to the person who made it, but together they add risk and confusion. A short **team playbook** fixes this: one page that says which tools you use, how you use them, how you review their output and how you know it's working.

## One page, six headings

A playbook isn't a policy binder. It's one page your team actually reads, kept in the repository or the team wiki:

1. **Tools and accounts**
2. **Shared context in the repository**
3. **Rules of review**
4. **Learning and juniors**
5. **Measuring impact**
6. **When to revisit**

## Tools, data and admins

- **Approved tools and accounts.** Name the tools and the plans. Business and enterprise plans usually give admins data and policy controls that personal plans don't, so say which accounts people should sign in with. Check the current plans pages rather than copying details into the playbook.
- **What data may go in.** Be concrete: "source code from our repositories: yes; customer data, credentials and production logs: never." Link to your company's data policy.
- **Who administers seats and policies.** Name a person or a team, so people know who to ask when a tool, a model or a setting changes.

## Shared context, reviewed like code

The instructions your assistants follow should live in the repository, not on one person's laptop:

- `AGENTS.md` and tool-specific files such as `.github/copilot-instructions.md` or `CLAUDE.md`
- skills (for example in `.github/skills` or `.claude/skills`)
- custom agents and subagents
- MCP configuration such as `.mcp.json`

Commit them, so every teammate and every assistant starts from the same rules. Then **review changes to them like code**. A new MCP server or a looser permission rule deserves the same care as a new dependency, because it changes what an agent can read and do.

## Rules of review

- AI-written code gets the **same review as any other code, or more**.
- Changes need **tests**, and nobody edits a test just to make it pass.
- **Don't merge what you can't explain.** If the author can't walk a reviewer through the change, it isn't ready.
- Disclose AI assistance in the pull request description where your policy asks for it.

## Learning and juniors

Assistants are useful for learning: ask them to explain unfamiliar code, compare two approaches or explore a new library. The risk is skipping the practice that builds judgement. Ask juniors to write some code and debug some problems without help, and to explain any AI-written change they submit. **Pair on reviews**: a senior and a junior reading an agent's diff together teaches both of them more than either would learn alone.

## Measuring impact

Easy numbers are often the wrong ones.

| Measure this | Not this alone |
|---|---|
| Cycle time (first commit to production) | Lines of code written |
| Change failure rate | Suggestion acceptance rate |
| Review time | Number of prompts or chats |
| Developer surveys | How fast it feels |

Delivery metrics such as cycle time and change failure rate tell you whether you ship better software. Review time matters because AI can move work from writing code to reviewing it. Surveys tell you how people actually experience the tools.

Feelings are not enough. A METR study published in July 2025 found that experienced open-source developers were 19% slower on their own repositories with early-2025 AI tools, while believing they had been faster. The DORA 2025 report describes AI as an **amplifier**: it magnifies a team's existing strengths and weaknesses. So compare your numbers before and after adoption, and look at the whole delivery system, not just typing speed.

## When to revisit

Tools, plans and models change quickly. Put a date on the playbook and review it every few months: are the approved tools still the right ones, are the rules followed, and what do the metrics say?

## A worked example

A small playbook for the team that owns `shoplite` might read:

```markdown
# AI playbook: shoplite team (review by: next quarter)

Tools: GitHub Copilot Business; Claude Code on the team plan. Sign in with work accounts only.
Data: code from our repos is fine. No customer data, keys or production logs in prompts.
Admin: the platform team manages seats and policies.
Context: AGENTS.md, .github/skills and .mcp.json are reviewed like code.
Review: same review as human code; tests required; don't merge what you can't explain.
Learning: juniors explain every AI-assisted change in the pull request; pair on reviews monthly.
Measure: cycle time, change failure rate, review time and a short survey each quarter.
```

## Try it

1. Copy the example above into a new file, `docs/ai-playbook.md`, in a repository you own.
2. Replace each line with your team's real answer. Leave a heading blank only if you need someone else to decide it, and write who.
3. Open a pull request with the file and ask one teammate to review it.
4. Clean up: if this was only practice, close the pull request and delete the branch.

## Common mistakes

- Writing a long policy nobody reads instead of one page.
- Keeping instruction files and MCP configuration on personal machines.
- Celebrating acceptance rates or lines of code as proof of impact.
- Banning assistants for juniors instead of teaching them to use one well.
- Writing the playbook once and never revisiting it.

## Key terms

- **Team playbook**: a short, shared agreement on tools, data, review and measurement for AI-assisted work.
- **Cycle time**: the time from the first commit of a change to running in production.
- **Change failure rate**: the share of deployments that cause a failure needing a fix.
- **Vanity metric**: a number that is easy to count but doesn't show real outcomes.
- **Amplifier**: DORA's description of AI, which magnifies a team's existing strengths and weaknesses.
