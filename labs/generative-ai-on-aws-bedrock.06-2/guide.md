# Lab: Deploy a managed agent with the AgentCore harness and the AgentCore CLI

**Goal:** Deploy a Ridgeway Gear help-desk agent to Amazon Bedrock AgentCore as a harness, defined by configuration rather than code. Invoke it from the AgentCore CLI, see what it remembers, and find its trace in Amazon CloudWatch.

**Where and cost:** Your own AWS account, in AWS CloudShell and the AWS console in your browser, Region US East (N. Virginia) us-east-1. About 30 minutes. Short runs cost cents. An idle harness has no hourly charge, but you remove it at the end anyway.

## Before you start

- Continue in CloudShell from the previous lab. This lab doesn't need the Strands environment, so run `deactivate` if it is active.
- The harness uses Nova 2 Lite, so you don't need the Anthropic use-case form. The CLI's default harness model is a Claude model, and you won't invoke it.

## Step 1: Install the AgentCore CLI

1. Check Node.js:

   ```bash
   node --version
   ```

2. If it is older than 20.12, install a newer version with nvm:

   ```bash
   curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.3/install.sh | bash
   source ~/.bashrc
   nvm install 22
   ```

3. Install uv, then the CLI:

   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   source ~/.bashrc
   npm install -g @aws/agentcore
   agentcore --version
   ```

   If `agentcore --version` prints a version number, you are ready. If an older Python package called the AgentCore starter toolkit is installed, uninstall it, because it also provides an `agentcore` command.

## Step 2: Create the project and the harness

1. Create a harness project and move into it:

   ```bash
   cd ~
   agentcore create --name RidgewayDesk
   cd RidgewayDesk
   ```

   This creates a project with a default harness, also called `RidgewayDesk`, which uses the CLI's default Claude model.

2. Add a second harness that uses Nova 2 Lite and your help-desk instructions:

   ```bash
   agentcore add harness --name desk \
     --model-id us.amazon.nova-2-lite-v1:0 \
     --system-prompt "You are the Ridgeway Gear help desk agent. Be friendly and brief, at most 80 words. Remember customer details they share, such as their name and boot size, and use them later. Never invent order details."
   ```

3. Look at the configuration: `cat agentcore/agentcore.json`. Under `harnesses` you should see both `RidgewayDesk` and `desk`. The harness is just this declaration of model, system prompt, tools and memory. AgentCore runs the agent loop, the compute and the memory for you.

## Step 3: Deploy

1. Deploy the project:

   ```bash
   agentcore deploy
   ```

   The first deploy bootstraps AWS CDK in your account and takes a few minutes. Wait for it to finish without errors.

2. Check the result with `agentcore status`. Both harnesses should show as deployed or ready.

## Step 4: Test memory within and across sessions

A session ID must be at least 33 characters, so use a UUID.

1. Start a session as one customer and tell the agent who you are:

   ```bash
   SESSION=$(uuidgen)
   agentcore invoke --harness desk --session-id "$SESSION" --actor-id priya \
     --prompt "Hi, I'm Priya. I wear size 7 boots and I'm planning a winter hike."
   ```

2. Ask what it remembers, in the same session:

   ```bash
   agentcore invoke --harness desk --session-id "$SESSION" --actor-id priya \
     --prompt "Which boot size should you look for when you recommend boots to me?"
   ```

   The agent answers with size 7, because the session keeps the conversation.

3. Start a new session as a different customer:

   ```bash
   agentcore invoke --harness desk --session-id "$(uuidgen)" --actor-id sam \
     --prompt "What is my name and boot size?"
   ```

   The agent doesn't know: the new session and new actor share nothing with Priya's. Harness memory is scoped to the actor, so a new session for `priya` can recall long-term facts about her once memory has stored them, while `sam` never sees them.

If `uuidgen` isn't found, use `SESSION=$(python3 -c 'import uuid; print(uuid.uuid4())')`. If the CLI rejects `--actor-id`, run the same steps without it: the new session still starts with no conversation history.

## Step 5: Find the trace in CloudWatch

1. In the console, open **CloudWatch** in us-east-1.
2. In the left menu, choose **GenAI Observability**, then the **Bedrock AgentCore** tab. If CloudWatch asks you to enable **Transaction Search**, choose **Enable** and run one more invoke; traces take a few minutes to appear.
3. Open the `desk` harness, then one session, then one trace. Find the model call to Nova 2 Lite, its input and output tokens, and the latency of each step.
4. From CloudShell you can also list recent traces with `agentcore traces runtime list` and read logs with `agentcore logs runtime`.

## Check your work

- `agentcore status` shows the deployed `desk` harness.
- The same session remembered Priya's boot size, and Sam's new session did not.
- You found a trace with the model call, token counts and latency in CloudWatch.

## Clean up

In the `~/RidgewayDesk` folder, remove everything the project created, then deploy the now-empty project to delete the cloud resources:

```bash
agentcore remove all --yes
agentcore deploy --yes
```

Open **Amazon Bedrock AgentCore** in the console and check that no harness or runtime is left. Keep the CDK bootstrap stack for now; the final lab tells you when to delete it. Keep the knowledge base for the next sections.
