# AZ-400 retires on 1 February 2027: what changed and what it means for you

You may have studied for AZ-400, or seen it on a job advert. Microsoft is replacing it. Knowing exactly what changes, and what doesn't, tells you how much of what you already know still counts.

## The dates

- **Autumn 2026:** AZ-401, "Designing and Implementing Microsoft Agentic DevOps Solutions", opens in **beta**. It leads to a new certification, **Microsoft Certified: Agentic DevOps Engineer Expert**.
- **December 2026:** general availability was planned for this month. When this was written (late December 2026) the exam and certification pages still said **beta**, English only, with no free Practice Assessment yet.
- **1 February 2027:** Microsoft retires **AZ-400**, the **DevOps Engineer Expert** certification and its **renewal assessment**.

Exam details change often, so check the AZ-401 exam page and the certification page before you book.

## What stays the same

AZ-401 keeps AZ-400's five skill areas and most of their content:

| Kept from AZ-400 | Where it sits in AZ-401 |
|---|---|
| Azure Boards, flow of work, metrics, wikis | Processes and communications |
| Branching strategies, branch policies, repository permissions | Source control strategy |
| Azure Pipelines and GitHub Actions YAML, templates, environments, agents and runners | Build and release pipelines |
| Azure Artifacts and GitHub Packages, testing, deployment strategies, infrastructure as code | Build and release pipelines |
| Service connections, managed identities, Azure Key Vault, GitHub Advanced Security, Defender for Cloud | Security and compliance plan |
| Azure Monitor, Application Insights, KQL, dashboards | Instrumentation strategy |

If you prepared for AZ-400, almost everything you learned is still on the new exam.

## What is new in AZ-401

The new word in the title is **agentic**: AI agents that plan and carry out tasks. The skills list adds:

- **GitHub Copilot** across the lifecycle: writing pipeline YAML, documentation, tests and queries, and **Copilot cloud agent** working on issues and opening pull requests.
- **MCP servers**: the Azure DevOps MCP server and the GitHub MCP server, which give AI tools access to work items, repositories and pipelines.
- **Rules for agents**: instruction files, skills and loops, and branch protection that governs what Copilot can change.
- **GitHub Agentic Workflows**: automation written in Markdown that an AI agent runs inside GitHub Actions, with guardrails.
- **AI agents for operations**: **Azure SRE Agent** and the **Azure Copilot Observability Agent**, plus Copilot agent logs and natural-language log queries.
- **Git skills**: Git worktrees, Git hooks, recovering or removing data with Git, and migrating repositories from Azure DevOps to GitHub.

## What got lighter

- **Build and release pipelines** drop from 50–55% of AZ-400 to **35–40%** of AZ-401. Processes, security and instrumentation each grow to 15–20%.
- Some AZ-400 topics are no longer listed: Git LFS and Scalar for large repositories, Azure Deployment Environments, migrating classic pipelines to YAML, and Azure Automation State Configuration.

The weight shift matters for study time: monitoring and security are no longer topics you can skim.

## What it means for you

- **You booked AZ-400 already:** an exam you pass before the retirement date counts toward DevOps Engineer Expert under the rules in place on that day. After 1 February 2027 you can't take AZ-400, so plan for AZ-401.
- **You hold DevOps Engineer Expert:** you keep the badge you earned and it stays on your transcript. Renewal ends with the renewal assessment, and Microsoft hadn't published a transition path for holders when this was written, so watch the certification page.
- **You are starting now:** go straight to AZ-401. Check its prerequisites on the certification page, because sources disagreed during the beta.

In every case, look at your Microsoft Learn profile and the official pages, not forum posts, for the current rules.

## Exam tips

- Learn the AZ-401 weights: processes 15–20%, source control 10–15%, pipelines 35–40%, security 15–20%, instrumentation 15–20%.
- Expect AI questions in every domain, not only in one section: Copilot in pipelines, MCP in planning, agents in monitoring.
- Don't drop classic DevOps skills; most questions still test them.
- Use current names: Copilot cloud agent (formerly Copilot coding agent) and Microsoft Entra ID.

## Key terms

- **AZ-401**: the exam for Microsoft Certified: Agentic DevOps Engineer Expert.
- **Beta exam**: an early version used to check questions before general availability; scoring can take longer.
- **Retirement**: the date after which an exam or certification can no longer be taken or renewed.
- **Agentic**: describes AI agents that plan and carry out multi-step tasks with tools.
