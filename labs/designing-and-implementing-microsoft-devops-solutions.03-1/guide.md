# Lab: Write a wiki page with a Mermaid diagram and connect Copilot to Azure DevOps and GitHub through MCP

## Goal

Document a release process in the Azure DevOps wiki with a Mermaid diagram, let GitHub Copilot read Azure Boards and GitHub through MCP servers, and add an `AGENTS.md` file that sets rules for agents.

## Where and cost

- Your own computer (or a GitHub codespace) with Git, Node.js 22 or later and Visual Studio Code with GitHub Copilot, plus your Azure DevOps organization and GitHub account.
- About 30 minutes. Copilot Free is enough; nothing here costs money.

## Before you start

Continue with the `az401-lab` project and `az401-app` repository from the earlier labs. Sign in to GitHub Copilot in VS Code.

## Write the wiki page

1. In `az401-lab`, go to **Overview > Wiki** and select **Create project wiki**.
2. Select **+ New page**, title it `Release process` and paste:

   ```
   ::: mermaid
   graph LR
     A[Plan] --> B[Build]
     B --> C[Deploy]
     C --> D[Operate]
     D -->|feedback| A
   :::
   ```

3. Select **Save**. The page shows a flowchart from Plan to Operate with a feedback arrow.

## Configure the MCP servers

1. Clone the repository and open it in VS Code:

   ```bash
   git clone https://github.com/<your-account>/az401-app.git
   cd az401-app
   code .
   ```

2. Create `.vscode/mcp.json`. If your Azure DevOps organization is connected to Microsoft Entra ID, use the remote Azure DevOps server:

   ```json
   {
     "servers": {
       "github": {
         "type": "http",
         "url": "https://api.githubcopilot.com/mcp/readonly"
       },
       "ado": {
         "type": "http",
         "url": "https://mcp.dev.azure.com/my-org"
       }
     }
   }
   ```

   Otherwise use the local server instead of the `ado` entry above:

   ```json
   "ado": {
     "type": "stdio",
     "command": "npx",
     "args": ["-y", "@azure-devops/mcp", "my-org", "-d", "core", "work", "work-items", "repositories"]
   }
   ```

   Replace `my-org` with your organization name.
3. In `mcp.json`, select **Start** above each server. Sign in when asked: GitHub for the GitHub server, and your Azure DevOps account for the Azure DevOps server. Both show **Running**.

## Ask Copilot for data

1. Open Copilot Chat and switch the mode to **Agent**.
2. Ask: `List the active User Stories in the az401-lab project, and the open pull requests in my az401-app repository.`
3. When Copilot asks to run a tool, read the tool name. Allow only read tools (names such as `list`, `get` or `search`) and deny anything that creates or updates.
4. Check that the answer contains stories from Azure Boards and pull requests from GitHub (none, if all are merged).

## Add AGENTS.md

1. Create a branch: `git switch -c add-agents-md`.
2. Create `AGENTS.md` in the repository root:

   ```markdown
   # Instructions for agents

   - Run the tests with `npm test` before proposing a change.
   - Use two-space indentation and single quotes in JavaScript.
   - Never edit files in `.github/workflows` without a human review.
   - Keep pull requests small and link the work item with `AB#<id>`.
   ```

3. Commit and push, then open a pull request:

   ```bash
   git add AGENTS.md
   git commit -m "Add AGENTS.md with rules for agents"
   git push -u origin add-agents-md
   gh pr create --fill
   ```

   Keep `.vscode/mcp.json` out of the commit if you prefer not to share it.

## Check your work

- The `Release process` wiki page renders the flowchart.
- Copilot's answer included data from both MCP servers.
- Your pull request adds `AGENTS.md`.

## Clean up

Select **Stop** above each server in `mcp.json`. Keep the wiki page and `AGENTS.md` (merge the pull request). Nothing here costs money.
