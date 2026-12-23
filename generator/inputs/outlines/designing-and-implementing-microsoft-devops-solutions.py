"""The planned outline of Agentic DevOps Engineer Expert (AZ-401) Exam Prep (wm-lms BLUEPRINT, CB28-05).

The course slug is the old AZ-400 course's (`designing-and-implementing-microsoft-devops-solutions`): the owner chose on
23 Dec 2026 to retarget it to AZ-401, which replaces AZ-400 (AZ-400 retires on 1 Feb 2027), keeping the slug so
enrolments and search stay. Planned in a Claude session from the official AZ-401 study guide (read 23 Dec 2026;
generator/inputs/exam-guides/<slug>.md) and the research notes in generator/inputs/research/<slug>.md. Written in
Claude sessions (no API key, owner 22 Dec) against the generator's dry-run prompts and saved with
tools/ingest_answers.py. Run once to write courses/<slug>.yaml and the lesson and lab meta files (re-running keeps keys
by title; written work is never retitled):

    python3 generator/inputs/outlines/designing-and-implementing-microsoft-devops-solutions.py

Shared lessons from sibling Azure courses (CB30 `az-core.*`, CB26 `az-admin.*`) are listed only once they exist on
main (`RX`); re-run this script after they merge so the course picks them up.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tools.curriculum.core import validate_outline  # noqa: E402
from tools.curriculum.library import save_outline  # noqa: E402

SLUG = "designing-and-implementing-microsoft-devops-solutions"

ADO = "your own free Azure DevOps organization (dev.azure.com) and GitHub account, in your browser"
AZ = "your own Azure subscription, Azure DevOps organization and GitHub account: the Azure portal, Azure DevOps and GitHub in your browser, and Azure Cloud Shell"
GH = "your own GitHub account and a public practice repository, in your browser"
LOCAL = "your own computer (or a GitHub codespace) with Git and VS Code, plus your GitHub account"

MISSING: list[str] = []


def L(title, minutes, after, covers, show, exam, *, kind="course", ref=None, analogy=""):
    item = {"ref": ref, "kind": kind, "title": title, "minutes": minutes, "after": after, "covers": covers, "show": show, "exam": exam}
    if analogy:
        item["analogy"] = analogy
    return item


def N(ref, title, minutes, after, covers, show, exam, *, analogy=""):
    """A new shared lesson in the az-devops module (registered in generator/inputs/azure-shared.md): course-neutral."""
    return L(title, minutes, after, covers, show, exam, kind="new", ref=ref, analogy=analogy)


def R(ref, title, exam=()):
    """A shared library lesson reused as written: its title, length and brief are the library's; only the exam
    tags are this course's. It keeps its one existing video (which must name no course: wm-lms P10-41)."""
    meta = json.loads((ROOT / "lessons" / ref / "meta.json").read_text(encoding="utf-8"))
    assert meta["title"] == title, (ref, meta["title"])
    brief = meta.get("brief") or {}
    item = {"ref": ref, "kind": "reuse", "title": meta["title"], "minutes": meta["minutes"],
            **{k: brief[k] for k in ("after", "covers", "show", "analogy") if k in brief}, "exam": list(exam)}
    item.setdefault("after", meta["title"])
    if not meta.get("shared"):
        item.update(ref=None, key=ref, kind="course")  # another course's own lesson, linked by key
    return item


def RX(ref, title, exam=()):
    """A sibling course's shared lesson: listed only once its meta.json is on main, so this course never plans it as
    its own. Returns None (dropped from the section) until then."""
    if not (ROOT / "lessons" / ref / "meta.json").exists():
        MISSING.append(ref)
        return None
    return R(ref, title, exam)


def LAB(title, after_lesson, minutes, steps, done_when, cleanup, *, where=AZ, ui="90%", env="portal"):
    return {"title": title, "env": env, "where": where, "ui_share": ui, "minutes": minutes, "after_lesson": after_lesson,
            "steps": steps, "done_when": done_when, "cleanup": cleanup}


def SEC(title, lessons, labs, focus):
    """A section; a lab's after_lesson may name a lesson ref instead of a number, so it stays in place whether or
    not the sibling lessons (RX) are listed yet."""
    lessons = [x for x in lessons if x is not None]
    for lab in labs:
        if isinstance(lab["after_lesson"], str):
            lab["after_lesson"] = 1 + [x.get("ref") for x in lessons].index(lab["after_lesson"])
    return {"title": title, "lessons": lessons, "labs": labs, "quiz": {"focus": focus}}


S = []

# ------------------------------------------------------------------------------------------------ 1
S.append(SEC("Start here: the AZ-401 exam and your practice setup", [
    L("The AZ-401 exam: five domains, beta status and how to prepare", 6,
      "Explain what AZ-401 measures, how its five domains are weighted, what its beta status means, and how to plan study and hands-on practice for it.",
      ["AZ-401 'Designing and Implementing Microsoft Agentic DevOps Solutions' leads to Microsoft Certified: Agentic DevOps Engineer Expert; it replaces AZ-400 and keeps its five areas while adding AI-assisted DevOps",
       "the five domains and weights: processes and communications 15-20%, source control 10-15%, build and release pipelines 35-40%, security and compliance 15-20%, instrumentation 15-20%",
       "who it is for: developers or infrastructure administrators who work across Azure DevOps and GitHub, with practical YAML, KQL and Bicep, using Microsoft and GitHub AI tools such as GitHub Copilot, MCP servers and Azure SRE Agent",
       "beta status (23 Dec 2026): the exam and certification pages are titled '(beta)', English only, beta results arrive after the exam goes live, and no Practice Assessment exists yet; general availability was planned for December 2026, so check the exam page",
       "exam facts: passing score 700 on a 1-1,000 scale; mostly generally available features, some commonly used previews; price set by country; expert certifications renew yearly with a free online assessment",
       "prerequisites: the certification page lists AZ-401 as the required exam; an earlier announcement also named AZ-104 or GH-300, so confirm on the certification page before you book",
       "how to prepare: study by domain weight, practise in a free Azure DevOps organization, a GitHub account and an Azure subscription, then sit two practice exams"],
      "the five domains as a bar chart of weight ranges; then a card 'beta' with three facts (English only, results after go-live, no Practice Assessment yet); then a study path from domains to labs to practice exams.",
      ["D1", "D2", "D3", "D4", "D5"]),
    L("AZ-400 retires on 1 February 2027: what changed and what it means for you", 5,
      "Explain what happens to AZ-400 and DevOps Engineer Expert on 1 February 2027 and which skills changed between AZ-400 and AZ-401.",
      ["Microsoft retires AZ-400, the DevOps Engineer Expert certification and its renewal assessment on 1 February 2027; AZ-401 and Agentic DevOps Engineer Expert replace them",
       "what stays: the same five areas, Azure Boards, Azure Repos, Azure Pipelines, GitHub Actions, packages, deployment strategies, identity, secrets, GitHub Advanced Security and Azure Monitor",
       "what is new in AZ-401: GitHub Copilot across the lifecycle, MCP servers (Azure DevOps and GitHub), rules for agents, GitHub Agentic Workflows, Azure SRE Agent and the Azure Copilot Observability Agent, Git worktrees and hooks, moving repositories from Azure DevOps to GitHub",
       "what got lighter: pipelines drop from 50-55% to 35-40%; Git LFS and Scalar, Azure Deployment Environments, classic-to-YAML migration and Automation State Configuration are no longer listed",
       "if you already booked AZ-400: an exam taken before the retirement date counts; after it, follow the new certification's requirements; check your Microsoft Learn profile and the certification page",
       "if you hold DevOps Engineer Expert: Microsoft hasn't said how holders move over; watch the certification page and keep the badge you earned"],
      "a timeline: AZ-401 beta (autumn 2026), general availability planned (December 2026), AZ-400 retires (1 Feb 2027); then a two-column card 'kept' versus 'new in AZ-401'.",
      ["D1", "D2", "D3", "D4", "D5"]),
    R("core-exam.01", "How certification exams work: formats, scoring and booking"),
    R("core-exam.02", "Reading an exam guide: domains, weights and objectives"),
    N("az-devops.01", "Azure DevOps services: Boards, Repos, Pipelines, Test Plans and Artifacts", 6,
      "Describe what each Azure DevOps service does, how Azure DevOps Services differs from Azure DevOps Server, and when teams combine it with GitHub.",
      ["Azure DevOps Services (cloud, dev.azure.com) versus Azure DevOps Server (self-hosted); one organization holds projects, and each project can turn services on or off",
       "Azure Boards: work items, backlogs, sprints and Kanban boards",
       "Azure Repos: Git repositories with pull requests and branch policies (Team Foundation Version Control is the legacy option)",
       "Azure Pipelines: build and release automation in YAML for any language, cloud or repository, including GitHub",
       "Azure Test Plans: manual and exploratory testing (a paid extra); Azure Artifacts: package feeds for NuGet, npm, Maven, Python and Universal Packages",
       "pricing basics: the first five Basic users are free, Stakeholders are free, Artifacts includes 2 GiB, and a new organization gets free pipeline minutes only after a free-grant request",
       "mixing with GitHub: many teams keep code in GitHub and use Boards or Pipelines; Microsoft's direction is GitHub for new code, but Azure DevOps stays fully supported"],
      "five service tiles (Boards, Repos, Pipelines, Test Plans, Artifacts) inside an organization box with two project boxes; then a GitHub repository connected to Boards and Pipelines with arrows.",
      ["D1", "D3"]),
], [
    LAB("Lab: Set up your practice organization, repository and Azure budget", 5, 20,
        ["Create a free Azure DevOps organization at dev.azure.com and a private project named az401-lab with Git and the Agile process.",
         "Under Organization settings > Billing, note the free Basic user and parallel job counts; submit the free-grant form for Microsoft-hosted parallelism (it can take a few business days) or plan to use a self-hosted agent.",
         "In GitHub, create a public practice repository named az401-app with a README and a Node.js .gitignore.",
         "In the Azure portal, create a monthly budget of a small amount with email alerts at 50%, 80% and 100%, and a resource group named rg-az401-labs in a region near you."],
        "Your Azure DevOps project az401-lab exists, the GitHub repository az401-app exists, and the Azure budget and resource group rg-az401-labs are listed.",
        "Keep everything: later labs use it. None of it costs money on its own. If you stop the course, delete the resource group, the Azure DevOps organization and the repository."),
], ["the five AZ-401 domains and their weights", "what AZ-401's beta status means for candidates",
    "what changed from AZ-400 to AZ-401", "the AZ-400 retirement date", "which Azure DevOps service fits a need",
    "Azure DevOps Services versus Azure DevOps Server", "free tiers: Basic users, Stakeholders and the parallelism grant",
    "reading exam objectives as verbs", "booking and scoring basics", "the certification's required exam"]))

# ------------------------------------------------------------------------------------------------ 2
S.append(SEC("Flow of work, traceability and success metrics", [
    L("Designing the flow of work: plan, build, deploy and operate, with feedback cycles", 6,
      "Design a flow of work that moves an idea through plan, build, deploy and operate, with feedback cycles and notifications that reach the right people.",
      ["the four phases and their hand-offs: plan (work items and issues), build (branches, pull requests, CI), deploy (release pipelines and environments), operate (monitoring, incidents) and back to plan",
       "work in progress limits, small batches and pull-based Kanban flow versus sprint (Scrum) cadence; GitHub flow for code",
       "feedback cycles: pull request reviews, build results, deployment checks, production alerts, customer feedback in issues; shorter loops mean cheaper fixes",
       "notifications that help: subscriptions in Azure DevOps and GitHub watching, routed to the team that acts, not everyone",
       "traceability by design: every change links to a work item or issue, every build to a commit, every release to the builds it contains, every bug to the release it was found in",
       "where AI fits: coding agents take issues, Copilot code review joins pull requests, and agents raise incidents, so the flow must say who approves what"],
      "a loop of four labelled phases with tools beneath each (Azure Boards or GitHub Issues, Azure Repos or GitHub, Azure Pipelines or GitHub Actions, Azure Monitor); small arrows for feedback cycles cutting back to plan.",
      ["D1"]),
    N("az-devops.04", "Azure Boards: process templates, work item types, backlogs and sprints", 7,
      "Choose a process for an Azure DevOps project and plan work with work item types, backlogs, sprints and Kanban boards.",
      ["the four default processes: Basic (Epic, Issue, Task), Agile (Epic, Feature, User Story, Task, Bug), Scrum (Epic, Feature, Product Backlog Item, Task, Bug, Impediment) and CMMI (adds Requirement, Change Request, Risk, Review)",
       "inherited processes: copy a system process to add fields, states, rules and work item types; the system processes can't be edited",
       "backlog levels: portfolio backlogs (Epics, Features) and the product backlog; parent-child links roll work up",
       "iterations (sprints) and area paths: area paths own work by team, iteration paths schedule it",
       "sprint planning: capacity, the taskboard, burndown; Kanban boards: columns, WIP limits, swimlanes and the Definition of Done",
       "Delivery Plans show several teams' work on one timeline"],
      "a hierarchy tree Epic > Feature > User Story > Task for the Agile process, then side-by-side boxes for the four processes; then a Kanban board with WIP-limited columns.",
      ["D1"]),
    R("gh-projects.01", "GitHub Projects: tables, boards, roadmaps and custom fields", ["D1"]),
    N("az-devops.06", "Linking work and code: Azure Boards with GitHub, AB# mentions and traceability", 6,
      "Connect Azure Boards to GitHub repositories and Azure Repos so commits, pull requests and builds link back to work items.",
      ["the Azure Boards app for GitHub: install it on the GitHub organization or repositories, then connect them in Project settings > GitHub connections",
       "AB#123 in a commit message, pull request title or description links GitHub work to Azure Boards work item 123; 'Fixes AB#123' moves it to done when the pull request merges into the default branch",
       "in Azure Repos: #123 mentions and the 'Link work items' panel; a branch policy can require a linked work item",
       "the Development section of a work item shows branches, commits, pull requests and builds; GitHub status badges can appear on boards",
       "end-to-end traceability: from a requirement to commits, pull requests, builds, releases and test results; bug traceability links a bug to the build and test that found it",
       "limits: one GitHub connection per project can cover many repositories; GitHub Enterprise Server needs its own connection type"],
      "a work item card AB#123 with lines to a GitHub commit, a pull request and an Azure Pipelines run; then the Development panel filling in.",
      ["D1", "D2"]),
    N("az-devops.24", "Notifications, service hooks and Microsoft Teams integration", 6,
      "Configure notifications, webhooks and service hooks so Azure DevOps and GitHub events reach people and tools, including Microsoft Teams.",
      ["Azure DevOps notifications: personal, team, project and organization subscriptions; filters on work items, pull requests, builds and releases; delivery to email or team members",
       "service hooks: send events (work item updated, build completed, release deployment completed, pull request created) to web hooks, Azure Service Bus, Azure Storage queues, Slack, Jenkins and others",
       "GitHub webhooks: repository or organization webhooks with a payload URL, content type, a secret that signs payloads (X-Hub-Signature-256) and chosen events; GitHub Apps receive webhooks too",
       "Microsoft Teams: the Azure Boards, Azure Pipelines and Azure Repos apps for Teams subscribe a channel to events; the GitHub app for Teams subscribes channels to repositories",
       "verify webhook signatures, use HTTPS and retry-safe receivers, and keep noisy events out of busy channels",
       "choosing: notifications for people, service hooks and webhooks for systems, chat apps for team awareness"],
      "events flowing out of Azure DevOps and GitHub boxes to three kinds of receivers: an inbox (notifications), a webhook endpoint with a signature check, and a Microsoft Teams channel.",
      ["D1"]),
    L("From business KPIs to DevOps success metrics: DORA, flow, quality, security and operations", 7,
      "Translate business goals into DevOps success metrics for planning, development, testing, delivery, operations and security, and know which tool reports each.",
      ["start from the business KPI (time to market, availability, customer satisfaction, cost) and pick metrics that move it; avoid vanity metrics",
       "the DORA metrics: deployment frequency, lead time for changes, change failure rate and failed deployment recovery time (time to restore)",
       "flow metrics in Azure Boards: lead time and cycle time widgets, cumulative flow diagram, velocity, burndown",
       "development and testing: pull request time to merge, review depth, build success rate, test pass rate, code coverage, flaky test count",
       "security: open alerts by severity, mean time to remediate, secret scanning push-protection bypasses; operations: availability, error rate, mean time to detect and recover",
       "standards: write a target per metric (for example lead time under two days) and review the trend, not single values",
       "AI-assisted queries: Copilot with the Azure DevOps or GitHub MCP server can draft queries and summaries, but you check the numbers"],
      "a pyramid: business KPI at the top, DORA in the middle, team metrics at the base; then a table of metric, target and source (Azure Boards Analytics, Azure Pipelines analytics, GitHub insights, Azure Monitor).",
      ["D1", "D5"]),
    N("az-devops.05", "Azure Boards queries, charts and dashboards", 6,
      "Build work item queries, charts and dashboards in Azure DevOps that show flow of work, quality and delivery.",
      ["flat list, tree and direct-links queries; clauses on fields, macros such as @Me, @CurrentIteration and @Today; saved shared queries",
       "Work Item Query Language (WIQL) behind each query, and query-based charts (pie, bar, trend)",
       "dashboards: team dashboards with widgets for query results, charts, build history, deployment status, test results trend, cycle time, lead time and cumulative flow",
       "Analytics: the Analytics service powers lead and cycle time widgets; Analytics views and OData feed Power BI reports",
       "pipeline and test analytics reports, and markdown widgets for team notes",
       "dashboard permissions and auto-refresh; one dashboard per question, not one for everything"],
      "a query editor with three clauses turning into a result list, then a pie chart pinned to a dashboard next to cycle-time and lead-time widgets.",
      ["D1", "D5"]),
    R("gh-copilot.29", "Measuring Copilot's impact: usage metrics and the metrics API", ["D1"]),
], [
    LAB("Lab: Plan a sprint in Azure Boards, link it to GitHub and build a dashboard", 7, 30,
        ["In az401-lab, add a Feature and three User Stories to the backlog, set an iteration (sprint) and assign two stories to it with tasks.",
         "Install the Azure Boards app on your az401-app GitHub repository and connect the repository under Project settings > GitHub connections.",
         "In GitHub, edit the README in a branch, open a pull request whose title contains 'Fixes AB#<story id>' and merge it.",
         "Check the story's Development section and state, then create a shared query for active User Stories in the current iteration.",
         "Create a team dashboard with the query's result list, a pie chart by state, and the Cycle Time widget."],
        "The story shows the GitHub pull request and commit in its Development section and is closed by the merge, and your dashboard shows the query, the chart and the Cycle Time widget.",
        "Keep the project and connection for later labs. Nothing here costs money.", where=ADO),
], ["phases of the flow of work and their tools", "feedback cycles and notifications", "Azure Boards process templates and work item types",
    "backlogs, iterations, area paths and Kanban WIP limits", "GitHub Projects fields and views", "AB# links and Fixes AB# behaviour",
    "service hooks versus webhooks versus Teams apps", "DORA metrics and their definitions", "cycle time versus lead time",
    "queries, charts, Analytics and Power BI"]))

# ------------------------------------------------------------------------------------------------ 3
S.append(SEC("Documentation and agentic development: wikis, instructions and MCP servers", [
    N("az-devops.07", "Project wikis: Markdown, Mermaid diagrams and publishing code as a wiki", 6,
      "Document a project in Azure DevOps and GitHub wikis with Markdown and Mermaid process diagrams, and choose between a project wiki and code published as a wiki.",
      ["Azure DevOps: the provisioned project wiki (its own Git repository) versus publishing a folder of a code repository as a wiki (versioned with the code, branch per version)",
       "Markdown basics in wikis: headings, tables, task lists, links to work items (#123), page links, attachments and a table of contents",
       "Mermaid diagrams: ::: mermaid blocks in Azure DevOps wikis and ```mermaid fenced blocks in GitHub Markdown; flowcharts, sequence diagrams and Gantt charts",
       "GitHub wikis (a separate repository per project) versus docs in the repository (README.md, /docs, GitHub Pages)",
       "keeping docs alive: docs in pull requests, CODEOWNERS for docs folders, and review like code"],
      "a wiki page in edit mode with a Mermaid flowchart block rendering into a diagram beside it; then two boxes 'project wiki' and 'code as wiki' with when-to-use notes.",
      ["D1"]),
    L("Project documentation with AI: READMEs, change logs, release notes, licences and code owners", 6,
      "Produce and maintain project documentation (README, CHANGELOG, release notes, licence, CODEOWNERS, process diagrams) with AI-assisted tools, and generate it from Git history.",
      ["the files a repository needs: README.md, CONTRIBUTING.md, CHANGELOG.md, LICENSE, CODEOWNERS, SECURITY.md, and where GitHub looks for them (root, .github or docs)",
       "Copilot Chat in the IDE and on GitHub.com drafts READMEs, explains code and turns a diagram description into Mermaid; you review accuracy before committing",
       "release notes from history: Conventional Commits, GitHub's automatically generated release notes (.github/release.yml categories by label), and Azure Pipelines tasks or scripts that read git log",
       "API documentation generated from code (OpenAPI, docstrings) in the pipeline and published to a wiki or Pages",
       "choosing a licence with GitHub's licence picker; licence files matter for licence scanning later",
       "CODEOWNERS routes reviews of docs and code to owners; Copilot pull request summaries describe changes but don't replace release notes"],
      "a repository tree with the standard files highlighted; then git log entries with Conventional Commit prefixes flowing into a release notes page grouped by label.",
      ["D1"]),
    R("gh-copilot.24", "Custom instructions and prompt files", ["D1"]),
    L("Setting rules for agents: AGENTS.md, custom agents, skills and loops", 7,
      "Specify requirements and restrictions for agentic development in a repository: instructions, custom agents, skills, agent loops and the limits that keep them safe.",
      ["repository instructions: .github/copilot-instructions.md for the whole repository, path-specific .github/instructions/NAME.instructions.md with an applyTo glob, and AGENTS.md files where the nearest one in the folder tree wins",
       "custom agents: .github/agents/NAME.agent.md with a required description, the tools it may use (read, edit, search, execute and others), an optional model and its own MCP servers",
       "agent skills: .github/skills/<skill>/SKILL.md with a name and description; the agent loads a skill only when the task needs it, with the scripts and files in its folder",
       "the agent loop: plan, act with tools, observe results, repeat until done; limit what it may change, run and reach",
       "restrictions for Copilot cloud agent (formerly Copilot coding agent): its firewall allowlist (which doesn't cover MCP servers), copilot-setup-steps.yml for its environment (one job named copilot-setup-steps on the default branch), branch rules and human review",
       "writing good requirements: definition of done, build and test commands, style rules, files never to touch, and what to do when unsure"],
      "a repository tree highlighting AGENTS.md, .github/copilot-instructions.md, .github/agents and .github/skills; then a loop diagram plan > act > observe with a fence labelled 'restrictions' around it.",
      ["D1"]),
    L("MCP servers for DevOps: the Azure DevOps MCP server and the GitHub MCP server", 7,
      "Configure the Azure DevOps MCP server and the GitHub MCP server for GitHub Copilot, and use them to connect Azure Boards, repositories and pipelines to AI-assisted work.",
      ["the Model Context Protocol in one picture: a client (VS Code with Copilot Chat, Copilot cloud agent) calls tools that a server exposes",
       "the remote Azure DevOps MCP server (generally available since August 2026): https://mcp.dev.azure.com/<organization>, type http, Microsoft Entra ID sign-in, so the organization must be connected to Microsoft Entra ID; X-MCP-Toolsets (repos, wit, pipelines, wiki, work, testplan, advsec) and X-MCP-Readonly headers narrow it",
       "the local Azure DevOps MCP server: npx -y @azure-devops/mcp <organization> with -d domains (core, work, work-items, repositories, pipelines, wiki and more), for clients or organizations the remote server doesn't support",
       "the GitHub MCP server: remote at https://api.githubcopilot.com/mcp/ (OAuth or a PAT) or local in Docker; toolsets such as repos, issues, pull_requests, actions and code_security; read-only mode, and lockdown mode, a best-effort filter that isn't a security boundary",
       "configuring: .vscode/mcp.json in VS Code; for Copilot cloud agent, the repository's Settings > Copilot > MCP servers JSON, with secrets named COPILOT_MCP_*; the organization policy 'MCP servers in Copilot' is off by default for Business and Enterprise",
       "integration through MCP: Copilot reads an Azure Boards work item and opens a GitHub pull request that links back with AB#, or summarises failed pipeline runs; treat tool output as untrusted, grant the fewest toolsets and review every write"],
      "VS Code with Copilot Chat on the left, two MCP servers (GitHub, Azure DevOps) in the middle, and Azure Boards, a GitHub repository and Azure Pipelines on the right, with tool calls as arrows.",
      ["D1"]),
    R("gh-copilot.14", "Extending agent mode with MCP servers and tools", ["D1"]),
], [
    LAB("Lab: Write a wiki page with a Mermaid diagram and connect Copilot to Azure DevOps and GitHub through MCP", 6, 30,
        ["In az401-lab, create the project wiki and a page 'Release process' with a Mermaid flowchart of plan > build > deploy > operate.",
         "In a clone of az401-app in VS Code, add .vscode/mcp.json with the GitHub MCP server (remote, read-only URL) and the Azure DevOps MCP server: the remote one if your organization is connected to Microsoft Entra ID, otherwise the local one (npx -y @azure-devops/mcp <organization> -d core work work-items repositories), and start both.",
         "In Copilot Chat agent mode, ask it to list the active User Stories in az401-lab and the open pull requests in az401-app, and approve only read tools.",
         "Add an AGENTS.md to the repository with the test command, coding style and 'never edit .github/workflows without review', and commit it on a branch with a pull request."],
        "The wiki page renders the diagram, Copilot answered with data from both MCP servers, and your pull request adds AGENTS.md.",
        "Stop the MCP servers. Keep the wiki and AGENTS.md. Copilot Free is enough for this lab; nothing here costs money.", where=LOCAL, env="local"),
], ["project wiki versus code as wiki", "Mermaid syntax in Azure DevOps and GitHub", "standard repository documentation files",
    "generating release notes from Git history", "copilot-instructions.md, path-specific instructions and AGENTS.md",
    "custom agents and agent skills", "restrictions for agentic development", "the GitHub MCP server's modes and toolsets",
    "the Azure DevOps MCP server's domains and sign-in", "configuring MCP servers for VS Code and the cloud agent"]))

# ------------------------------------------------------------------------------------------------ 4
S.append(SEC("Branching strategies, pull requests and rules for Copilot", [
    R("gh-collab.05", "Branching strategies: GitHub flow, trunk-based and Git flow", ["D2"]),
    L("Release branches and Git worktrees: parallel work for people and coding agents", 6,
      "Design release-branch and feature-branch strategies and use Git worktrees to work on several branches at once, including alongside coding agents.",
      ["feature branches, release branches (release/1.4, cherry-pick fixes forward) and trunk-based development with short-lived branches and feature flags",
       "choosing: release cadence, number of supported versions, team size and CI maturity",
       "git worktree add ../app-hotfix release/1.4 checks out a second branch in its own folder from the same repository; git worktree list and git worktree remove",
       "why worktrees matter with agents: several agent sessions (VS Code can start each in its own worktree) or a human and an agent work in parallel folders on one clone, sharing the object store without stashing or clashing",
       "limits: a branch can be checked out in only one worktree at a time; worktrees isolate files, not ports, databases or permissions, so a worktree isn't a security boundary; clean up with git worktree remove or prune",
       "naming conventions and branch rules that match the strategy"],
      "a branch graph with main, two short feature branches and a release branch receiving a cherry-picked fix; then three folders on disk linked to one .git directory labelled worktrees.",
      ["D2"]),
    N("az-devops.08", "Azure Repos: Git repositories, branch policies and pull requests", 7,
      "Protect branches in Azure Repos with branch policies and run pull request workflows with reviewers, build validation and merge restrictions.",
      ["Azure Repos Git: repositories per project, forks, imports and the default branch",
       "branch policies on main or release/*: minimum number of reviewers (and whether the author can approve, reset votes on new pushes), linked work items, comment resolution, limit merge types (merge, squash, rebase, semi-linear)",
       "build validation: a pipeline must pass on the pull request; status checks from other services; automatically included reviewers by path",
       "branch security: Contribute, Force push, Bypass policies when completing pull requests and Bypass policies when pushing permissions; lock a branch",
       "pull request flow: draft pull requests, auto-complete, completion options (delete source branch, squash), and cross-repository policies for many repositories at once",
       "Azure Repos versus GitHub: branch policies map to branch protection rules and rulesets"],
      "a pull request page with a policy panel ticking off reviewers, linked work item, comment resolution and build validation before Complete lights up.",
      ["D2"]),
    R("gh-collab.06", "Branch protection rules and rulesets", ["D2"]),
    R("gh-copilot.19", "Copilot coding agent: assign an issue, review the pull request", ["D2"]),
    L("Branch rules for GitHub Copilot: cloud agent branches, reviews, workflow approvals and automatic code review", 6,
      "Implement branch protection rules and rulesets that govern GitHub Copilot: where Copilot cloud agent can push, who must review its pull requests, and when Copilot code review runs automatically.",
      ["Copilot cloud agent (formerly Copilot coding agent) pushes only to a new copilot/ branch (or the pull request branch it was asked to work on) and opens a draft pull request; a person reviews and merges",
       "rulesets and branch protection apply to its pull requests like any contributor's: required approvals, status checks and signed commits; a ruleset can also stop Copilot creating or updating pull requests on chosen branches",
       "the person who asked Copilot to create the pull request can't approve it, so 'required approvals' still means a second person",
       "GitHub Actions workflows on its pull requests don't run until someone with write access selects 'Approve and run workflows' (unless the repository lets them run automatically)",
       "the ruleset rule 'Automatically request Copilot code review', with options to review new pushes and draft pull requests; Copilot's review is a comment review and doesn't count as an approval",
       "who can use it: the organization's 'Copilot in the cloud' policy and repository access, and only people with write access can assign work to it"],
      "a pull request from a copilot/ branch flowing into main through three gates: an 'Approve and run workflows' button, a required human review, and passing checks; a Copilot code review comment alongside.",
      ["D2"]),
], [
    LAB("Lab: Protect main in Azure Repos and GitHub, then send a change through both", 6, 30,
        ["In az401-lab, import az401-app into Azure Repos, then add branch policies on main: one reviewer (author can't approve), linked work items required, comment resolution required and squash merge only.",
         "Create a branch, change the README, open a pull request, try to complete it and read which policies block you; link a work item and resolve a comment.",
         "In GitHub az401-app, create a ruleset for the default branch requiring a pull request with one approval, blocking force pushes and requesting Copilot code review automatically if your plan offers it.",
         "Open a pull request from a branch and confirm the ruleset's checks on its merge box."],
        "The Azure Repos pull request completes only after its policies are met, and the GitHub merge box lists your ruleset's requirements.",
        "Keep the policies and ruleset for later labs. Nothing here costs money.", where=ADO),
], ["trunk-based versus feature branch versus release branch", "Git flow versus GitHub flow", "git worktree commands and limits",
    "Azure Repos branch policies", "build validation and status checks", "bypass permissions in Azure Repos",
    "GitHub rulesets versus branch protection rules", "cloud agent branches and approvals", "workflow runs on agent pull requests",
    "automatic Copilot code review"]))

# ------------------------------------------------------------------------------------------------ 5
S.append(SEC("Managing repositories: tags, traceability, hooks, recovery and migration", [
    R("gh-collab.08", "Tags and GitHub Releases", ["D2"]),
    L("Traceability in the repository: code quality, code coverage and deep links to work", 6,
      "Implement traceability in Azure Repos and GitHub so every change shows its work item or issue, its quality checks and its coverage.",
      ["deep links: AB#123 and Fixes AB#123 for Azure Boards, #123 and closing keywords (Fixes #12) for GitHub Issues, and branch names with the item id",
       "requiring links: the Azure Repos 'check for linked work items' policy; GitHub rulesets with required status checks that verify a linked issue",
       "quality signals on pull requests: build validation, code scanning results, coverage reports and status checks",
       "coverage in pull requests: publish coverage from the pipeline and show the summary on the run and the pull request",
       "tags and permissions: annotated tags for releases, Azure Repos tag permissions and GitHub tag rulesets",
       "repository permissions: Azure Repos security per repository and branch; GitHub repository roles"],
      "a pull request page annotated with four callouts: linked work item, passing checks, coverage summary and code scanning, each connected to its source.",
      ["D2"]),
    L("Git hooks that check code: pre-commit, commit-msg and server-side checks", 6,
      "Create Git hooks that automatically check code before it is committed or pushed, and know where server-side checks take over.",
      ["client-side hooks in .git/hooks: pre-commit, commit-msg, pre-push; executable scripts that stop the operation with a non-zero exit",
       "sharing hooks: core.hooksPath pointing at a committed folder, or the pre-commit framework with .pre-commit-config.yaml",
       "typical checks: linters, formatters, unit tests, secret scanners such as gitleaks, Conventional Commit message format",
       "hooks can be skipped with --no-verify, so enforce the same checks on the server: build validation in Azure Repos, required status checks and push protection in GitHub",
       "Copilot cloud agent and other agents run hooks too when they commit in your environment; keep hooks fast"],
      "a commit command passing through a pre-commit gate (lint, format, secrets) and a commit-msg gate, one blocked with a red message; then the same checks repeated on the server side.",
      ["D2"]),
    R("core-git.07", "Rebase, reset, revert and recovering mistakes", ["D2"]),
    R("devsecops-secure-the-pipeline.08", "When a secret leaks: revoke, rotate, investigate, then clean history", ["D2", "D4"]),
    L("Moving from Azure DevOps to GitHub: GitHub Enterprise Importer and the ado2gh CLI", 7,
      "Plan and run a repository-to-repository migration from Azure DevOps to GitHub with GitHub Enterprise Importer, and keep pipelines and boards working afterwards.",
      ["GitHub Enterprise Importer (GEI) migrates Git history, pull requests, pull request comments and branch policies (as branch protections) from Azure DevOps Services repositories",
       "the gh ado2gh extension: generate-script for many repositories, migrate-repo for one, rewire-pipeline to point Azure Pipelines at the new GitHub repository, integrate-boards to connect Azure Boards",
       "what doesn't move: work items, pipelines, artifacts, wikis and permissions stay in Azure DevOps or need their own plan",
       "tokens: ADO_PAT with Code, Work Items and Identity read (Build read to rewire pipelines) and GH_PAT, a classic GitHub PAT (fine-grained PATs aren't supported) with repo, workflow and admin:org or read:org; set them as environment variables, never in scripts you commit",
       "plan: inventory-report, a trial migration into a sandbox organization, freeze writes (there are no delta migrations), migrate, rewire, verify, then lock or disable the source repository; Git LFS objects are pushed separately",
       "simple alternative: git clone --mirror then git push --mirror moves Git data only"],
      "two boxes Azure DevOps and GitHub with a migration arrow labelled GEI; items crossing (history, pull requests, branch policies) and items staying (work items, pipelines, artifacts); then rewire-pipeline and integrate-boards arrows reconnecting them.",
      ["D2"]),
], [
    LAB("Lab: Add a pre-commit hook, recover lost work and remove a file from history", 4, 25,
        ["In a local clone of az401-app, create .githooks/pre-commit that fails when a staged file contains 'TODO-SECRET', set git config core.hooksPath .githooks and prove it blocks a commit.",
         "Create a branch with a commit, delete the branch with git branch -D, then find the commit with git reflog and restore the branch.",
         "Commit a file named secrets.txt with a fake value, push it to a scratch branch, then remove it from that branch's history with git filter-repo --path secrets.txt --invert-paths (or the BFG) and force-push the scratch branch.",
         "Create an annotated tag v0.1.0 on main and push it."],
        "The hook blocks the bad commit, the deleted branch is back, secrets.txt no longer appears in the scratch branch's history, and tag v0.1.0 is on GitHub.",
        "Delete the scratch branch on GitHub and locally. Use fake values only; a real leaked secret must be revoked and rotated first.", where=LOCAL, env="local"),
], ["tags and releases", "deep links and closing keywords", "required linked work items", "coverage and quality on pull requests",
    "client-side Git hooks and core.hooksPath", "why hooks need server-side enforcement", "git reflog, reset and revert",
    "removing data from history and rotating secrets", "GitHub Enterprise Importer and ado2gh commands", "what a repository migration leaves behind"]))

# ------------------------------------------------------------------------------------------------ 6
S.append(SEC("Azure Pipelines in YAML", [
    N("az-devops.09", "Azure Pipelines YAML: stages, jobs, steps and tasks", 7,
      "Read and write an azure-pipelines.yml file: its stages, jobs, steps and tasks, and where the pipeline runs.",
      ["the hierarchy: pipeline > stages > jobs > steps; a single-job pipeline can list steps at the top level",
       "steps: task (a packaged action such as DotNetCoreCLI@2 or AzureWebApp@1), script, bash, pwsh, checkout and publish",
       "pool: vmImage for Microsoft-hosted agents (ubuntu-latest, windows-latest) or name for a self-hosted pool",
       "artifacts: publish pipeline artifacts in one job and download them in a later stage",
       "the YAML editor, the task assistant and validation; the pipeline file lives in the repository and changes through pull requests",
       "classic pipelines exist but YAML is the way forward: new organizations can disable classic pipeline creation"],
      "an azure-pipelines.yml file with stages Build and Deploy highlighted line by line, beside a run view where the same stages, jobs and steps appear.",
      ["D3"]),
    N("az-devops.10", "Pipeline triggers: CI, pull request, scheduled and pipeline-completion triggers", 6,
      "Develop trigger rules for Azure Pipelines: CI, pull request, scheduled and pipeline-completion triggers with branch and path filters.",
      ["trigger: CI on pushes, with branches include/exclude, paths include/exclude, tags and batch: true",
       "pr: pull request validation for GitHub and Bitbucket in YAML; for Azure Repos, use a build validation branch policy instead",
       "schedules: cron syntax in UTC, branches, always: true to run without changes; trigger: none to turn CI off",
       "resources.pipelines with trigger: run when another pipeline completes; resources.repositories and container triggers",
       "manual runs with runtime parameters; skip CI with [skip ci] in the commit message",
       "the UI can override YAML triggers: check the pipeline settings when a trigger seems to be ignored"],
      "a YAML file with four trigger blocks, each lighting up when its event happens on a timeline (push, pull request, nightly clock, upstream pipeline finishes).",
      ["D3"]),
    N("az-devops.12", "Variables, variable groups, runtime parameters and expressions", 7,
      "Use variables, variable groups, runtime parameters and expressions to make Azure Pipelines configurable and safe.",
      ["variables at pipeline, stage and job scope; predefined variables such as Build.SourceBranch and Build.BuildId",
       "three syntaxes: macro $(var) at runtime before a task, template expression ${{ variables.var }} at compile time, runtime expression $[variables.var] for conditions",
       "variable groups in the Library, shared across pipelines, optionally linked to Azure Key Vault; secret variables are masked and not passed to forks",
       "runtime parameters with types, defaults and allowed values; they are set at queue time and can't change during the run",
       "conditions and expressions: succeeded(), failed(), eq(), and(), contains(); setting output variables with ##vso[task.setvariable]",
       "pipeline settings can let users override variables at queue time; keep that off for sensitive values"],
      "three columns for macro, template and runtime expression syntax showing when each is evaluated on a timeline from compile to run.",
      ["D3"]),
    N("az-devops.13", "Reusable pipelines: step, job and stage templates, extends templates and task groups", 7,
      "Create reusable pipeline elements with YAML templates, extends templates and task groups, and share them across repositories.",
      ["include templates: steps, jobs, stages and variables templates referenced with - template: path.yml and parameters",
       "templates from another repository: resources.repositories, then file.yml@reponame; pin to a tag or commit",
       "extends templates: the pipeline extends an approved template, so a required template check on an environment or resource can enforce it",
       "template expressions with ${{ }}, each loops over parameters and conditional insertion with ${{ if }}",
       "task groups: the classic-pipeline way to reuse a set of tasks; in YAML, templates replace them",
       "versioning shared templates and testing changes before teams pick them up"],
      "one template file feeding three pipelines through arrows, then an extends template wrapping a pipeline with a lock icon labelled 'required template check'.",
      ["D3"]),
    N("az-devops.14", "Multi-stage pipelines: dependsOn, conditions, parallel jobs and matrix", 6,
      "Design job execution order in multi-stage pipelines with dependsOn, conditions, parallel jobs and matrix strategies.",
      ["stages run in order by default; dependsOn changes it, allowing fan-out and fan-in",
       "jobs in a stage run in parallel when agents and parallel jobs are free; dependsOn orders them",
       "conditions: run a stage only on main, only when a previous stage failed, or always",
       "strategy: matrix runs a job for each combination (operating system, runtime version); maxParallel limits it; strategy: parallel slices tests",
       "passing outputs between jobs and stages with dependencies.<job>.outputs and stageDependencies",
       "parallel jobs are what you pay for: more parallel jobs mean more concurrent work"],
      "a stage graph Build > (Test Linux, Test Windows in parallel) > Deploy Staging > Deploy Production, with a condition badge 'main only' on production.",
      ["D3"]),
    N("az-devops.15", "Environments, deployment jobs, checks and approvals", 7,
      "Design and implement checks and approvals with YAML environments and deployment jobs in Azure Pipelines.",
      ["environments represent targets (staging, production) and keep deployment history; resources can be Kubernetes namespaces or virtual machines",
       "deployment jobs: - deployment with environment: name and a strategy (runOnce, rolling, canary) with lifecycle hooks such as preDeploy, deploy, routeTraffic, postRouteTraffic and on: failure",
       "checks on an environment or resource: approvals, branch control, business hours, required template, Invoke Azure Function, Invoke REST API, query Azure Monitor alerts and exclusive lock",
       "approvals: approvers, minimum count, timeout and whether the requester may approve; checks run before a stage that uses the resource",
       "service connections, agent pools, variable groups and secure files can have checks too",
       "GitHub Actions has the same idea: environments with required reviewers, wait timers and deployment branches"],
      "a deployment stage paused at a gate showing three checks (approval, branch control, Azure Monitor alerts) turning green before the deployment job's hooks run in order.",
      ["D3"]),
    N("az-devops.21", "Building GitHub repositories with Azure Pipelines", 6,
      "Integrate GitHub repositories with Azure Pipelines: connect with the Azure Pipelines GitHub app, trigger on pushes and pull requests, and report status back to GitHub.",
      ["connecting: the Azure Pipelines GitHub app (recommended, checks API), OAuth or a PAT-based GitHub service connection",
       "the pipeline YAML lives in the GitHub repository; CI and pr triggers in YAML work for GitHub",
       "status checks: Azure Pipelines posts check runs to the pull request; a GitHub ruleset can require them",
       "fork pull requests: secrets aren't given to fork builds by default, and you can require a team member's comment before building",
       "comment triggers such as /azp run, and the status badge in README",
       "when to choose this: existing Azure Pipelines investment, Azure DevOps boards and environments, or Windows and on-premises targets"],
      "a GitHub pull request with an Azure Pipelines check run in its checks list; the Azure Pipelines app in the middle connecting the repository to a pipeline run.",
      ["D3"]),
], [
    LAB("Lab: Build and deploy with a multi-stage YAML pipeline, a template and an environment approval", 7, 40,
        ["In az401-lab, create a pipeline from your GitHub repository az401-app using the Azure Pipelines GitHub app, starting from the Node.js template.",
         "Move the build steps into templates/build-steps.yml and reference it with parameters for the Node.js version.",
         "Add stages Build, Test (a matrix of two Node.js versions) and Deploy, where Deploy uses a deployment job targeting an environment named staging.",
         "Add an approval check on the staging environment with yourself as approver, run the pipeline, and approve the deployment.",
         "Open a pull request in GitHub and confirm the Azure Pipelines check run appears."],
        "A run shows three stages with the matrix jobs, the Deploy stage waited for and received your approval, and the GitHub pull request lists the Azure Pipelines check.",
        "Keep the pipeline and environment. If you have no free Microsoft-hosted parallel job yet, register a self-hosted agent on your computer (one self-hosted parallel job is free) and set pool: name: Default.", where=ADO),
], ["stages, jobs, steps and tasks", "Microsoft-hosted versus self-hosted pool settings", "CI, pr, scheduled and pipeline-completion triggers",
    "path and branch filters", "macro, template and runtime expression syntax", "variable groups and secret variables",
    "include templates, extends templates and task groups", "dependsOn, conditions and matrix", "environments, checks and approvals",
    "GitHub repositories with Azure Pipelines"]))

# ------------------------------------------------------------------------------------------------ 7
S.append(SEC("GitHub Actions, runners and agents, and AI-written pipelines", [
    R("gh-actions.01", "How GitHub Actions works: events, workflows, jobs, steps, runners", ["D3"]),
    L("Azure Pipelines or GitHub Actions: choosing an automation solution and its runner infrastructure", 7,
      "Select a deployment automation solution and design the agent or runner infrastructure for it, weighing cost, tool selection, licences, connectivity and maintenance.",
      ["choose by where the code lives, existing investment, required features (environments, checks, templates, marketplace), compliance and team skills; both deploy to any cloud",
       "Microsoft-hosted agents and GitHub-hosted runners: no maintenance, clean images, billed by parallel jobs or minutes; larger runners cost more",
       "self-hosted agents and runners: your own hardware or VMs for private network access, special tools or GPUs; you patch, secure and scale them",
       "licences and cost: Azure Pipelines free tier and paid parallel jobs, GitHub Actions included minutes by plan and per-minute billing, self-hosted minutes free on GitHub",
       "connectivity: private endpoints, VNet-injected runners (GitHub Azure private networking, Managed DevOps Pools in your VNet), proxies and firewall allowlists",
       "maintainability: ephemeral, autoscaled runners from images you build; keep images patched"],
      "a decision table with rows (code location, private network, special tools, cost, maintenance) and two columns Azure Pipelines and GitHub Actions; then a scale from Microsoft-hosted to self-hosted with trade-offs.",
      ["D3"]),
    N("az-devops.11", "Agents and parallel jobs: Microsoft-hosted, self-hosted, scale set agents and Managed DevOps Pools", 7,
      "Implement Azure DevOps agent infrastructure: Microsoft-hosted agents, self-hosted agents, Azure Virtual Machine Scale Set agents and Managed DevOps Pools, and size parallel jobs.",
      ["agent pools at organization level and queues in projects; capabilities and demands route jobs to the right agent",
       "Microsoft-hosted agents: a fresh VM per job; parallel jobs priced per job; new organizations request the free grant",
       "self-hosted agents: install the agent (config.sh or config.cmd) with a PAT or other auth, run as a service; one free self-hosted parallel job, more with Visual Studio Enterprise subscribers or purchase",
       "Azure Virtual Machine Scale Set agents: Azure DevOps scales VMs in your scale set up and down",
       "Managed DevOps Pools (generally available): an Azure resource whose agent VMs run in a Microsoft-owned subscription, with Azure Pipelines or your own images, VNet injection, stateless or stateful agents and standby schedules; Microsoft recommends it for new auto-scaling self-hosted pools",
       "sizing parallel jobs: count simultaneous pipelines, watch queue time in pipeline analytics"],
      "a ladder of four agent types from Microsoft-hosted to Managed DevOps Pools, each with icons for who maintains it, network access and scaling.",
      ["D3"]),
    R("gh-actions.22", "Self-hosted runners: when, how, and the risks", ["D3"]),
    R("gh-actions.26", "Reusable workflows with workflow_call: inputs, secrets, outputs", ["D3"]),
    L("Writing pipelines with GitHub Copilot: YAML for Azure Pipelines and GitHub Actions", 6,
      "Develop Azure Pipelines and GitHub Actions YAML with GitHub Copilot, and check what it writes before it runs.",
      ["Copilot in the IDE: describe the pipeline in a comment or chat, let agent mode create the file, iterate on errors",
       "Copilot on GitHub.com explains a failing Actions run and suggests a fix",
       "give context: existing templates, instructions files with your pipeline conventions, the target environment and secrets names",
       "verify: pinned actions and task versions, least-privilege permissions, no secrets in YAML, correct triggers, caching and timeouts",
       "validate before merge: the Azure Pipelines YAML editor's Validate, actionlint for GitHub Actions, and a pull request run",
       "Copilot cloud agent can take an issue such as 'add a CI workflow' and open a pull request that you review"],
      "a split screen: a chat prompt on the left, generated workflow YAML on the right with three highlights a reviewer fixes (unpinned action, broad permissions, missing timeout).",
      ["D3"]),
    L("GitHub Agentic Workflows: designing and running AI agents in GitHub Actions", 8,
      "Design and implement a GitHub Agentic Workflow: a Markdown workflow that an AI agent runs in GitHub Actions, with safe outputs and guardrails.",
      ["what they are: workflows written in natural-language Markdown with a YAML frontmatter, compiled by the gh aw CLI into a GitHub Actions workflow (.lock.yml) that runs a coding agent",
       "frontmatter: on (triggers such as issues, schedule, workflow_dispatch), permissions (read-only by default), engine (for example copilot), tools and network allowlists",
       "safe outputs: the agent can't write to GitHub directly; it proposes outputs such as create-issue, add-comment or create-pull-request that a separate, permissioned job applies",
       "the loop: write the .md file in .github/workflows, run gh aw compile, commit both files, then trigger it",
       "uses: issue triage, daily status reports, CI failure investigation, documentation updates; pull requests are never merged automatically, so people still review",
       "guardrails: the agent runs read-only in a sandbox behind the Agent Workflow Firewall with a network allowlist; a threat-detection job checks its outputs before safe-output jobs write; strict mode is on by default",
       "status and cost: generally available since October 2026 on github.com; the default engine is GitHub Copilot (others such as Claude and Codex use their own API key secrets); you pay Actions minutes plus inference, bounded by timeout-minutes and max-ai-credits"],
      "a Markdown file with frontmatter on the left compiling through 'gh aw compile' into a .lock.yml on the right; then a run where the agent job proposes an output and a separate safe-output job writes the issue comment.",
      ["D3"]),
], [
    LAB("Lab: Have Copilot write a CI workflow, then add a GitHub Agentic Workflow for issue triage", 7, 35,
        ["In VS Code with Copilot (Copilot Free works), ask agent mode to create .github/workflows/ci.yml for az401-app that installs, lints and tests on pushes and pull requests with read-only permissions and a timeout.",
         "Review the file: pin actions to a version, keep permissions: contents: read, then commit through a pull request and watch the run.",
         "Install the extension with gh extension install github/gh-aw, add an issue-triage workflow with gh aw add-wizard (or write .github/workflows/triage.md yourself) and run gh aw compile.",
         "Set up the engine the wizard asks for (a Copilot plan that includes Copilot CLI, or another engine with its own API key as a repository secret), commit triage.md and triage.lock.yml, then open an issue and check the comment or labels the safe-output job adds."],
        "Your CI workflow passes on a pull request, and a new issue receives a triage comment or label from the agentic workflow.",
        "Disable the triage workflow when you finish (Actions > the workflow > Disable) and delete the engine token secret. Public-repository Actions minutes are free; the engine's own usage may count against your Copilot or model plan.", where=LOCAL, env="local"),
], ["choosing Azure Pipelines or GitHub Actions", "hosted versus self-hosted agents and runners", "licences and parallel job costs",
    "connectivity for private networks", "scale set agents and Managed DevOps Pools", "agent capabilities and demands",
    "reusable workflows", "reviewing Copilot-written YAML", "GitHub Agentic Workflows frontmatter and compile",
    "safe outputs and permissions in agentic workflows"]))

# ------------------------------------------------------------------------------------------------ 8
S.append(SEC("Packages, versioning and testing strategy", [
    N("az-devops.18", "Azure Artifacts: feeds, views, upstream sources and package versioning", 7,
      "Design and implement Azure Artifacts feeds and views with upstream sources, and recommend Azure Artifacts or GitHub Packages.",
      ["feeds hold NuGet, npm, Maven, Gradle, Python, Cargo and Universal Packages; project-scoped versus organization-scoped feeds",
       "upstream sources: one feed proxies public registries (nuget.org, npmjs.com, PyPI, Maven Central) and other feeds, saving a copy of what you use",
       "views: @Local, @Prerelease and @Release; promote a package to a view to share only tested versions",
       "permissions: Feed Reader, Collaborator, Contributor and Owner; the project build service identity needs access to publish",
       "package versions are immutable: a published version can be unlisted or deleted but never overwritten",
       "Azure Artifacts versus GitHub Packages: where the code and pipelines live, supported package types and authentication"],
      "a feed box with three views stacked (@Local, @Prerelease, @Release) and a package moving up as it passes tests; upstream arrows to npmjs.com and nuget.org.",
      ["D3"]),
    L("GitHub Packages and versioning: SemVer, CalVer and pipeline artifacts", 6,
      "Use GitHub Packages and design versioning for packages, code and pipeline artifacts with semantic and calendar versioning.",
      ["GitHub Packages registries: npm, NuGet, Maven, Gradle, RubyGems and the Container registry (ghcr.io); permissions inherit from a repository or are set per package",
       "publishing from GitHub Actions with GITHUB_TOKEN and packages: write; consuming with a token that has read:packages",
       "semantic versioning MAJOR.MINOR.PATCH with pre-release and build metadata; dependency ranges (^, ~) and lock files",
       "calendar versioning (for example 2026.12.1) for products released on a schedule",
       "versioning pipeline artifacts: build number formats, tags from Git (GitVersion, git describe) and immutable artifact names",
       "pin dependencies you deploy; let tools like Dependabot raise version updates"],
      "a version string 2.4.1-beta.3+build.77 broken into labelled parts; then a CalVer example; then a pipeline producing an artifact named with the build number.",
      ["D3"]),
    R("core-cicd.03", "Testing in the pipeline: unit, integration and quality gates", ["D3"]),
    L("A comprehensive testing strategy: local, unit, integration and load tests", 7,
      "Design a testing strategy that places local, unit, integration and load tests at the right points of the pipeline.",
      ["the test pyramid: many fast unit tests, fewer integration tests, few end-to-end tests; shift left with local tests and pre-commit hooks",
       "integration tests with service containers or a test environment; contract tests between services",
       "load tests with Azure Load Testing (JMeter or Locust scripts) run from Azure Pipelines or GitHub Actions with fail criteria",
       "where each runs: on every pull request, on main, nightly, before production",
       "test data, environments and flaky-test policy",
       "GitHub Copilot drafts unit and integration tests and test data; people review assertions and coverage of edge cases"],
      "a pyramid with unit, integration and end-to-end layers, beside a pipeline timeline showing which tests run on pull request, merge, nightly and pre-production.",
      ["D3"]),
    N("az-devops.19", "Tests and code coverage in Azure Pipelines, and Azure Test Plans", 7,
      "Implement tests in Azure Pipelines: test tasks, test agents, published test results and code coverage, and know when to use Azure Test Plans.",
      ["running tests: script steps or tasks such as DotNetCoreCLI test and VSTest@3; test agents are the pipeline agents that run them",
       "PublishTestResults@2 for JUnit, NUnit, xUnit, VSTest and CTest formats; results appear in the Tests tab and Analytics",
       "code coverage: PublishCodeCoverageResults@2 with Cobertura or JaCoCo, the Code Coverage tab, and a coverage summary on pull requests",
       "failing the build: test failures fail the task; coverage thresholds via tools or a status check",
       "flaky test detection and test analytics reports",
       "Azure Test Plans: manual test plans, suites, test cases, exploratory testing with the Test & Feedback extension, and linking results to requirements"],
      "a pipeline run summary with Tests and Code Coverage tabs; arrows from test tasks to a published results report and a coverage percentage.",
      ["D3"]),
    L("Quality and release gates with GitHub Copilot and MCP servers", 6,
      "Design quality and release gates and implement them with checks, approvals and AI assistance from GitHub Copilot and MCP servers.",
      ["quality gates: tests pass, coverage threshold, no new high-severity code scanning or dependency alerts, linting and licence checks",
       "release gates: approvals, deployment windows, Azure Monitor alert checks, change records, and governance policies",
       "where they live: branch policies and rulesets for pull requests; environment checks in Azure Pipelines; environment protection rules in GitHub Actions",
       "AI assistance: Copilot writes the gate scripts and tests, Copilot code review flags issues on pull requests, and MCP servers let an agent read results and document them",
       "gates stay deterministic: an AI summary informs a person, but the pass or fail rule is a check you control"],
      "a pipeline with gate icons before merge (tests, coverage, scanning) and before release (approval, alerts, window), and a Copilot icon assisting beside, not replacing, the gates.",
      ["D3"]),
], [
    LAB("Lab: Publish to an Azure Artifacts feed and report tests and coverage in Azure Pipelines", 6, 35,
        ["In az401-lab, create a project-scoped feed az401-feed with npmjs.com as an upstream source.",
         "Point az401-app at the feed with an .npmrc, install a public package through it, and see the copy saved in the feed.",
         "Add a test step to your pipeline that writes JUnit results and Cobertura coverage, then PublishTestResults@2 and PublishCodeCoverageResults@2.",
         "Run the pipeline and open the Tests and Code Coverage tabs; publish a scoped package from the pipeline and promote it to the @Release view."],
        "The pipeline run shows test results and a coverage report, and your package appears in az401-feed in the @Release view.",
        "Keep the feed (the first 2 GiB of Azure Artifacts storage is free). Delete test packages you don't need.", where=ADO),
], ["Azure Artifacts feeds, views and upstream sources", "Azure Artifacts versus GitHub Packages", "GitHub Packages permissions",
    "SemVer and dependency ranges", "CalVer", "versioning pipeline artifacts", "the test pyramid and load testing",
    "publishing test results and coverage", "Azure Test Plans", "quality gates versus release gates"]))

# ------------------------------------------------------------------------------------------------ 9
S.append(SEC("Deployments: strategies, slots, feature flags, containers and databases", [
    R("core-cicd.05", "Deployment strategies: rolling, blue/green, canary and feature flags", ["D3"]),
    L("Progressive exposure: rings, canary releases and A/B tests", 6,
      "Design a progressive-exposure deployment with rings, canary releases and A/B tests, and choose the right one for a scenario.",
      ["ring deployment: internal users, early adopters, then everyone; each ring has health criteria before promotion",
       "canary: a small share of traffic to the new version, then more; traffic splitting with Azure App Service slot routing, Azure Container Apps revisions or Azure Front Door",
       "A/B testing: two versions compared on a business metric, often with feature flags and telemetry",
       "blue-green: two full environments and a switch; fast rollback, more cost",
       "choosing: risk, cost of duplicate infrastructure, rollback speed and whether you test a technical change or a product idea",
       "Azure Pipelines deployment job strategies runOnce, rolling and canary, and GitHub Actions environments per ring"],
      "concentric rings labelled ring 0, 1, 2 with arrows outward, then a traffic slider moving from 5% to 100% for a canary, then two variants A and B with a metric chart.",
      ["D3"]),
    RX("az-admin.29", "Creating an App Service web app and using deployment slots", ["D3"]),
    N("az-devops.27", "Feature flags with Azure App Configuration", 6,
      "Implement feature flags with Azure App Configuration and the Feature Management libraries, including targeting and time windows.",
      ["feature flags separate deploying code from releasing a feature; kill switches turn a feature off without a deployment",
       "Azure App Configuration stores flags and settings centrally; the Feature manager in the portal creates and toggles flags",
       "feature filters: percentage, targeting (users, groups, rollout percentage) and time window",
       "apps read flags through the Feature Management libraries (.NET, Java, Python, JavaScript) and refresh them without a restart",
       "variant feature flags for A/B experiments with telemetry to Application Insights",
       "flag hygiene: owners, expiry, removing old flags from code"],
      "a portal Feature manager list with a flag toggled on, a targeting filter at 20% rollout, and an app reading it with users split between old and new behaviour.",
      ["D3"]),
    L("Ordered dependency deployments, hotfix paths and resilient rollouts", 7,
      "Design pipelines that deploy dependencies in a reliable order, a hotfix path for urgent fixes, and a resiliency strategy that limits downtime.",
      ["ordering: database before API before front end; stage dependencies, deployment gates on health checks, and infrastructure before applications",
       "minimising downtime: load balancers draining instances, rolling deployments, slot swap with warm-up, and backward-compatible database changes",
       "a hotfix path: branch from the release tag, fix, run a shortened but still gated pipeline, deploy, then merge the fix back to main",
       "resiliency: health probes, automatic rollback on failed checks, retries with backoff, deployment to multiple regions, and feature-flag kill switches",
       "post-deployment checks with Azure Monitor alerts and Application Insights availability tests",
       "practise the rollback, not only the release"],
      "a dependency graph database > API > web with stage boxes; then a hotfix branch leaving a release tag and returning to main; then a health check failing and a rollback arrow.",
      ["D3"]),
    RX("az-admin.27", "Azure Container Apps: environments, revisions, ingress and scale rules", ["D3"]),
    L("Deploying containers, binaries and scripts to Azure from a pipeline", 6,
      "Implement deployments of containers, binaries and scripts to Azure from Azure Pipelines and GitHub Actions.",
      ["containers: build and push to Azure Container Registry or GitHub Container Registry, then deploy to Azure Container Apps, Azure App Service or Azure Kubernetes Service",
       "binaries and packages: zip deploy to App Service (AzureWebApp@1, azure/webapps-deploy), artifacts downloaded from an earlier stage",
       "scripts: Azure CLI or Azure PowerShell tasks and the azure/cli action, running with a service connection or OIDC login",
       "image tags from the commit SHA or build number, never latest for production",
       "Kubernetes deployments with manifests or Helm from the pipeline, and environments with Kubernetes resources in Azure Pipelines",
       "verify after deploy: smoke tests and health endpoints"],
      "three lanes (container, binary, script) from a pipeline to Azure targets (Container Apps, App Service, resource group), each with its task or action name.",
      ["D3"]),
    N("az-devops.30", "Database changes in a pipeline: DACPAC, migrations and safe rollouts", 6,
      "Implement deployments that include database tasks, using DACPAC or migration tools, and keep schema changes safe to roll back.",
      ["state-based (SQL Server Data Tools DACPAC with SqlPackage, SqlAzureDacpacDeployment@1 task, azure/sql-action) versus migration-based (Entity Framework migrations, Flyway, Liquibase)",
       "run database steps in their own stage before the application, with approvals for production",
       "expand-and-contract: add new columns or tables first, deploy code that uses both, then remove the old ones later",
       "back up or use point-in-time restore before risky changes; review generated scripts in the pull request",
       "authentication from pipelines with a managed identity or service connection, not a stored password",
       "test migrations against a copy of production data shape"],
      "a pipeline with a Database stage before the App stage; then expand-and-contract as three steps on a table diagram.",
      ["D3"]),
], [
    LAB("Lab: Deploy to an App Service staging slot, swap it, and roll out a feature flag", "az-devops.27", 40,
        ["In rg-az401-labs, create an App Service web app on a Standard (S1) or higher plan and a staging slot.",
         "Create an Azure Resource Manager service connection (workload identity federation) in az401-lab, then add a stage that deploys az401-app to the staging slot with AzureWebApp@1.",
         "Browse the staging slot, then add a step (or use the portal) to swap staging into production and browse production.",
         "Create an Azure App Configuration store (Free tier) with a feature flag Beta and a 50% percentage filter, and toggle it while the app shows which variant it served."],
        "Production serves the version you deployed to staging after the swap, and the Beta flag changes behaviour for about half of requests.",
        "Delete the App Service plan, web app and App Configuration store when done (the S1 plan costs a few US cents an hour); keep the resource group.", ui="85%"),
], ["blue-green, canary, rolling and ring deployments", "A/B tests and progressive exposure", "deployment slots, swap and slot settings",
    "feature flags and filters in App Configuration", "ordering dependent deployments", "hotfix path design",
    "resiliency and automatic rollback", "deploying containers to Container Apps", "zip deploy and script deployments",
    "database deployment approaches and expand-and-contract"]))

# ------------------------------------------------------------------------------------------------ 10
S.append(SEC("Infrastructure as code, configuration management and maintaining pipelines", [
    RX("az-core.30", "Infrastructure as code on Azure: Azure Resource Manager, ARM templates and Bicep", ["D3"]),
    RX("az-admin.18", "Bicep files: syntax, parameters, modules and modifying a file", ["D3"]),
    R("core-iac.06", "IaC in a pipeline: plan, review, apply and policy", ["D3"]),
    N("az-devops.29", "Configuration management for application infrastructure: Azure App Configuration, Key Vault references and Azure Machine Configuration", 6,
      "Recommend an infrastructure-as-code and configuration management strategy and implement configuration management for application infrastructure on Azure.",
      ["IaC choices: Bicep and ARM for Azure-only, Terraform for multi-cloud; declarative and idempotent; state and drift",
       "configuration management for apps: Azure App Configuration for settings and flags, Key Vault references for secrets, labels per environment",
       "configuration inside machines: Azure Machine Configuration (formerly Azure Policy Guest Configuration) audits and applies settings with DSC-based packages; Ansible, Chef or cloud-init are alternatives",
       "Azure Automation State Configuration is retiring; Machine Configuration is its successor",
       "strategy: everything in source control, reviewed by pull request, tested (what-if, linting, policy) and deployed by pipeline",
       "drift: detect with what-if or terraform plan and fix by redeploying, not by hand"],
      "three layers: infrastructure (Bicep or Terraform), machine configuration (Machine Configuration or Ansible), application configuration (App Configuration and Key Vault), each with a source-control arrow.",
      ["D3"]),
    N("az-devops.20", "Pipeline artifacts, retention policies and pipeline health analytics", 6,
      "Monitor pipeline health with analytics and design retention for pipeline runs, artifacts and packages.",
      ["pipeline analytics: pass rate, failure trends, duration and test failures; the test analytics flaky-test view",
       "retention in Azure Pipelines: project settings for days to keep runs and artifacts, retention leases that keep runs in use, and retaining releases",
       "artifacts: pipeline artifacts versus build artifacts; retention follows the run",
       "Azure Artifacts retention: keep the last N versions of a package and delete older ones automatically",
       "GitHub Actions: artifact and log retention days per repository and organization",
       "watch queue time and agent pool utilisation to size parallel jobs"],
      "a pipeline analytics report with a pass-rate line and a duration bar chart; then a retention settings card with days and lease icons.",
      ["D3"]),
    L("Optimising pipelines: flaky tests, cost, time, concurrency and reliability", 6,
      "Optimise pipelines for cost, time, performance and reliability, and deal with flaky tests.",
      ["find the slow parts: stage durations in analytics, job timelines, cache hit rates",
       "speed: caching (Cache@2, actions/cache), shallow fetch, parallel jobs and test slicing, path filters to skip unaffected work",
       "cost: right-size agents, cancel superseded runs (concurrency groups in GitHub Actions, batch CI in Azure Pipelines), schedule heavy jobs off-peak, retention limits",
       "reliability: timeouts, retries for transient steps, pinned tool versions, idempotent deployments",
       "flaky tests: detect them with analytics, quarantine with an owner and a deadline, fix the cause; never let them silently pass",
       "measure before and after each change"],
      "a pipeline timeline shrinking as cache, parallel jobs and path filters are added; a flaky test icon moved into a quarantine box with an owner tag.",
      ["D3"]),
    R("gh-actions.46", "Ten mistakes that make workflows slow or expensive", ["D3"]),
], [
    LAB("Lab: Deploy Bicep from GitHub Actions with OIDC and a what-if preview", "core-iac.06", 35,
        ["Create a Microsoft Entra app registration with a federated credential for your az401-app repository's main branch, and give it Contributor on rg-az401-labs.",
         "Add AZURE_CLIENT_ID, AZURE_TENANT_ID and AZURE_SUBSCRIPTION_ID as repository variables (they aren't secrets).",
         "Add infra/main.bicep that creates a storage account with a parameterised name, and a workflow that logs in with azure/login (OIDC), runs az deployment group what-if on pull requests and az deployment group create on main.",
         "Open a pull request, read the what-if output in the run, merge it and confirm the storage account in the portal."],
        "The pull request run shows a what-if preview, the main run deploys the storage account, and no client secret exists anywhere.",
        "Delete the storage account; keep the app registration for the next labs or delete it if you stop. A storage account with no data costs almost nothing.", where=AZ),
], ["Bicep versus Terraform", "ARM deployment modes and what-if", "IaC in pull requests", "configuration management layers",
    "Azure Machine Configuration and the retirement of Automation State Configuration", "App Configuration and Key Vault references",
    "pipeline analytics and failure rates", "retention policies and leases", "caching and concurrency", "handling flaky tests"]))

# ------------------------------------------------------------------------------------------------ 11
S.append(SEC("Authentication, authorization and access", [
    N("az-devops.25", "Service principals and managed identities: system-assigned and user-assigned", 7,
      "Choose between Microsoft Entra service principals and managed identities, system-assigned or user-assigned, for apps and automation.",
      ["service principal: the identity of an app registration in a tenant, authenticating with a secret, a certificate or a federated credential",
       "managed identity: a service principal Azure manages for an Azure resource, with no secret to store or rotate",
       "system-assigned: tied to one resource's life cycle; user-assigned: a standalone resource shared by several resources and surviving them",
       "use managed identities for Azure-hosted workloads, federated credentials (workload identity federation) for GitHub Actions and Azure Pipelines, and secrets only when nothing else works",
       "grant least privilege with Azure RBAC at the narrowest scope",
       "self-hosted agents on Azure VMs can use the VM's managed identity"],
      "a decision tree: runs in Azure? > managed identity (shared by several resources? user-assigned : system-assigned); runs outside Azure such as GitHub Actions? > workload identity federation; else a certificate.",
      ["D4"]),
    R("gh-admin.19", "GitHub Apps vs OAuth apps: how they authenticate and what they can reach", ["D4"]),
    R("gh-actions.38", "GITHUB_TOKEN vs personal access tokens, and least-privilege permissions", ["D4"]),
    N("az-devops.16", "Service connections and workload identity federation", 7,
      "Implement and manage Azure DevOps service connections, using workload identity federation for secretless access to Azure, and manage personal access tokens.",
      ["service connections: Azure Resource Manager, Docker registry, Kubernetes, GitHub, generic and others; scoped to a project and shareable",
       "Azure Resource Manager with workload identity federation: Azure Pipelines gets a short-lived token for an app registration or managed identity with a federated credential; no secret to rotate",
       "automatic versus manual creation; converting existing secret-based connections to federation",
       "security: pipeline permissions on the connection, approvals and checks, and 'Grant access to all pipelines' left off",
       "personal access tokens: scoped, expiring, revocable; organization policies can restrict them; prefer Microsoft Entra tokens for automation",
       "the same pattern in GitHub Actions: OIDC with azure/login"],
      "a pipeline asking Microsoft Entra ID for a token through a federated credential (no secret), then calling Azure; a side panel with service connection security settings.",
      ["D4"]),
    R("gh-actions.39", "OIDC to Azure and AWS in practice", ["D4"]),
    N("az-devops.02", "Azure DevOps organizations, projects and teams, and access levels: Basic, Stakeholder and Visual Studio subscribers", 7,
      "Configure Azure DevOps organizations, projects and teams, and recommend the right access level for each person, including Stakeholder access and GitHub outside collaborators.",
      ["organization > projects > teams; one organization connected to a Microsoft Entra tenant; project visibility private or public",
       "teams own area paths, iterations, backlogs and dashboards; a team per product area",
       "access levels: Stakeholder (free, work items and boards, limited Repos and Pipelines), Basic (code, pipelines, boards), Basic + Test Plans, and Visual Studio subscribers",
       "group rules assign access levels and project membership automatically from Microsoft Entra groups",
       "GitHub equivalents: organization members, outside collaborators (access to chosen repositories only), and teams",
       "recommend the least access that lets someone do the job; review access regularly"],
      "an organization box with two projects and teams inside; a ladder of access levels Stakeholder, Basic, Basic + Test Plans, with icons of what each opens.",
      ["D4"]),
    N("az-devops.03", "Azure DevOps permissions: security groups, inheritance, allow and deny", 7,
      "Design and implement Azure DevOps permissions with security groups and inheritance, and match them to GitHub roles.",
      ["default groups: Project Collection Administrators, Project Administrators, Contributors, Readers, Build Administrators and the build service identities",
       "permission states: Allow, Deny, Not set (implicit deny), inherited allow and inherited deny; explicit Deny wins over Allow",
       "where permissions live: organization, project, repository, branch, pipeline, environment, service connection, area and iteration",
       "use Microsoft Entra groups inside Azure DevOps groups; avoid per-user grants",
       "the pipeline's job access token scope (limit to the current project) and protecting repository access from YAML pipelines",
       "GitHub: organization roles, base permissions, team permissions and repository roles (read, triage, write, maintain, admin) and custom roles"],
      "a permission matrix with groups as rows and resources as columns, cells showing Allow, Deny and Inherited; an arrow showing Deny overriding Allow.",
      ["D4"]),
], [
    LAB("Lab: Create a workload identity federation service connection and scope its access", 4, 25,
        ["In az401-lab, create an Azure Resource Manager service connection with workload identity federation (automatic), scoped to resource group rg-az401-labs.",
         "Open the app registration or managed identity it created in Microsoft Entra ID and find its federated credential; confirm it has no client secret.",
         "In the service connection's Security settings, turn off access for all pipelines and approve it for one pipeline only; add an approval check.",
         "Run an AzureCLI@2 step that lists resources in the group and see the approval and the federated login in the log."],
        "The pipeline lists your resource group's resources through a federated service connection that has no secret and is limited to one pipeline with an approval.",
        "Keep the connection for later labs. Nothing here costs money.", where=AZ),
], ["service principals versus managed identities", "system-assigned versus user-assigned", "GitHub Apps, GITHUB_TOKEN and PATs",
    "workload identity federation for Azure Pipelines", "OIDC in GitHub Actions", "service connection security",
    "Azure DevOps access levels and Stakeholder", "outside collaborators", "Azure DevOps permission inheritance and Deny",
    "GitHub repository roles"]))

# ------------------------------------------------------------------------------------------------ 12
S.append(SEC("Secrets, keys and certificates in automation", [
    N("az-devops.26", "Azure Key Vault for applications and pipelines: secrets, keys, certificates and access", 7,
      "Implement and manage secrets, keys and certificates with Azure Key Vault and control who and what can read them.",
      ["what Key Vault stores: secrets (strings), keys (software or HSM-protected, used for encryption and signing) and certificates (with automatic renewal from integrated CAs)",
       "access: Azure RBAC (recommended; Key Vault Secrets User, Key Vault Administrator) versus legacy access policies",
       "network: firewall, private endpoints and trusted services",
       "protection: soft delete and purge protection; versions and rotation policies; expiry dates and Event Grid notifications",
       "apps read secrets with managed identities and Key Vault references in App Service, Functions and App Configuration",
       "Managed HSM for single-tenant FIPS 140-3 Level 3 keys"],
      "a vault with three drawers labelled secrets, keys and certificates; a managed identity key icon opening only the secrets drawer through an RBAC role.",
      ["D4"]),
    N("az-devops.17", "Secrets in Azure Pipelines: secret variables, Azure Key Vault and secure files", 6,
      "Manage sensitive values and files in Azure Pipelines with secret variables, Key Vault-linked variable groups, the AzureKeyVault task and secure files.",
      ["secret variables: set in the UI or variable group, masked in logs, not available to forks, mapped into scripts explicitly with env:",
       "variable groups linked to Azure Key Vault, and the AzureKeyVault@2 task that fetches secrets at runtime through a service connection",
       "secure files: certificates, provisioning profiles and keystores uploaded to the Library and downloaded with DownloadSecureFile@1 to a temporary path deleted after the job",
       "permissions and checks on variable groups and secure files",
       "GitHub Actions equivalents: repository, environment and organization secrets, and fetching from Key Vault with azure/login plus az keyvault secret show",
       "rotate, never print, and prefer federation over stored credentials"],
      "a pipeline run pulling a secret from Azure Key Vault through a service connection and a certificate from secure files, with masked *** values in the log.",
      ["D4"]),
    R("gh-actions.37", "Secrets and variables at repo, environment and org level", ["D4"]),
    L("Preventing leaks in pipelines: masking, forks, logs and artifacts", 6,
      "Design Azure Pipelines and GitHub Actions so sensitive information doesn't leak through logs, artifacts, forks or untrusted input.",
      ["masking is a last line of defence: transformed secrets (base64, substrings) aren't masked, so never echo secrets",
       "forks: secrets aren't passed to fork pull request builds by default; pull_request_target in GitHub Actions runs with secrets, so never check out untrusted code in it",
       "untrusted input in scripts (issue titles, branch names) can inject commands; pass it through environment variables",
       "artifacts and caches can capture .env files and credentials; exclude them and limit artifact retention",
       "least privilege: GITHUB_TOKEN permissions, pipeline job authorization scope, environment-scoped secrets and approvals for production",
       "detect leaks: secret scanning and push protection on repositories, and rotate anything exposed"],
      "a pipeline drawn as a pipe with four leak points (log, artifact, fork, injected input), each plugged by a labelled control.",
      ["D4"]),
    R("gh-actions.40", "Script injection and untrusted input", ["D4"]),
], [
    LAB("Lab: Read Key Vault secrets in Azure Pipelines and GitHub Actions without storing credentials", 3, 30,
        ["Create a Key Vault in rg-az401-labs with Azure RBAC, add a secret named demo-secret with a fake value, and give your pipeline's service connection identity Key Vault Secrets User on the vault.",
         "In az401-lab, add an AzureKeyVault@2 step that fetches demo-secret, then a script that prints only its length, and check the log masks the value.",
         "Give your GitHub OIDC app registration Key Vault Secrets User too, and add a workflow step that reads the secret with az keyvault secret show and writes only its length.",
         "Upload a small test certificate file as a secure file and download it with DownloadSecureFile@1."],
        "Both runs print the secret's length without revealing it, and the secure file downloads to a temporary path.",
        "Delete the Key Vault (it stays in soft-deleted state; purge it if you want the name back) and the secure file. Key Vault operations in this lab cost less than a US cent.", where=AZ),
], ["what Key Vault stores", "RBAC versus access policies", "soft delete and purge protection", "Key Vault references",
    "secret variables and forks", "Key Vault-linked variable groups and AzureKeyVault@2", "secure files", "GitHub secrets scopes",
    "masking limits", "script injection and pull_request_target"]))

# ------------------------------------------------------------------------------------------------ 13
S.append(SEC("Security and compliance scanning", [
    R("devsecops-secure-the-pipeline.13", "SAST, SCA, DAST and IaC scanning: what each finds and misses", ["D4"]),
    R("gh-security.09", "GitHub Advanced Security products: Secret Protection, Code Security and what is free", ["D4"]),
    R("gh-security.01", "Secret scanning and push protection", ["D4"]),
    R("gh-security.02", "Dependabot alerts, security updates and version updates", ["D4"]),
    R("gh-security.03", "Code scanning with CodeQL, security policies and the Security tab", ["D4"]),
    N("az-devops.22", "GitHub Advanced Security for Azure DevOps", 7,
      "Configure GitHub Advanced Security for Azure DevOps: secret protection, dependency scanning and code scanning in Azure Repos and Azure Pipelines.",
      ["two products for Azure Repos: GitHub Secret Protection for Azure DevOps and GitHub Code Security for Azure DevOps, billed per active committer and turned on per repository, project or organization",
       "secret protection: push protection blocks pushes that contain known secret types, and secret scanning alerts cover the history",
       "dependency scanning: the AdvancedSecurity-Dependency-Scanning@1 task finds vulnerable open-source packages",
       "code scanning: AdvancedSecurity-Codeql-Init@1, the build or autobuild, and AdvancedSecurity-Codeql-Analyze@1; results in the repository's Advanced Security tab",
       "alerts, dismissals and permissions; pull request annotations",
       "Microsoft Defender for Cloud reads these results for a single view"],
      "an Azure Repos repository settings page with the two Advanced Security toggles, then a pipeline with the three tasks feeding alerts into an Advanced Security tab.",
      ["D4"]),
    N("az-devops.23", "Microsoft Defender for Cloud DevOps security: connecting Azure DevOps and GitHub", 6,
      "Connect Azure DevOps and GitHub to Microsoft Defender for Cloud DevOps security and use its inventory, findings and recommendations.",
      ["DevOps security in Defender for Cloud: connectors for Azure DevOps, GitHub and GitLab give one inventory of organizations, projects and repositories",
       "findings in one place: code, secret and dependency findings from GitHub Advanced Security and GitHub Advanced Security for Azure DevOps, plus infrastructure-as-code misconfigurations",
       "posture: recommendations such as enabling secret scanning or branch protection, and (with Defender CSPM) code-to-cloud mapping that links a container image to the repository that built it",
       "cost: foundational CSPM (free) gives the inventory, recommendations and findings; the paid Defender CSPM plan adds pull request annotations, code-to-cloud mapping and attack paths",
       "set up: Environment settings > Add environment > Azure DevOps or GitHub, authorize, choose scope; Azure DevOps needs Project Collection Administrator with Basic access and third-party application access via OAuth turned on; GitHub needs an organization owner to install the app",
       "who uses it: security teams watch posture; developers fix in their pull requests"],
      "Defender for Cloud in the centre with connectors to Azure DevOps and GitHub, findings flowing in, and a code-to-cloud line from a repository to a running container.",
      ["D4"]),
], [
    LAB("Lab: Turn on secret scanning, Dependabot and CodeQL on a public repository", 5, 30,
        ["In your public az401-app repository, open Settings > Advanced Security and enable Dependabot alerts, Dependabot security updates, secret scanning with push protection and CodeQL default setup.",
         "Add an old version of a package with a known vulnerability to package.json on a branch and open a pull request; read the dependency review result and the Dependabot alert after merge.",
         "Try to push a test token that matches a supported pattern from GitHub's documentation and read the push protection message (don't bypass it).",
         "Open the Security tab and the code scanning results from the CodeQL default setup run."],
        "Dependabot raised an alert, push protection blocked the test token, and CodeQL has completed at least one analysis visible in the Security tab.",
        "Revert the vulnerable dependency. These features are free on public repositories.", where=GH),
], ["SAST, SCA, DAST, secret and IaC scanning", "GitHub Secret Protection and GitHub Code Security", "push protection",
    "Dependabot alerts, security updates and version updates", "CodeQL default and advanced setup", "container image scanning",
    "licence scanning", "GitHub Advanced Security for Azure DevOps tasks", "Defender for Cloud DevOps connectors",
    "code-to-cloud mapping"]))

# ------------------------------------------------------------------------------------------------ 14
S.append(SEC("Monitoring Azure DevOps, GitHub and applications", [
    RX("az-core.33", "Azure Monitor: metrics, Log Analytics, alerts and Application Insights", ["D5"]),
    L("Azure Monitor and Log Analytics for Azure DevOps and GitHub, and alerts for pipeline events", 7,
      "Integrate Azure Monitor and Log Analytics with Azure DevOps and GitHub, configure GitHub insights and charts, and alert on pipeline and workflow events.",
      ["Azure DevOps audit streaming to Log Analytics (also Splunk and Azure Event Grid); GitHub audit log streaming to Azure Event Hubs or Azure Blob Storage",
       "dashboards for flow: cycle time, time to recovery and lead time from Azure Boards Analytics, Azure Monitor workbooks and GitHub Projects insights",
       "GitHub insights: repository Insights (pulse, contributors, traffic), Projects insights charts you create and configure, and Actions usage metrics and performance metrics",
       "alerts for Azure Pipelines: notifications on failed runs, service hooks to Teams, and the Azure Monitor alerts check on environments",
       "alerts for GitHub Actions: notification settings for workflow runs, webhooks (workflow_run, check_run) to a chat or incident tool",
       "Azure Monitor alerts on the deployed app: metric and log alerts with action groups that open incidents or call Azure SRE Agent"],
      "Azure DevOps and GitHub streaming audit events into Log Analytics, a workbook chart on top, and alert arrows going to a Teams channel and an action group.",
      ["D5"]),
    R("gh-actions.52", "Monitoring and auditing Actions", ["D5"]),
    N("az-devops.28", "Application Insights: requests, dependencies, distributed tracing and availability", 7,
      "Configure Application Insights for an application and analyse requests, dependencies, distributed traces and availability.",
      ["workspace-based Application Insights resources store telemetry in a Log Analytics workspace",
       "instrumenting: the Azure Monitor OpenTelemetry Distro for .NET, Java, Node.js and Python; autoinstrumentation for App Service; connection strings, not instrumentation keys",
       "telemetry types: requests, dependencies, exceptions, traces, page views and custom events and metrics",
       "the application map and the transaction search with end-to-end transaction details for distributed tracing",
       "availability tests (standard tests) from several regions with alerts; failures and performance blades",
       "live metrics and sampling to control cost"],
      "an application map with a web app, an API and a database as nodes, a slow dependency highlighted red, and an end-to-end transaction timeline opening beneath it.",
      ["D5"]),
    RX("az-admin.43", "Querying logs with KQL in Log Analytics", ["D5"]),
    L("Analysing performance: infrastructure indicators, application telemetry and distributed traces", 6,
      "Analyse infrastructure performance indicators (CPU, memory, disk, network) and application performance from collected telemetry and traces.",
      ["infrastructure indicators: CPU percentage, available memory, disk IOPS and latency, network in and out; VM insights and Container insights views",
       "what to look for: saturation, sudden changes after a deployment, and correlation between infrastructure and app metrics",
       "application performance: request rate, failure rate and duration percentiles (p50, p95, p99), dependency duration",
       "KQL examples: requests | summarize percentile(duration, 95) by bin(timestamp, 5m); Perf or InsightsMetrics for CPU",
       "distributed tracing: follow operation_Id across services to find the slow hop",
       "turn findings into alerts and dashboards; annotate deployments to see their effect"],
      "four small metric charts (CPU, memory, disk, network) with a deployment marker, then a p95 duration chart and a trace waterfall pointing to the slow service.",
      ["D5"]),
], [
    LAB("Lab: Instrument the app with Application Insights and query it with KQL", "az-devops.28", 30,
        ["Create a workspace-based Application Insights resource in rg-az401-labs and add its connection string to the web app (or enable autoinstrumentation on an App Service web app).",
         "Generate traffic, then open the application map, the Failures and Performance views and one end-to-end transaction.",
         "In Logs, run KQL queries for request count by result code, p95 duration in 5-minute bins with render timechart, and the slowest dependencies.",
         "Create a standard availability test against the home page and an alert rule on its failures with an email action group."],
        "Your queries return results, the availability test shows green locations, and the alert rule exists.",
        "Delete the web app, availability test and Application Insights resource when done (a small lab stays within the free data allowance).", where=AZ),
], ["Azure Monitor and Log Analytics with DevOps tools", "audit streaming from Azure DevOps and GitHub", "GitHub insights and charts",
    "alerts for Azure Pipelines and GitHub Actions events", "Application Insights telemetry types", "OpenTelemetry and connection strings",
    "application map and transaction search", "availability tests", "KQL operators", "infrastructure performance indicators"]))

# ------------------------------------------------------------------------------------------------ 15
S.append(SEC("Operating with AI agents: Azure SRE Agent, the Observability Agent and agent logs", [
    L("Azure SRE Agent: what it is and how to deploy and configure it", 7,
      "Deploy and configure Azure SRE Agent for an application's resources, with the right permissions, run mode and integrations.",
      ["Azure SRE Agent (generally available since March 2026): an AI operations agent that connects to Azure resources, monitoring and incident tools and code repositories, investigates incidents, and proposes or carries out mitigations",
       "deploying: in the Azure portal create the agent (subscription, its own resource group, name, an offered region), then choose the managed resource groups it watches; you need permission to assign roles (User Access Administrator or Role Based Access Control Administrator) and the Microsoft.App resource provider",
       "the agent's identity: a user-assigned managed identity with Reader, Log Analytics Reader and Monitoring Reader on each managed resource group, plus Reader or Privileged (contributor-type) roles chosen at creation; missing permissions are requested on behalf of an SRE Agent Administrator and not kept",
       "user roles on the agent: SRE Agent Reader, Standard User, Author and Administrator; only an Administrator approves actions",
       "integrations: Azure Monitor alerts by default, or one incident platform such as PagerDuty or ServiceNow; GitHub and Azure DevOps for code, issues and work items; custom instructions, knowledge, skills and scheduled tasks",
       "billing in Azure Agent Units: an always-on charge per agent-hour until the agent is deleted, plus active usage by tokens; set a monthly active-flow limit"],
      "a portal create blade for the agent, then a diagram of the agent's managed identity connected to two resource groups, Azure Monitor alerts, an incident tool and a GitHub repository, with four user-role badges.",
      ["D5"]),
    L("Investigating and resolving issues raised by Azure SRE Agent", 7,
      "Investigate and resolve issues raised by Azure SRE Agent: read its findings, approve or reject actions, and turn fixes into code changes.",
      ["an incident arrives (an Azure Monitor alert or an incident tool); the agent gathers metrics, logs, recent deployments and configuration changes",
       "its findings: a timeline, the likely cause, evidence (queries and charts) and proposed mitigations such as restart, scale out or roll back",
       "run modes per incident response plan or scheduled task: Review (it proposes, an SRE Agent Administrator approves or denies Azure write actions) or Autonomous (it acts, then reports); start production in Review",
       "from mitigation to fix: with its GitHub or Azure DevOps connection the agent can file an issue or work item with the evidence, and Copilot cloud agent can draft the pull request for people to review",
       "close the loop: verify recovery in Azure Monitor, record the incident, and add a runbook or alert so it is caught earlier next time",
       "you stay accountable: check evidence before approving anything that changes production"],
      "an incident timeline: alert > agent investigation (charts and log snippets) > proposed actions with Approve buttons > recovery chart > a linked GitHub issue and pull request.",
      ["D5"]),
    L("Azure Copilot Observability Agent: investigations and Azure Monitor issues", 7,
      "Deploy and configure the Azure Copilot Observability Agent and use its investigations and Azure Monitor issues to analyse problems in Azure workloads.",
      ["what it is: an agent in Azure Monitor that chats with your logs and metrics and runs deep investigations that correlate application, infrastructure and platform signals (best for AKS, Application Insights and VMs); the core is generally available, while Azure Monitor issues and autonomous operations are in preview",
       "starting an investigation: Investigate on a fired alert, the agent button in Application Insights or Logs, or chat; the result lists likely causes, evidence and next steps",
       "Azure Monitor issues: the saved record of an investigation (severity, state, alerts, resources) stored in an Azure Monitor workspace; creating one needs Issue Contributor, Monitoring Contributor or Contributor on that workspace; action groups on the workspace send notifications or tickets",
       "setting up: chat and investigations need only Azure Copilot access, which tenant administrators control; autonomous operations need an Observability Agent resource with a managed identity, target resources and custom instructions",
       "it never remediates: it doesn't restart, change or resolve anything; billing is in Azure Agent Credits (not the Azure Agent Units of Azure SRE Agent)",
       "how it differs from Azure SRE Agent: an investigator that informs people versus an agent that can take approved actions"],
      "an Azure Monitor alert page with an 'Investigate' action opening an investigation panel listing findings (anomalous metric, related change, log evidence) and next steps, saved as an issue in an Azure Monitor workspace.",
      ["D5"]),
    L("Natural-language log queries and GitHub Copilot agent logs", 6,
      "Interrogate logs with natural-language queries and basic KQL, and configure collection and management of GitHub Copilot agent logs.",
      ["natural language to KQL: describe the question in Log Analytics or ask Azure Copilot, read the generated KQL, run it, then refine it by hand",
       "basic KQL you must still read: where, project, summarize, count, bin, top, render, join",
       "Copilot cloud agent session logs: each session's log shows its reasoning, tools, commands, tests and token use; open it from the pull request, the repository's Agents tab or the agents panel; stopping a session keeps commits already pushed",
       "audit: filter the organization or enterprise audit log with actor:Copilot (180 days); events carry actor_is_agent and agent_session_id that links them to the session; stream the audit log to a SIEM or storage to keep it longer",
       "usage: Copilot usage metrics dashboards and API (generally available) show adoption, including cloud agent and code review activity; they need the metrics policy and the right role",
       "in VS Code: the Agent Debug Logs panel, the Chat Debug view and the GitHub Copilot output channels for troubleshooting the IDE side"],
      "a Log Analytics query box with a natural-language prompt turning into KQL below it; then a pull request's 'View session' log listing an agent's steps, and an audit log stream going to storage.",
      ["D5"]),
], [
    LAB("Lab: Ask in plain language, read the KQL, and review a cloud agent session log", 2, 25,
        ["In the Log Analytics workspace behind your Application Insights resource (or the lab's workspace), use the natural-language query option or Azure Copilot to ask for failed requests in the last hour by operation.",
         "Read the generated KQL, run it, then edit it to add a 5-minute bin and render timechart.",
         "If your plan includes Copilot cloud agent, assign it a small issue in az401-app (for example 'add a CONTRIBUTING.md'), then open its pull request and the session log and list three steps it took.",
         "If not, open your organization's audit log (or your account's security log) and filter with actor:Copilot instead, and note what is recorded."],
        "You have a working KQL query you edited from a natural-language start, and a list of three agent steps (or the Copilot audit events you found).",
        "Close or merge the agent's pull request. Azure SRE Agent isn't deployed in this lab because it bills continuously; the lessons walk through it.", where=AZ),
], ["what Azure SRE Agent does", "deploying and permissions for Azure SRE Agent", "review mode versus acting within limits",
    "integrations for incidents and code fixes", "reading an agent's investigation", "turning a mitigation into a code fix",
    "the Azure Copilot Observability Agent and issues", "natural-language to KQL", "Copilot cloud agent session logs", "Copilot audit log events"]))

# ------------------------------------------------------------------------------------------------ 16
S.append(SEC("Final review and exam strategy", [
    R("core-exam.04", "Answering scenario questions: keywords and elimination"),
    L("Final review: processes, source control and pipelines", 7,
      "Recall the decisions AZ-401 tests in its first three domains and spot the clue words that point to each answer.",
      ["processes: Boards process and work item choices, AB# links, notifications versus service hooks, DORA and flow metrics, wikis and Mermaid, instructions, agents, skills and MCP servers",
       "source control: branch strategies, worktrees, branch policies versus rulesets, rules for Copilot cloud agent, hooks, recovery, removing data, ADO-to-GitHub migration",
       "pipelines: Azure Pipelines versus GitHub Actions, agents and runners, triggers, variables, templates, environments and checks, Agentic Workflows",
       "packages, tests and gates; deployment strategies, slots, flags, ordered deployments, hotfixes; IaC and configuration; pipeline health and retention",
       "clue words: 'without storing secrets' > workload identity federation, 'only tested packages' > @Release view, 'traffic share' > canary, 'enforce a template' > required template check"],
      "three domain cards flipping to reveal their top decisions, then a quick-fire list of clue words matched to answers.",
      ["D1", "D2", "D3"]),
    L("Final review: security and instrumentation", 6,
      "Recall the decisions AZ-401 tests in its security and instrumentation domains and avoid the common traps.",
      ["identity: managed identity versus service principal, GitHub Apps versus PATs versus GITHUB_TOKEN, access levels and permissions",
       "secrets: Key Vault, secret variables, secure files, environment secrets and leak prevention",
       "scanning: GitHub Advanced Security on GitHub and for Azure DevOps, Dependabot, CodeQL, Defender for Cloud DevOps security",
       "monitoring: Azure Monitor and Log Analytics with DevOps tools, GitHub insights, alerts, Application Insights, KQL and natural-language queries",
       "AI agents: Azure SRE Agent (roles, run modes, billing), the Azure Copilot Observability Agent and Azure Monitor issues, Copilot agent session logs and audit events; people approve changes",
       "traps: Deny beats Allow, masking isn't protection, Copilot code review isn't an approval, the requester can't approve the cloud agent's pull request, the Observability Agent never remediates"],
      "two domain cards with their key decisions, then a 'trap' list where each wrong assumption is crossed out and corrected.",
      ["D4", "D5"]),
    R("core-exam.06", "Using mock tests well: review, gap list and retake"),
    R("core-exam.07", "Exam day: online proctoring checklist and time management"),
], [], ["AZ-401 domain weights", "Boards and GitHub integration choices", "branch policy and ruleset scenarios",
    "pipeline design scenarios", "deployment strategy scenarios", "identity and secrets scenarios", "scanning scenarios",
    "monitoring and KQL scenarios", "AI agent scenarios", "exam-day strategy"]))


OUTLINE = {
    "slug": SLUG,
    "title": "Agentic DevOps Engineer Expert (AZ-401) Exam Prep",
    "subtitle": "Azure DevOps and GitHub with AI: flow of work, source control, pipelines, security and monitoring with agents, for the AZ-401 exam",
    "level": "advanced",
    "project": "One practice app (az401-app on GitHub) taken from plan to production: Azure Boards linked to GitHub, protected "
               "branches in Azure Repos and GitHub, a multi-stage YAML pipeline with templates and approvals, an Azure "
               "Artifacts feed, tests and coverage, slot-swap deployment with a feature flag, Bicep through OIDC, Key Vault "
               "secrets without stored credentials, GitHub Advanced Security, Application Insights with KQL, MCP servers and "
               "a GitHub Agentic Workflow",
    "prerequisites": ["git-for-beginners", "devops-continuous-integration-and-deployment"],
    "exam": {"code": "AZ-401", "domains": [
        {"tag": "D1", "name": "Design and implement processes and communications", "weight": "15-20%"},
        {"tag": "D2", "name": "Design and implement a source control strategy", "weight": "10-15%"},
        {"tag": "D3", "name": "Design and implement build and release pipelines", "weight": "35-40%"},
        {"tag": "D4", "name": "Design and implement a security and compliance plan", "weight": "15-20%"},
        {"tag": "D5", "name": "Implement an instrumentation strategy", "weight": "15-20%"},
    ]},
    "page": {
        "description": (
            "<p>Prepare for <strong>Microsoft AZ-401: Designing and Implementing Microsoft Agentic DevOps "
            "Solutions</strong>, the exam for <strong>Microsoft Certified: Agentic DevOps Engineer Expert</strong>. "
            "AZ-401 replaces AZ-400, which Microsoft retires on 1 February 2027. <strong>AZ-401 is in beta</strong> "
            "(December 2026): it is offered in English, beta results arrive after the exam goes live, and Microsoft's "
            "Practice Assessment isn't available yet. We update the course as the exam moves to general availability.</p>"
            "<p>Short video lessons cover all five domains across <strong>Azure DevOps and GitHub</strong>: Azure Boards "
            "and GitHub Projects, success metrics and dashboards, branch policies and rulesets, Azure Pipelines and GitHub "
            "Actions, packages, testing, deployment strategies, infrastructure as code, identity, secrets and GitHub "
            "Advanced Security, and Azure Monitor with Application Insights and KQL. You also learn the new agentic "
            "skills: GitHub Copilot across the lifecycle, the Azure DevOps and GitHub MCP servers, rules for agents, "
            "GitHub Agentic Workflows, Azure SRE Agent and the Azure Copilot Observability Agent.</p>"
            "<p>Each section ends with a 10-question quiz with explained answers, and guided labs use a free Azure "
            "DevOps organization, a GitHub account and your own Azure subscription, with cost notes and clean-up. The "
            "course ends with a review and two full practice exams.</p>"
        ),
        "highlights": [
            "Follows the current AZ-401 study guide and its five domain weights (exam in beta, Dec 2026)",
            "Explains what changed from AZ-400, which retires on 1 February 2027",
            "Azure DevOps and GitHub side by side, as the exam expects",
            "Agentic DevOps: GitHub Copilot, MCP servers, Agentic Workflows and Azure SRE Agent",
            "A 10-question quiz with explained answers after every section",
            "Guided labs on one practice app, with cost notes and clean-up steps",
            "A final review and two full practice exams",
        ],
        "who_this_is_for": [
            "DevOps engineers, developers and administrators preparing for Microsoft AZ-401",
            "Anyone who was studying for AZ-400 and needs to move to AZ-401",
            "Engineers bringing GitHub Copilot and AI agents into Azure DevOps and GitHub delivery",
        ],
        "prerequisites": [
            "Working knowledge of Git and of one CI/CD tool",
            "Experience administering or developing on Azure; YAML, basic Bicep and KQL help",
            "A free Azure DevOps organization, a GitHub account and an Azure subscription for the labs (most labs cost nothing or cents)",
        ],
        "learning_outcomes": [
            "Design the flow of work, traceability, success metrics and documentation across Azure Boards and GitHub",
            "Configure MCP servers, instructions, custom agents and skills for agentic development",
            "Design branching strategies, pull request workflows and branch rules, including rules for GitHub Copilot",
            "Build multi-stage Azure Pipelines and GitHub Actions workflows with templates, environments and approvals",
            "Choose deployment strategies and implement slots, feature flags, containers and database changes",
            "Secure automation with managed identities, workload identity federation, Key Vault and GitHub Advanced Security",
            "Monitor with Azure Monitor, Application Insights and KQL, and work with Azure SRE Agent and agent logs",
        ],
        "seo_title": "AZ-401 Agentic DevOps Engineer Expert Exam Prep (replaces AZ-400)",
        "seo_description": "Prepare for Microsoft AZ-401 (beta), the exam replacing AZ-400: Azure DevOps and GitHub pipelines, security and monitoring, plus Copilot, MCP servers and Azure SRE Agent.",
        "tools": ["Azure DevOps", "Azure Pipelines", "Azure Boards", "GitHub", "GitHub Actions", "GitHub Copilot",
                  "GitHub Advanced Security", "Azure Monitor", "Azure Key Vault", "Bicep"],
    },
    "sections": S,
    "notes": [
        "Built from the official AZ-401 study guide (generator/inputs/exam-guides/<slug>.md, read 23 Dec 2026; exam in beta) with research notes in generator/inputs/research/<slug>.md. The slug is the old AZ-400 course's: the owner chose to retarget it to AZ-401 (23 Dec 2026).",
        "Say plainly that AZ-401 is in beta (Dec 2026) where exam facts come up, and tell learners to check the exam page. Never present AZ-400 as the target; mention it only as the exam being retired on 1 Feb 2027.",
        "Current names: Microsoft Entra ID (not Azure AD), GitHub Secret Protection and GitHub Code Security (the 2025 split of GitHub Advanced Security), GitHub Advanced Security for Azure DevOps (with the same two products), Managed DevOps Pools, workload identity federation, Azure Machine Configuration (Automation State Configuration is retiring), Azure Monitor OpenTelemetry Distro and connection strings (not instrumentation keys), Azure SRE Agent, the Azure Copilot Observability Agent, GitHub Agentic Workflows (gh aw), Copilot cloud agent (formerly Copilot coding agent), AI Credits (formerly premium requests).",
        "Fast-moving AI features (Agentic Workflows, Azure SRE Agent, the observability agent, MCP servers, Copilot cloud agent rules): teach what the research notes confirm, call previews previews, and avoid version-specific UI details that change weekly.",
        "Labs use one practice app az401-app (a small Node.js web app) in a public GitHub repository, a free Azure DevOps organization with project az401-lab, and resource group rg-az401-labs in the learner's Azure subscription. New Azure DevOps organizations must request the free Microsoft-hosted parallelism grant; until then use one free self-hosted agent. Every lab states its cost and clean-up; Azure SRE Agent is not deployed in a lab because it bills continuously.",
        "New shared lessons az-devops.01-.30 (registered in generator/inputs/azure-shared.md): write them course-neutral (no course name, no 'in this course', no exam domain names in the script). Reused sibling lessons (az-core.30, .33; az-admin.18, .27, .29, .43) are listed once they are on main.",
    ],
    "source": "planned in a Claude session from the official exam guide; content written in Claude sessions (no API)",
}


def main() -> int:
    if MISSING:
        print("not yet on main (left out for now; re-run after they merge): " + ", ".join(MISSING))
    errs = validate_outline(OUTLINE)
    if errs:
        print("problems:\n  " + "\n  ".join(errs))
        return 1
    if "--check" in sys.argv:
        print("outline OK")
        return 0
    save_outline(OUTLINE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
