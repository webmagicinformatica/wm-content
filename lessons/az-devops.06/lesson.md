# Linking work and code: Azure Boards with GitHub, AB# mentions and traceability

An auditor asks a simple question: "Which code change delivered this requirement, and which build shipped it?" If work items and code live in separate tools with no links, the answer takes days. With Azure Boards linked to your repositories, it is a click on the work item.

## Connect Azure Boards to GitHub

Two steps connect a GitHub organization to an Azure DevOps project:

1. **Install the Azure Boards app for GitHub** from GitHub Marketplace on your GitHub organization, for all repositories or for selected ones.
2. In Azure DevOps, open **Project settings > GitHub connections** (under Boards), select **Connect your GitHub account**, and choose the repositories.

One connection can cover many repositories, and you can add or remove repositories later. GitHub Enterprise Server repositories use a separate connection option. You need to be an administrator of the GitHub organization (or repositories) and a Project Administrator in Azure DevOps.

## AB# mentions

Once connected, you link GitHub work to a work item by writing **`AB#` followed by its ID**:

- in a **commit message**;
- in a **pull request title or description**;
- in a GitHub issue.

For example, `AB#123` links to Azure Boards work item 123. The mention becomes a link on the GitHub side, and the commit or pull request appears on the work item.

To **close** work automatically, put `Fixes`, `Fixed` or `Fix` before the mention in a pull request title or description, for example `Fixes AB#123`. When the pull request merges into the **default branch**, Azure Boards moves the work item to its done state.

```bash
git commit -m "Add saved-card API call AB#123"
git push origin feature/saved-card

gh pr create --base main \
  --title "Pay with a saved card" \
  --body "Fixes AB#123"
```

## Linking in Azure Repos

If your code is in Azure Repos, no app is needed:

- Write **`#123`** in a commit message or pull request description to link work item 123.
- Use the **Work items** section of a pull request to link items directly.
- A **branch policy, Check for linked work items**, can require every pull request into `main` to have at least one linked item.
- The pull request completion option **Complete associated work items after merging** closes linked items when it merges.

## The Development section

On every work item, the **Development** section lists linked branches, commits, pull requests and builds, from GitHub and Azure Repos. You can also **create a branch** from the work item, so the link exists before the first commit. On the board, cards show small icons for linked GitHub commits and pull requests, and you can add an Azure Boards status badge to a GitHub README.

## End-to-end traceability

Traceability means you can follow a chain in both directions:

```text
Requirement -> commits -> pull request -> build -> release -> test results
```

- **Forward**: from a user story, see the code, the pipeline run that built it and the release that deployed it.
- **Backward**: from a failing release, find the pull request and the requirement behind it.
- **Bug traceability**: a bug created from a failed test, or from a test run in Azure Test Plans, records the build and test that found it.

Pipelines help too: Azure Pipelines can link work items to builds and releases automatically, so each run lists the work it contains.

## Worked example

A team plans in Azure Boards and codes on GitHub. A developer picks story 123, creates a branch from the work item, and commits with `AB#123` in the message. The pull request description says `Fixes AB#123`. Reviewers approve, it merges into `main`, and the story moves to Closed. The story's Development section now shows the branch, two commits, the pull request and the pipeline run, which is the evidence the auditor asked for.

## Try it

1. Create a test GitHub repository in your own account or organization.
2. Install the **Azure Boards** app from GitHub Marketplace for that repository.
3. In a test Azure DevOps project, open **Project settings > GitHub connections** and connect the repository.
4. Create a user story, note its ID, and commit to the repository with `AB#<id>` in the message.
5. Open the user story and check the **Development** section.
6. Clean up: remove the connection, uninstall the app from the repository and delete the test repository.

## Exam tips

- Linking GitHub code to Azure Boards needs the **Azure Boards app** plus a **GitHub connection** in project settings.
- `AB#123` links; `Fixes AB#123` in a pull request also closes the item when it merges into the **default branch**.
- In Azure Repos, use `#123`, and the **Check for linked work items** branch policy to enforce links.
- The work item's **Development** section is where traceability shows.

## Key terms

- **AB# mention**: `AB#` plus an ID, linking GitHub work to an Azure Boards work item.
- **GitHub connection**: the link between an Azure DevOps project and GitHub repositories.
- **Development section**: the part of a work item that lists linked code and builds.
- **Traceability**: following work from requirement to code, build, release and test.
