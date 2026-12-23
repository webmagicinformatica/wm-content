# Designing the flow of work: plan, build, deploy and operate, with feedback cycles

A customer reports that the checkout page sometimes times out. Who hears about it first? Where is it written down? Which change caused it, and how long until a fix reaches production? If your team can't answer those questions quickly, the problem is not the code. It's the flow of work.

## Four phases and their hand-offs

Every change moves through the same four phases. What matters most is the hand-off between them, because that is where work waits and information gets lost.

| Phase | What happens | Typical tools |
|---|---|---|
| Plan | Ideas become work items or issues, ordered in a backlog | Azure Boards, GitHub Issues, GitHub Projects |
| Build | A branch, commits, a pull request and continuous integration (CI) | Azure Repos or GitHub, Azure Pipelines or GitHub Actions |
| Deploy | A release pipeline moves the build through environments with checks | Azure Pipelines environments, GitHub Actions environments |
| Operate | Monitoring, alerts and incidents in production | Azure Monitor, Application Insights |

Operate is not the end. What you learn in production, such as an alert, a slow page or a customer request, goes back to plan as a new work item. That is why the flow is drawn as a loop, not a line.

## Kanban or sprints

Two ways of pacing work are common:

- **Kanban** is pull-based. Work moves across board columns when someone has capacity, and **work in progress (WIP) limits** cap how many items a column can hold. When a column is full, the team finishes work before starting more. Azure Boards shows WIP limits on its Kanban board columns.
- **Scrum** works in fixed **sprints**, for example two weeks. The team commits to a set of items, delivers them and reviews the result.

Kanban suits a steady stream of support and operations work. Sprints suit planned feature work with regular reviews. Either way, keep batches small: a small change is easier to review, test and roll back.

For code, **GitHub flow** fits both: create a short-lived branch from `main`, open a pull request, get a review and green checks, merge, and deploy.

## Feedback cycles

A feedback cycle is the time between doing something and learning whether it worked. Design the flow so each phase gives feedback quickly:

- **Pull request reviews** catch design and logic problems before merge.
- **Build results** report failed compiles and tests within minutes of a push.
- **Deployment checks**, such as approvals and health checks on an environment, stop a bad release before it reaches everyone.
- **Production alerts** from Azure Monitor tell you when users are affected.
- **Customer feedback** arrives as issues or bugs and goes onto the backlog.

The shorter the loop, the cheaper the fix. A failing unit test costs a few minutes. The same bug found by a customer costs an incident, a hotfix and some trust.

## Notifications that help

Feedback only helps if it reaches someone who can act. Too many notifications are as bad as none, because people stop reading them.

- In **Azure DevOps**, use **notification subscriptions** at personal, team, project or organization level. Route a failed build to the team that owns the pipeline, not to everyone.
- In **GitHub**, people choose what to **watch**: participating and @mentions only, all activity, or custom events such as releases. Teams can be notified through CODEOWNERS review requests.
- Send production alerts through action groups to the on-call team, and post summaries to a team channel.

## Traceability by design

Traceability means you can follow a change in both directions. Decide the links up front:

- Every **commit and pull request** links to a work item or issue. In GitHub, `AB#123` links to Azure Boards work item 123, and `Fixes #45` closes GitHub issue 45 when the pull request merges.
- Every **build** records the commit it built and the work items it includes.
- Every **release** lists the builds, and so the changes, that it deployed.
- Every **bug** records the build or release it was found in, using the **Found In** field on Azure Boards bugs.

With these links, you can answer "what changed?" during an incident quickly.

## Where AI fits

AI agents now take part in the flow, so the design must say who approves what:

- **Copilot cloud agent** (formerly Copilot coding agent) can be assigned an issue. It works on a `copilot/` branch and opens a draft pull request. A person with write access must review and merge it, and the person who asked Copilot for the pull request can't approve it.
- **Copilot code review** can join pull requests as an extra reviewer. It adds comments; it doesn't replace a human approval.
- Operations agents such as **Azure SRE Agent** can investigate alerts and raise issues, which bring incidents back into planning.

Write these rules down and enforce them with branch protection and environment approvals.

## Worked example

Asha's team runs octo-app. A Kanban board in Azure Boards has a WIP limit of three in "In progress". A user story is pulled in, a developer creates a branch, and the pull request title includes `AB#214`. The build runs on the pull request and links the story. After merge, the release pipeline deploys to staging, waits for an approval, then deploys to production. Two days later Application Insights raises an alert. The on-call engineer opens a bug, sets Found In to the release's build, and the cycle starts again.

## Try it

1. In a test Azure DevOps project, open **Boards > Boards** and open the board settings (the gear icon), and under **Columns** set a WIP limit on the "Active" column.
2. Create a user story and note its ID.
3. In a connected repository, open a pull request whose description includes `AB#` and the ID.
4. Check that the story's **Development** section shows the pull request.
5. Clean up: abandon the pull request and delete the test story.

## Exam tips

- Know the four phases and which tools belong to each.
- WIP limits belong to Kanban; sprints belong to Scrum.
- `AB#` links GitHub commits and pull requests to Azure Boards.
- Route notifications to the team that acts, using subscriptions in Azure DevOps and watching in GitHub.
- An agent's pull request still needs human review and approval.

## Key terms

- **Flow of work**: the path a change takes from idea to production and back.
- **WIP limit**: the most items a board column may hold at once.
- **Feedback cycle**: the time between an action and learning its result.
- **Traceability**: links that connect work items, commits, builds, releases and bugs.
