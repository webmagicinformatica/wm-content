# Lab: Plan a sprint in Azure Boards, link it to GitHub and build a dashboard

## Goal

Plan a small sprint in Azure Boards, link a GitHub pull request to a user story so the merge closes it, and build a team dashboard that shows the work.

## Where and cost

- Your free Azure DevOps organization and GitHub account, in the browser.
- About 30 minutes. Nothing here costs money.

## Before you start

Continue in the `az401-lab` project and the `az401-app` repository from the setup lab. You need Project Administrator in Azure DevOps and admin rights on the GitHub repository.

## Plan the sprint

1. In `az401-lab`, go to **Boards > Backlogs** and select the **Features** backlog level at the top right.
2. Select **+ New Work Item**, enter `Checkout page` and press Enter.
3. Switch to the **Stories** backlog level. Add three user stories: `Show cart total`, `Apply discount code` and `Pay by card`.
4. Drag each story onto the `Checkout page` feature in the **Mapping** pane (open it from **View options > Mapping**), or open each story and add the feature as its **Parent**.
5. Go to **Project settings > Boards > Team configuration > Iterations**. Make sure **Sprint 1** is selected for the team and give it start and end dates (for example, today and two weeks from today).
6. Back in **Boards > Backlogs**, drag `Show cart total` and `Apply discount code` onto **Sprint 1** in the **Planning** pane.
7. Open **Boards > Sprints**, pick **Sprint 1**, and select **+** on each story card to add one task, such as `Write unit tests`.

## Connect GitHub

1. Go to **Project settings > Boards > GitHub connections** and select **Connect your GitHub account**. Sign in and authorize.
2. Pick the `az401-app` repository and select **Save**. If GitHub asks you to install or approve the **Azure Boards** app for the repository, approve it.
3. Note the ID of the `Show cart total` story (shown on the card), for example `12`.

## Link and close the story from a pull request

1. In GitHub, open `az401-app`, select `README.md` and the pencil icon to edit it.
2. Add a line such as `Checkout shows the cart total.`
3. Select **Commit changes**, choose **Create a new branch for this commit and start a pull request**, name the branch `cart-total` and select **Propose changes**.
4. Set the pull request title to `Show cart total Fixes AB#12` (use your story's ID) and select **Create pull request**.
5. Select **Merge pull request**, then **Confirm merge**.

## Check the story and build a query

1. Open the story in Azure Boards. Its **Development** section lists the GitHub pull request and commit, and its **State** is **Closed**. It can take a minute to update.
2. Go to **Boards > Queries > + New query**. Set the clauses:
   - **Work Item Type** = `User Story`
   - **State** = `Active` (add a row with **Or** and `New` if your stories are still New)
   - **Iteration Path** = `@CurrentIteration`
3. Select **Save query**, name it `Active stories this sprint` and save it under **Shared Queries**.
4. On the query's **Charts** tab select **New chart**, choose **Pie**, group by **State** and save it.

## Build the dashboard

1. Go to **Overview > Dashboards** and open your team's dashboard (or select **New dashboard**, name it `Sprint overview`, and choose your team).
2. Select **Edit > Add a widget** and add:
   - **Query Results**, configured with `Active stories this sprint`
   - **Chart for Work Items**, configured with the same query, chart type **Pie**, grouped by **State**
   - **Cycle Time**, configured for the **Stories** backlog
3. Select **Done editing**. The Cycle Time widget shows the story you closed once Analytics has caught up.

## Check your work

- The `Show cart total` story's **Development** section shows the pull request and commit, and the story is closed by the merge.
- Your dashboard shows the query results, the pie chart and the Cycle Time widget.

## Clean up

Keep the project and the GitHub connection: later labs use them. Nothing here costs money.
