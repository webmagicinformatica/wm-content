# Azure DevOps organizations, projects and teams, and access levels: Basic, Stakeholder and Visual Studio subscribers

A product manager needs to see the backlog. A contractor needs to fix code in one repository. A tester needs to write test plans. If you give all three the same access, you either pay for licences nobody uses or open more than anyone needs. Getting the structure and the access levels right first makes every later permission decision simpler.

## Organization, projects and teams

Azure DevOps Services is arranged in three layers:

- **Organization**: the top-level container, for example `dev.azure.com/my-org`. Billing, access levels, policies and the connection to your identity provider live here. An organization can be connected to **one Microsoft Entra ID tenant**, so people sign in with their work accounts and you can use Entra groups.
- **Project**: holds work items, repositories, pipelines, test plans and feeds. A project's **visibility** is private (only members can see it) or public (anyone can read it). Public projects must first be allowed by an organization policy.
- **Team**: a group of people inside a project. Every project starts with a default team, and you add one team per product area or squad.

A team owns its own planning view of the project:

- **Area paths**: which work items belong to the team.
- **Iterations**: which sprints the team works in.
- **Backlogs and boards**: built from the team's area paths and iterations.
- **Dashboards**: team dashboards for the team's own charts and widgets.

Use one project with several teams when products share code, processes and reporting. Use separate projects when the boundaries are strong, for example different customers or different security needs.

## Access levels

An **access level** decides which features a user can open. It is assigned at the organization level and is separate from permissions, which decide what a user may do inside a project. Both must allow an action.

| Access level | What it opens | Cost |
|---|---|---|
| **Stakeholder** | Work items, boards and backlogs; limited Repos and Pipelines features | Free, any number of users |
| **Basic** | Code, pipelines, boards, artifacts | First five users free, then paid |
| **Basic + Test Plans** | Everything in Basic plus authoring test plans | Paid |
| **Visual Studio Subscriber** | Basic or Basic + Test Plans, depending on the subscription | Included with the subscription |

Notes on each:

- **Stakeholder** suits people who plan, track and review work but don't write code. In a private project, Stakeholders can't see code. Check the access level reference in the documentation for the exact Pipelines and Repos features they get.
- **Basic** is the normal level for developers.
- **Basic + Test Plans** is only needed by people who create and manage test plans in Azure Test Plans.
- **Visual Studio subscribers** are detected when they sign in with the account that holds the subscription. They don't use one of your paid Basic licences.

Check the current Azure DevOps pricing page for the price of Basic and Basic + Test Plans.

## Group rules

Assigning access by hand does not scale. A **group rule** (Organization settings > Users > Group rules) says: members of this Microsoft Entra group get this access level, join these projects as these project groups, and get these extensions. When someone joins the Entra group, Azure DevOps applies the rule. When they leave, the rule's access goes with them. If a user matches several rules, they get the highest access level among them.

## GitHub equivalents

GitHub organizations use different words for similar ideas:

- **Organization members**: people who belong to the organization and receive its base permissions on repositories.
- **Outside collaborators**: people who are not members but have access to chosen repositories only. They can't be added to teams. This is the usual choice for contractors.
- **Teams**: groups of members that receive access to repositories together, and can be nested.

## Worked example

Asha's company has one organization connected to its Entra tenant, and one project, `octo-app`, with teams Web and Mobile.

- Developers are in the Entra group `octo-devs`. A group rule gives them **Basic** and adds them to the project's Contributors group.
- Product owners are in `octo-product`. A group rule gives them **Stakeholder**, which is enough for boards and backlogs.
- Two QA leads author test plans, so they get **Basic + Test Plans**.
- An architect with a Visual Studio Enterprise subscription is recognised automatically and uses no paid licence.
- On the GitHub side, an external agency is added as **outside collaborators** on one repository.

## Try it

1. Sign in to `dev.azure.com`, open your organization, and go to **Organization settings > Users**.
2. Look at the **Access level** column and note who has Basic and who has Stakeholder.
3. Open **Group rules** and select **Add a group rule**. Pick an Entra group (if your organization is connected to Entra ID), choose **Stakeholder**, and add a project as Readers.
4. In a project, open **Project settings > Teams** and create a team called `web`. Look at its area path and iterations.
5. Clean up: delete the test team and the group rule.

## Exam tips

- Someone who only views and updates work items needs **Stakeholder**, not Basic.
- Creating and managing test plans needs **Basic + Test Plans** or a qualifying Visual Studio subscription.
- **Group rules** with Microsoft Entra groups are the answer for automatic access level and project membership at scale.
- Teams own area paths, iterations, backlogs and dashboards; projects own repositories and pipelines.
- In GitHub, a contractor who needs one repository is an **outside collaborator**, not an organization member.

## Key terms

- **Access level**: what features a user can open, set per user at the organization.
- **Stakeholder**: the free access level for planning and tracking work.
- **Group rule**: maps an Entra group to an access level, projects and extensions.
- **Team**: a group in a project that owns area paths, iterations, backlogs and dashboards.
- **Outside collaborator**: a GitHub user with access to chosen repositories but no organization membership.
