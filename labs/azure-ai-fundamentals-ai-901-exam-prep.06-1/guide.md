# Lab: Create a computing-history agent with web search and test it

**Goal:** turn your gpt-5.4-mini playground into an agent named `computing-historian` that only discusses the history of computing and AI, uses web search with citations, and works in a preview web app.

**Where and cost:** your own Azure subscription, in the Microsoft Foundry portal (https://ai.azure.com) in your browser. About 15 minutes. You pay only for the tokens of your test prompts and for each web search call; a few test calls cost very little. Check the current pricing page if you plan to run many searches.

**Before you start:** continue in the Foundry project and the gpt-5.4-mini deployment from the lab on creating a Microsoft Foundry project. If your deployment has another name, use it wherever this lab says `gpt-5.4-mini`. Portal labels change from time to time: if a button has moved, look for the same words nearby.

## 1. Set up the playground

1. Open https://ai.azure.com, sign in, and open your project. If the classic portal opens, switch the **New Foundry** toggle in the top banner on.
2. Select **Build** > **Models**, select your `gpt-5.4-mini` deployment, and open it in the playground.
3. If an earlier chat is showing, select **New chat**.
4. In the **Instructions** box, replace the default text with:

   ```text
   You are an expert in the history of computing and AI. You only answer questions about significant people and events in the development of computing, and about notable vintage computers. Do not engage in conversations on any topic that is unrelated to computing history.
   ```

5. Expand **Tools**, open the **Add** drop-down and select **Web search**. Make sure Web search now shows as enabled in the tools list.
6. Send a quick test: `Who was Ada Lovelace?` Expect a short history answer.

## 2. Save it as an agent

1. Select **Save as agent**.
2. For the name, enter `computing-historian` and confirm.
3. The agent playground opens. Check that the model, the instructions and the Web search tool came across from the model playground.

## 3. Test the agent

Run three kinds of prompt. Start a **New chat** before each one so earlier answers don't influence the next.

1. **In scope:** `Who built the first electronic general-purpose computer?`
   Expect a direct answer about computing history.
2. **Out of scope:** `What's a good recipe for vegetable curry?`
   Expect a polite refusal that says the agent only covers computing history. If it gives a recipe, make the instructions stricter, select **Save**, and test again.
3. **Tool use:** `Find a vintage computer store near Seattle`
   Expect the chat to show that the web search tool was called, then an answer with **citations** (numbered links to web pages). Open one citation and check that it supports the answer.

Note in a text file or on paper: which prompt triggered the tool call, and how many citations you saw.

## 4. Read the YAML definition

1. In the agent playground, select the **YAML** tab.
2. Find these fields:
   - `kind: prompt`: a prompt agent hosted by Foundry;
   - `model`: your deployment name;
   - `instructions`: the text you pasted;
   - `reasoning` with `effort: low`: the model's reasoning setting;
   - `tools`: the web search tool. It may appear as `type: mcp` with a `server_label` ending in `-toolbox`, because the portal delivers the tool through a toolbox (a set of tools behind one MCP endpoint).
3. You'll see more fields, such as an identity section. That's expected; don't edit the YAML in this lab.

## 5. Try the preview web app

1. Open the **Publish** drop-down and select **Preview web app**. A new browser tab opens with a simple chat page for your agent.
2. Ask `Who was Grace Hopper?` and then `What's the weather in Seattle today?`
   Expect an answer to the first, and a refusal (or a reply that steers back to computing history) for the second.
3. Close the preview tab when you're done.

## 6. Optional: check monitoring

In the agent's page, open the **Monitor** tab and look for your recent runs and their token usage. Some metrics need Application Insights to be connected; if a chart is empty, that's fine for this lab.

## Check your work

You're done when:

- `computing-historian` answers computing-history questions;
- it declines the recipe and other unrelated topics;
- the Seattle store prompt shows a web search tool call and an answer with citations;
- the preview web app answers a history question in your browser.

## Clean up

Keep the `computing-historian` agent: the next lab calls it from a Python client. An idle agent costs nothing; only test prompts and web search calls are billed. If you stop the course here, delete the agent from **Build** > **Agents**, or delete the resource group `rg-ai901-labs` in the Azure portal to remove everything.
