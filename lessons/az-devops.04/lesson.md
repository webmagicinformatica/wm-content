# Azure Boards: process templates, work item types, backlogs and sprints

When you create a project in Azure DevOps, one of the first questions is which **process** to use. It looks like a small choice, but it decides the names of your work items, the states they move through and how your backlogs are built. Choosing well, and knowing how to adapt it, saves a painful change later.

## The four default processes

A process defines the **work item types**, their fields, states and rules. Azure Boards ships four system processes:

| Process | Work item types (main ones) | Good for |
|---|---|---|
| **Basic** | Epic, Issue, Task | Small teams that want the simplest model |
| **Agile** | Epic, Feature, User Story, Task, Bug | Teams that write user stories and plan with them |
| **Scrum** | Epic, Feature, Product Backlog Item, Task, Bug, Impediment | Teams that follow Scrum closely |
| **CMMI** | Epic, Feature, Requirement, Task, Bug, plus Change Request, Risk, Review and Issue | Teams that need formal change control and audit trails |

The processes differ in names and states more than in capability. Agile uses states such as New, Active, Resolved and Closed; Scrum uses New, Approved, Committed and Done.

## Inherited processes

The four **system processes can't be edited**. To change one, create an **inherited process**: open **Organization settings > Boards > Process**, choose a system process and select **Create inherited process**. In the copy you can:

- add custom fields and change field rules (required, read-only, default values);
- add or hide states;
- add custom work item types, and add a portfolio backlog level;
- change the layout of the work item form.

Then change your project to use the inherited process. Every project that uses it gets the changes, so keep one inherited process per way of working, not one per project.

## Backlogs and the hierarchy

Work items are linked in a **parent-child** hierarchy, so small items roll up into bigger ones. In the Agile process:

```text
Epic: Online checkout
  Feature: Card payments
    User Story: Pay with a saved card
      Task: Add the saved-card API call
      Task: Write unit tests
```

- **Portfolio backlogs** hold Epics and Features, for planning across months.
- The **product backlog** holds User Stories (Product Backlog Items in Scrum, Requirements in CMMI, Issues in Basic), ordered by priority.
- **Tasks** are planned inside a sprint.

Each team can choose whether bugs appear on the backlog with stories, with tasks, or not at all.

## Area paths and iteration paths

Two classification fields decide where a work item belongs:

- **Area paths** answer *who owns it*. Each team selects the area paths it owns, for example `octo-app\Web`, and sees those items on its backlog.
- **Iteration paths** answer *when it is scheduled*. Iterations are sprints with start and end dates, for example `octo-app\Sprint 12`. Each team picks which iterations it uses.

## Sprints

For each sprint, a team uses:

- **Capacity**: hours per day for each person and activity, minus days off, so you can see if the plan fits.
- The **taskboard**: tasks as cards moving from To Do to Done.
- The **sprint burndown**: remaining work over the days of the sprint.

## Kanban boards

The **board** shows backlog items flowing through columns you configure:

- **Columns** map to states, and you can split a column into Doing and Done.
- **WIP limits** (work in progress) set the most items a column should hold. The count turns red when you exceed it; it warns but doesn't block.
- **Swimlanes** separate kinds of work, for example an expedite lane for urgent fixes.
- A **Definition of Done** on each column tells people when an item may move on.

**Delivery Plans** show several teams' backlog items on one calendar timeline, so you can see dependencies across teams.

## Worked example

A team building a web shop picks **Agile**. They need a "Customer impact" field on bugs, so an administrator creates an inherited process, adds the field, and switches the project to it. The Web and Mobile teams each own an area path and share two-week sprints. On their board, the Active column has a WIP limit of 5, and an expedite swimlane holds urgent fixes.

## Try it

1. Open **Organization settings > Boards > Process** and compare the work item types of Agile and Scrum.
2. Select **Agile > Create inherited process**, name it `Agile-test`, and add a field to User Story.
3. In a test project, open **Boards > Backlogs**, add an Epic, a Feature and a User Story, and link them as parent and child.
4. Open the board settings, set a WIP limit on one column and add a swimlane.
5. Clean up: delete the test items, and delete `Agile-test` if no project uses it.

## Exam tips

- Know each process's backlog item: User Story (Agile), Product Backlog Item (Scrum), Requirement (CMMI), Issue (Basic).
- Impediment is Scrum; Change Request, Risk and Review are CMMI.
- To customise a process, create an **inherited process**; system processes can't be edited.
- Area paths are for ownership by team; iteration paths are for scheduling.
- WIP limits on the board warn but don't block.

## Key terms

- **Process**: the set of work item types, fields, states and rules a project uses.
- **Inherited process**: an editable copy of a system process.
- **Area path**: classifies work by owner or product area.
- **Iteration path**: classifies work by sprint or time box.
- **WIP limit**: the target maximum number of items in a board column.
