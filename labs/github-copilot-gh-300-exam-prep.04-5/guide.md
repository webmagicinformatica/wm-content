# Lab: Give agent mode new tools with the GitHub MCP server

**Goal**

You add the GitHub MCP server to Copilot in your Codespace, look at the tools it gives agent mode, and use them to read your repository's issues and open a new issue, approving each tool call. You see how the Model Context Protocol lets an agent act on systems outside the editor, and where you stay in control.

**Where and cost**

- **Environment:** GitHub Codespaces in your browser, on your fork of the sample app, and your fork on github.com.
- **Time:** about 20 minutes.
- **Cost:** a few agent requests from your Copilot allowance and some of your free monthly Codespaces usage. MCP servers work on Copilot Free, and the GitHub MCP server is available to all GitHub users. If your Copilot seat comes from an organization, its "MCP servers in Copilot" policy must be on; otherwise read through the steps.

**Before you start**

Open your sample app Codespace. On your fork on github.com, check **Settings** > **General** > **Features** > **Issues** is ticked (forks often have Issues turned off). You have watched **MCP in one picture** and **Extending agent mode with MCP servers and tools**.

## Add the GitHub MCP server

1. Open the **Extensions** view (`Ctrl+Shift+X`) and type `@mcp github` in the search box. The list shows MCP servers from the gallery. If `@mcp` shows nothing, run **Chat: Open Customizations** from the Command Palette, select **Browse**, and search `@type:mcp github`.
2. Select the **GitHub** MCP server (published by GitHub) and select **Install**.
3. When VS Code asks whether you trust the server and want to start it, read the prompt, then confirm. If it asks you to sign in to GitHub for the server, allow it with your account.
4. Open the Command Palette (`Ctrl+Shift+P`), run **MCP: List Servers**, and select the GitHub server. It shows a status such as **Running**; from its menu you can show output, stop or restart the server.

## Look at the tools

5. Open the chat view (`Ctrl+Alt+I`), select **New Chat**, and set the agent picker (mode picker in older builds) to **Agent**.
6. Select **Configure Tools** (the tools symbol in the chat box) if it's shown. If not, run **Chat: Open Customizations** from the Command Palette and open **Tools**. Expand the GitHub MCP server entry. Each tool, such as listing issues, reading a file or creating an issue, has a checkbox. The agent can call only the tools that are ticked.
7. Untick the tools you don't need for this lab, if you like, and close the picker. Fewer tools means less for the model to choose from and less that can go wrong.

## Use the tools, with approval

8. In the chat, ask:

   ```text
   Using the GitHub tools, list the open issues in my repository <your-username>/<your-fork-name>. If there are none, say so.
   ```

   Replace the two placeholders with your fork, for example `octo-learner/todo-api`.
9. The agent asks to run a tool, such as `list_issues`, and shows its input. Read the input (the owner and repository should be yours), then select **Allow Once** (older builds: **Allow** or **Continue**). Don't choose **Always Allow**. If no approval appears, check the permissions picker in the chat box is on **Manual permissions** (or **Default permissions**). It lists the issues, or says there are none.
10. Ask it to make a change:

    ```text
    Create an issue in <your-username>/<your-fork-name> titled "Add a due-date filter to GET /todos" with a two-sentence description and the label enhancement if it exists.
    ```

11. When it asks to run `issue_write` (older versions: `create_issue`), read the title and body it will send, then select **Allow Once**. Open the **Issues** tab of your fork on github.com: the new issue is there, created with your account.
12. Notice what just happened: text you typed in the editor turned into an action on github.com, done with your permissions. An MCP tool can do anything the permissions you granted at sign-in allow, which can be most of what your account can do. That's why you read each tool call, keep the tool list short, and never allow tools to run without asking on content you don't trust (as in **Lab: Catch a hallucination, an insecure suggestion and a prompt injection before they reach your code**).

## The same idea in the terminal

13. GitHub Copilot CLI (the `copilot` command) has the GitHub MCP server built in, and asks you to approve tools in the same way. It needs a Copilot plan that includes it; you don't need to install it for this lab.

**Check your work**

You are done when all of these are true:

- **MCP: List Servers** shows the GitHub server.
- You saw the server's tools in the tools list (**Configure Tools** or **Chat: Open Customizations** > **Tools**).
- Your fork has the issue "Add a due-date filter to GET /todos", created after you approved the tool call.

**Clean up**

1. On github.com, open the issue and select **Close issue** (or keep it to practise with the coding agent later).
2. In the Codespace, run **MCP: List Servers**, select the GitHub server and stop it. A stopped server can start again on a later request, so to remove it, run **Chat: Open Customizations** > **MCP Servers**, open the `...` menu on GitHub and choose **Disable** or **Uninstall** (older builds: Extensions view > **MCP Servers - Installed**).
3. Stop the Codespace: **Code** > **Codespaces** > the `...` menu > **Stop codespace**.

**Troubleshooting**

- **`@mcp github` shows nothing.** Run **Chat: Open Customizations**, select **Browse** and search `@type:mcp github`. If that shows nothing either, an organization policy hides MCP servers: read the steps without doing them.
- **The tool call fails with a 404 or "not found".** The owner or repository name is wrong, or Issues are off on your fork (see **Before you start**).
- **The server shows an error.** Run **MCP: List Servers** > **Show Output** to read it, then **Restart Server**. Sign-in problems usually clear after you sign out of GitHub in the **Accounts** menu and sign in again.
