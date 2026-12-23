# Lab: Deploy a managed agent with the AgentCore harness and the AgentCore CLI

**Goal:** Deploy a Ridgeway Gear help-desk agent to Amazon Bedrock AgentCore as a harness, defined by configuration rather than code. Invoke it from the AgentCore CLI, see what it remembers, and find its trace in Amazon CloudWatch.

**Where and cost:** Your own AWS account, in AWS CloudShell and the AWS console in your browser, Region US East (N. Virginia) us-east-1. About 30 minutes. Short runs cost cents. An idle harness has no hourly charge, but you remove it at the end anyway.

## Before you start

- Continue in CloudShell from the previous lab. This lab doesn't need the Strands environment, so run `deactivate` if it is active.
- The harness uses Nova 2 Lite, so you don't need the Anthropic first-time-use form. The CLI's default harness model is a Claude model, so you set the model explicitly.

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

1. Create an empty project and move into it:

   ```bash
   cd ~
   agentcore create --name RidgewayDesk --template empty
   cd RidgewayDesk
   ```

2. Add a harness that uses Nova 2 Lite and your help-desk instructions. The `--model` flag takes a small JSON object:

   ```bash
   agentcore add harness --name desk \
     --model '{"bedrockModelConfig":{"modelId":"us.amazon.nova-2-lite-v1:0"}}' \
     --system-prompt "You are the Ridgeway Gear help desk agent. Be friendly and brief, at most 80 words. Remember customer details they share, such as their name and boot size, and use them later. Never invent order details."
   ```

3. Look at the configuration: `cat app/desk/harness.yaml app/desk/system-prompt.md`. You should see the Nova 2 Lite model ID, a `memory` section with `managedMemoryConfiguration` (new harnesses get managed AgentCore Memory by default) and your instructions. `agentcore/agentcore.json` registers the harness. The harness is just this declaration of model, system prompt, tools and memory. AgentCore runs the agent loop, the compute and the memory for you.

## Step 3: Deploy

1. Deploy the project:

   ```bash
   agentcore deploy
   ```

   The first deploy bootstraps AWS CDK in your account and takes a few minutes. Wait for it to finish without errors.

2. Check the result with `agentcore status`. The `desk` harness should show as deployed or ready.

   If the first invoke in the next step says the model isn't available, check the model ID against the Nova 2 Lite model card in the Bedrock console, fix it in `app/desk/harness.yaml` and run `agentcore deploy` again.

## Step 4: Test memory within and across sessions

A session ID must be at least 33 characters, so use a UUID.

1. Start a session and tell the agent who you are:

   ```bash
   SESSION=$(uuidgen)
   agentcore invoke --harness desk --session-id "$SESSION" \
     --prompt "Hi, I'm Priya. I wear size 7 boots and I'm planning a winter hike."
   ```

2. Ask what it remembers, in the same session:

   ```bash
   agentcore invoke --harness desk --session-id "$SESSION" \
     --prompt "Which boot size should you look for when you recommend boots to me?"
   ```

   The agent answers with size 7, because the session keeps the conversation.

3. Straight away, start a new session and ask again:

   ```bash
   agentcore invoke --harness desk --session-id "$(uuidgen)" \
     --prompt "What is my name and boot size?"
   ```

   The new session starts with no conversation history, so the agent can't answer from the conversation. That is short-term memory: it belongs to one session.

4. Wait about five minutes and run the command in step 3 once more, with another new session ID. The agent may now know Priya's name and boot size. In the background, managed memory extracts long-term facts and preferences from conversations and brings them back in later sessions for the same **actor**. Your CLI calls don't pass an actor ID, so if the agent recalls Priya now, it is because these calls share one actor's long-term memory. A real application passes a different `actorId` for each customer when it calls the InvokeHarness API, so one customer's facts never reach another.

If `uuidgen` isn't found, use `SESSION=$(python3 -c 'import uuid; print(uuid.uuid4())')`.

## Step 5: Find the trace in CloudWatch

1. In the console, open **CloudWatch** in us-east-1.
2. In the left menu, choose **GenAI Observability**, then the **Bedrock AgentCore** tab. If CloudWatch asks you to enable **Transaction Search**, choose **Enable** and run one more invoke; traces take a few minutes to appear.
3. Open the `desk` harness, then one session, then one trace. Find the model call to Nova 2 Lite, its input and output tokens, and the latency of each step.
4. From CloudShell you can also list recent traces with `agentcore traces harness list --name desk` and search logs with `agentcore logs harness --name desk --since 30m`.

## Check your work

- `agentcore status` shows the deployed `desk` harness.
- The same session remembered Priya's boot size, and a new session started with no conversation history.
- You found a trace with the model call, token counts and latency in CloudWatch.

## Clean up

In the `~/RidgewayDesk` folder, remove everything the project created, then deploy the now-empty project to delete the cloud resources:

```bash
agentcore remove all --yes
agentcore deploy --yes
```

Open **Amazon Bedrock AgentCore** in the console and check that no harness or runtime is left. Deleting the harness also deletes its managed memory. Keep the CDK bootstrap stack for now; the final lab tells you when to delete it. Keep the knowledge base for the next sections.
