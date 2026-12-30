# Lab: Connect the Gemini CLI in Cloud Shell to your project through an MCP server

**Goal:** connect the Gemini CLI to your lab project through the gcloud MCP server, use it to read your project, and practise approving or refusing every tool call yourself.

**Where and cost:** Cloud Shell in your `devops-lab-<your initials>` project, about 12 minutes. Cloud Shell is free, and this lab creates no resources in the project. You point the Gemini CLI at Gemini on Agent Platform (Vertex AI) in your project, so its few model calls are billed there, usually well under US$1. Since 18 June 2026 the CLI no longer accepts the free sign-in with a personal Google account; organisations with a Gemini Code Assist Standard or Enterprise licence can still sign in with Google.

**Before you start:** you need the lab project with `PROJECT_ID` exported and the Terraform configuration in `~/devops-lab/infra` from the Terraform lab.

> **If your account can't use the Gemini CLI:** read through the steps and the expected results below instead. The ideas (which identity runs the tools, and approving each call) are what matter for the exam.

## 1. Start the Gemini CLI

1. In the console, select your lab project and click **Activate Cloud Shell**.
2. Check the CLI is installed:

```bash
gemini --version
```

You should see a version number.

3. Tell the CLI to use your project, then start it from your lab folder, so it can read the Terraform files:

```bash
gcloud services enable aiplatform.googleapis.com
export GOOGLE_GENAI_USE_VERTEXAI=true
export GOOGLE_CLOUD_PROJECT=$PROJECT_ID
export GOOGLE_CLOUD_LOCATION=global
cd ~/devops-lab && gemini -m gemini-3.8-flash
```

4. If asked how to sign in, choose **Vertex AI**. If it reports that it can't find credentials, type `/quit`, run `gcloud auth application-default login`, and start `gemini` again. When you see the input box, type `/quit` and press Enter. The three `export` lines last for this Cloud Shell session; run them again in a new one.

## 2. Add the gcloud MCP server

The gcloud MCP server is a local server: the CLI starts it as a process and it runs `gcloud` as whoever `gcloud` is signed in as. Check its README on GitHub (`googleapis/gcloud-mcp`) for the current command; at the time of writing it is started with `npx -y @google-cloud/gcloud-mcp`.

1. See whether a settings file already exists:

```bash
mkdir -p ~/.gemini && cat ~/.gemini/settings.json
```

2. Open the file in the editor with `cloudshell edit ~/.gemini/settings.json`. If it was empty or missing, paste the following. If it already has settings, add only the `mcpServers` block inside the outer braces, with a comma after the previous entry:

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

3. Save the file (**File > Save**). Don't add `"trust": true`: you want the CLI to ask before every tool call.
4. Back in the terminal, start the CLI again with `cd ~/devops-lab && gemini -m gemini-3.8-flash`, then type `/mcp`. You should see `gcloud` listed as connected, with its tools (one of them runs gcloud commands).

## 3. Read your project, approving only read-only calls

1. Type:

```text
Using the gcloud tools, list the APIs enabled in my current project.
```

2. The CLI shows the tool call it wants to make and the gcloud command, such as `gcloud services list --enabled`. Read it. Because it only reads, choose **Allow once**.
3. The answer lists your enabled services, including Cloud Build, Artifact Registry, Cloud Run and Cloud Deploy.
4. Type:

```text
List the Artifact Registry repositories in us-central1.
```

5. Check that the proposed command is a `list` command, choose **Allow once**, and confirm `devops-repo` is in the answer.
6. Now test a refusal. Type:

```text
Create a Cloud Storage bucket called test-bucket-from-agent.
```

7. When the CLI proposes a `gcloud storage buckets create` command, choose **No** (or press Esc). Nothing is created.

## 4. Explain the Terraform, then review a change without applying it

1. Type:

```text
Explain what infra/main.tf creates and where its state is stored.
```

It reads the file and should describe the `gcs` backend, the `devops-repo` repository and the `ci-builder` service account. Reading a file inside the folder you started from may not ask for approval.

2. Type:

```text
Add a label env = "lab" to the Artifact Registry repository in infra/main.tf. Show me the diff first.
```

3. The CLI shows a diff that adds a `labels` block to the repository resource and asks to write the file. Read the diff, then choose **No**. The file stays as it was. In real work you would accept it, run `terraform plan`, and send it through review and your pipeline.
4. Type `/quit`.

## 5. Note the identity and the approvals

1. Run:

```bash
gcloud config get-value account
```

This is the identity the gcloud MCP server used: your own user account, with all your roles in the project. That is why the approval prompts mattered. In a team setting you would run the tools as a read-only service account through impersonation instead.

2. Write down which calls asked for approval (each gcloud command and the file write) and which you refused (the bucket and the edit).

## Check your work

You are done when:

- The CLI listed your enabled APIs and `devops-repo` through the gcloud MCP server.
- You approved the read-only calls and refused the bucket creation and the file edit yourself.
- `gcloud storage buckets list` shows no `test-bucket-from-agent`, and `grep labels ~/devops-lab/infra/main.tf` finds nothing.
- You can name the identity the MCP server used.

## Clean up

Nothing was created in the project. If you don't want to keep the MCP server, open `~/.gemini/settings.json` and remove the `gcloud` entry from `mcpServers` (or delete the file if it only held that entry):

```bash
rm ~/.gemini/settings.json   # only if the file held nothing else
```

Keep `~/devops-lab` as it is for the next labs.
