# Lab: Deploy an agent to Amazon Bedrock AgentCore Runtime and follow its sessions, logs and traces

## Goal

Deploy a small Strands agent to **AgentCore Runtime** with the AgentCore CLI, call it in two separate sessions, and read its logs and traces. You see what the platform gives an architect: an isolated runtime per session, a managed memory resource, CloudWatch observability and a CloudFormation stack you can tear down in one command.

## Where and cost

- Your own AWS account: AWS CloudShell and the Amazon Bedrock AgentCore console in us-east-1.
- About 40 minutes.
- Cost: a few cents, normally under US$0.20. AgentCore Runtime charges only for the CPU and memory a session actively uses, AgentCore Memory charges per event stored, and the model calls are a few short prompts. The deploy also creates a CDK bootstrap stack (an S3 bucket and an ECR repository, which cost nothing while nearly empty). Tear everything down at the end.

## Before you start

- Watch the lessons "Amazon Bedrock AgentCore in depth: Runtime, Memory, Gateway, Identity, Policy and Observability" and "Governing AI applications: AgentCore Identity, human approval and AI audit trails".
- Sign in as your admin identity in **us-east-1** and open CloudShell. CloudShell keeps 1 GB in your home folder; this lab uses about half of it, and you delete it at the end.
- The CLI commands below follow the AgentCore CLI documentation (package `@aws/agentcore`). The CLI is young and changes often: if a command or flag differs, run `agentcore --help` or check **Get started with the AgentCore CLI** in the AgentCore Developer Guide.

## Step 1: Install the tools in CloudShell

```bash
node --version
python3 --version
```

You need Node.js 20.12 or later. Install a current one with `nvm` even if CloudShell's version is new enough: `nvm` keeps Node and global npm packages in your home folder, so `npm install -g` works without `sudo` and survives CloudShell restarts:

```bash
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.3/install.sh | bash
source ~/.bashrc && nvm install 22
```

Then install `uv` (the generated Python project uses it, and it fetches a newer Python for you if needed) and the AgentCore CLI:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
source ~/.bashrc
npm install -g @aws/agentcore
agentcore --version
```

The last command prints a version number.

## Step 2: Create the project

```bash
agentcore create --name sapagent --template agent-python-strands
cd sapagent
cat agentcore/agentcore.json
sed -n 1,40p app/agent/main.py
```

`create` scaffolds a Python agent built with the Strands Agents SDK and Amazon Bedrock, adds an AgentCore Memory resource, installs the dependencies and initializes a Git repository. `agentcore.json` lists the project's resources (a runtime named `agent` and a memory); `main.py` is the entrypoint that AgentCore Runtime calls. Look in `app/agent/model/load.py` to see which Bedrock model it uses.

## Step 3: Deploy

```bash
agentcore deploy
```

Answer the prompts. The first deploy takes several minutes: it bootstraps AWS CDK in your account, packages the code as a zip (no container build needed), and creates a CloudFormation stack with the runtime, its endpoint, an execution role, the memory and CloudWatch logging. Then:

```bash
agentcore status
```

The output lists the runtime `agent` as deployed, with its runtime ARN (`arn:aws:bedrock-agentcore:us-east-1:...:runtime/...`).

## Step 4: Invoke it in two sessions

AgentCore Runtime runs each session in its own isolated microVM and keeps it for the session's lifetime. Use one session ID for two turns, then a new one:

```bash
S1=sap-session-one-$(date +%s)-$RANDOM-$RANDOM
S2=sap-session-two-$(date +%s)-$RANDOM-$RANDOM
agentcore invoke --runtime agent --session-id $S1 --payload '{"prompt":"My project code is BLUE-42. Please remember it."}'
agentcore invoke --runtime agent --session-id $S1 --payload '{"prompt":"What is my project code?"}'
agentcore invoke --runtime agent --session-id $S2 --payload '{"prompt":"What is my project code?"}'
```

- In session one, the second call answers `BLUE-42`.
- In session two, the agent most likely does not know the code: a new session is a separate microVM and starts without the first session's conversation. If the template's memory also extracts long-term facts for the same user, a later session can recall them once AgentCore Memory has processed them (this runs in the background and takes a little while). That is the design choice to make: short-term memory per session, long-term memory per user, and never per shared actor across tenants.

Session IDs must be long (at least 33 characters), which is why the commands build them from a timestamp and random numbers. In a real application, the session ID comes from your front end and the user's identity from AgentCore Identity, never from the prompt.

## Step 5: Read logs and traces

```bash
agentcore logs runtime --since 30m
agentcore traces runtime list --since 30m
```

The logs show each request and the agent's model and tool steps. The traces list shows one trace per invocation. In the console, open **Amazon Bedrock AgentCore > Runtime**, choose your runtime and look at its versions and the `DEFAULT` endpoint, then open the **Observability** dashboard (CloudWatch **GenAI Observability**) to see sessions, latency and token use.

If the traces list is empty, CloudWatch **Transaction Search** is not turned on in this account. Turning it on is a one-time setting in **CloudWatch > Application Signals > Transaction search**; you can skip it for this lab.

## Check your work

- `agentcore status` shows the runtime deployed with an ARN.
- The same session remembered `BLUE-42`; the new session started without that conversation.
- You found the invocations in the logs (and in the traces, if Transaction Search is on).

## Clean up

From the `sapagent` folder:

```bash
agentcore remove all --yes
agentcore deploy --yes
cd .. && rm -rf sapagent
uv cache clean
```

`uv cache clean` frees space in your CloudShell home folder, which is limited to 1 GB.

`remove all` empties the project specification, and the follow-up deploy sees the empty state and deletes the project's stack (runtime, endpoint, memory and roles). Check **CloudFormation > Stacks**: the project's stack is gone. The `CDKToolkit` bootstrap stack stays; delete it only if no other CDK project in this account and Region uses it (empty its S3 bucket and ECR repository first). Delete any leftover `/aws/bedrock-agentcore/...` log groups in CloudWatch Logs if you do not want to keep them.

## Troubleshooting

- **`agentcore: command not found` after installing:** open a new CloudShell tab or run `source ~/.bashrc`; with `nvm`, the global npm folder is under `~/.nvm`.
- **An error instead of a version number:** an older Python `agentcore` command from the starter toolkit is on your `PATH`; run `pip uninstall bedrock-agentcore-starter-toolkit` and try again.
- **`No space left on device`:** CloudShell's home folder is full; delete old files, or use **Actions > Delete** to reset the CloudShell home directory, then start again.
- **Deploy fails with permission errors:** your identity needs to create CloudFormation stacks and IAM roles; the admin identity from lab 01-1 can.
- **`AccessDeniedException` from the model:** the model the template chose is not available to your account in us-east-1. Change the model ID in `app/agent/model/load.py` to one listed in **Bedrock > Model catalog**, then run `agentcore deploy` again.
