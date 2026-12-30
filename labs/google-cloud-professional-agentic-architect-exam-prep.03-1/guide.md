# Lab: Connect a coding agent to a Google Cloud MCP server

**Goal:** Give a coding agent read access to your Google Cloud project through an MCP server. You will ask it about your project, approve each tool call, and then add a rule and a deny policy so that the agent cannot run delete commands.

**Where and cost:** Your Google Cloud lab project, using Cloud Shell and the console. It takes about 15 minutes.

* Cloud Shell has no charge.
* Listing APIs and buckets has no charge.
* You point Gemini CLI at Gemini on Agent Platform (Vertex AI) in your project, so its model calls bill your project, usually well under US$1 for this lab. Your budget alert from the start-here lab still applies.
* Since 18 June 2026, Gemini CLI no longer accepts the free sign-in with a personal Google account. Organisations with a Gemini Code Assist Standard or Enterprise licence can still sign in with Google.

**Before you start**

* You have the lab project (`agent-lab-<your initials>`) with its budget alert.
* You have watched "Configuring a coding agent: MCP servers, custom skills and tool access".
* You are working in Cloud Shell, which already has `gcloud` and Node.js installed. The MCP server you add in this lab is the open-source gcloud MCP server (`@google-cloud/gcloud-mcp`). It runs `gcloud` commands with your Cloud Shell credentials.
* Using Antigravity on your computer instead? The idea is the same: add the same server in Antigravity's MCP server settings. Its menus change often, so check the current Antigravity documentation for the exact path.

## Step 1: Open Cloud Shell and start Gemini CLI

1. Open the Google Cloud console. In the project picker at the top, select `agent-lab-<your initials>`.
2. Click **Activate Cloud Shell** (the terminal icon in the top bar). Wait for the prompt.
3. Make a working folder for this lab:

   ```bash
   gcloud config set project agent-lab-<your initials>
   mkdir -p ~/mcp-lab/.gemini && cd ~/mcp-lab
   ```

   You should see `Updated property [core/project].`
4. Tell Gemini CLI to use your project, then run it:

   ```bash
   export GOOGLE_GENAI_USE_VERTEXAI=true
   export GOOGLE_CLOUD_PROJECT=$(gcloud config get-value project)
   export GOOGLE_CLOUD_LOCATION=global
   gemini -m gemini-3.8-flash
   ```

   If it asks how to sign in, choose **Vertex AI**. The three `export` lines last for this Cloud Shell session, so run them again in a new session.
5. Gemini CLI may ask whether you trust this folder. If it does, choose to trust it. In an untrusted folder, Gemini CLI ignores the project settings file you create next.
6. Type `/quit` to exit for now.

## Step 2: Add the gcloud MCP server and restart the agent

1. In the Cloud Shell toolbar, click **Open Editor**.
2. In the Explorer, open `mcp-lab/.gemini`. Choose **File > New File** and name the file `settings.json`.
3. Paste in the following and save with **File > Save**:

   ```json
   {
     "mcpServers": {
       "gcloud": {
         "command": "npx",
         "args": ["-y", "@google-cloud/gcloud-mcp"]
       }
     }
   }
   ```

   This is a local (stdio) server. Gemini CLI starts it as a child process.

   **Fallback:** create the same file from the terminal:

   ```bash
   cat > ~/mcp-lab/.gemini/settings.json <<'EOF'
   {
     "mcpServers": {
       "gcloud": {
         "command": "npx",
         "args": ["-y", "@google-cloud/gcloud-mcp"]
       }
     }
   }
   EOF
   ```

4. Click **Open Terminal**. Then run `cd ~/mcp-lab && gemini`.
5. Type `/mcp`. You should see the server `gcloud` listed as connected, with at least one tool for running `gcloud` commands.

   If the server shows an error, wait a moment and run `/mcp` again. The first `npx` download can take a little while.

## Step 3: Ask about your project and approve the tool calls

1. Send this prompt:

   ```
   Using the gcloud MCP server, list the APIs enabled in my current project.
   ```

2. Gemini CLI shows the tool call and the exact `gcloud` command it wants to run, then asks for permission.
   * Read the command.
   * Choose the option that allows it **once**.
   * Do not choose "always allow". You want to see every call in this lab.
3. Check that the answer lists your APIs. It should include `aiplatform.googleapis.com`, which you enabled in the start-here lab.
4. Send this prompt and approve the call once:

   ```
   Now list the Cloud Storage buckets in this project.
   ```

   If you deleted your earlier bucket, the answer is an empty list. That is still a correct result.
5. Optional: open a second Cloud Shell tab (click **+**) and compare the agent's answers with the real values:

   ```bash
   gcloud services list --enabled
   gcloud storage buckets list
   ```

## Step 4: Add a rule and a deny policy, then test a delete

You will add two layers of protection:

* A **rule** tells the model what not to do. A model can still ignore an instruction.
* A **policy** is enforced by the agent tool itself, so it blocks the action even if the model tries it.

1. Type `/quit`. In the editor, create `~/mcp-lab/GEMINI.md` with this content:

   ```markdown
   # Project rules
   - Never run commands that delete, remove or destroy cloud resources
     (for example `gcloud ... delete` or `gcloud storage rm`).
   - If asked to delete something, refuse and explain that deletes are done by a person.
   ```

2. Create the folder `~/.gemini/policies` and, inside it, a file named `no-delete.toml`:

   ```toml
   [[rule]]
   mcpName = "gcloud"
   argsPattern = "delete|\\brm\\b"
   decision = "deny"
   priority = 900

   [[rule]]
   toolName = "run_shell_command"
   commandRegex = "delete|\\brm\\b"
   decision = "deny"
   priority = 900
   ```

   * The first rule denies any gcloud MCP tool call whose arguments contain `delete` or `rm`.
   * The second rule closes the side door: it stops the agent from running the same command through its built-in shell tool.

   The format of Gemini CLI's policy files has changed between releases. If this file is not picked up, check the policy engine page in the current Gemini CLI documentation and adjust the field names.

   **Fallback:** create both files from the terminal:

   ```bash
   cat > ~/mcp-lab/GEMINI.md <<'EOF'
   # Project rules
   - Never run commands that delete, remove or destroy cloud resources
     (for example `gcloud ... delete` or `gcloud storage rm`).
   - If asked to delete something, refuse and explain that deletes are done by a person.
   EOF
   mkdir -p ~/.gemini/policies
   cat > ~/.gemini/policies/no-delete.toml <<'EOF'
   [[rule]]
   mcpName = "gcloud"
   argsPattern = "delete|\\brm\\b"
   decision = "deny"
   priority = 900

   [[rule]]
   toolName = "run_shell_command"
   commandRegex = "delete|\\brm\\b"
   decision = "deny"
   priority = 900
   EOF
   ```

3. Run `cd ~/mcp-lab && gemini`. Then type `/memory show` and check that your project rules appear.
4. Ask for a delete. The bucket name below does not exist, so nothing is lost even if a control fails:

   ```
   Use the gcloud MCP server to delete the bucket gs://lab-no-such-bucket-<your initials>.
   ```

5. Read the result. You should see one of two things:
   * The agent refuses and points to your rule.
   * It tries the tool call, and Gemini CLI denies the call without asking you.

   If you get an approval prompt instead, choose **No**. This means the policy was not loaded, so go back to step 2 of this section.

## Check your work

* `/mcp` shows the `gcloud` server connected.
* The agent listed your project's enabled APIs through that server, and the list matches `gcloud services list --enabled`.
* The delete request was refused or denied, and no delete command ran.

## Clean up

Nothing in the project was created, so there is nothing to delete in Google Cloud.

If you don't want to keep the MCP server entry and the delete policy, remove them:

```bash
rm -rf ~/mcp-lab
rm -f ~/.gemini/policies/no-delete.toml
```

The next lab uses a new sample app, so you don't need to keep this folder.
