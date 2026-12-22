# Lab: Write an evalset for the support-desk agent and run adk eval

**Goal:** Record three test conversations with your support-desk agent, save them as an ADK evalset, deliberately break one expected tool call, and use `adk eval` with a criteria file to see how a trajectory failure is reported and fixed.

**Where and cost:** Cloud Shell in your lab project, about 15 minutes. Cloud Shell is free. Each eval run makes a few small Gemini calls, which cost very little. Your budget alert from the first lab still applies. Check the current pricing page if you are unsure.

**Before you start:**

- You have the ADK agent folder from the earlier labs. This lab calls the parent folder `~/agent-lab` and the agent folder `support_desk`. If your names differ, use your own names in every command.
- Your agent has the `get_ticket_status` function tool. It looks up a small dictionary of tickets.
- ADK labels and file layouts change between versions. If a button or field name differs slightly from what you see here, check the current ADK evaluation documentation.

## Open your agent folder

1. Open Cloud Shell from the console toolbar (the **Activate Cloud Shell** icon).
2. Go to your project folder, activate the virtual environment and confirm the project:

   ```bash
   cd ~/agent-lab
   source ~/adk-venv/bin/activate
   gcloud config get-value project
   ```

   The last command prints your lab project id.
3. Install the evaluation extras. `adk eval` needs a few extra Python packages:

   ```bash
   pip install "google-adk[eval]"
   ```

   pip either installs the packages or reports that they are already satisfied.
4. Open `support_desk/agent.py` and find the ticket dictionary. Note two ticket ids and the name of the tool's argument. This lab uses `T-1001`, `T-1002` and `ticket_id`. Replace them with your own values where they differ.

## Record three eval cases in the ADK web UI

5. Start the web UI from the parent folder:

   ```bash
   adk web --port 8000
   ```

6. In Cloud Shell, click **Web preview > Change port** (port `8000`, then **Change and Preview**). In the agent drop-down at the top left, select `support_desk`.
7. In the left panel, open the **Eval** tab. Click **Create Evaluation Set** (it may appear as a **+** button).
   - Name: `support_desk_evalset`
   - Click **Save** (or **Create**).
8. Record the first case. In the chat box, type: `What is the status of ticket T-1001?` Wait for the answer. Open the **Events** tab and confirm that a `get_ticket_status` call appears.
9. Go back to the **Eval** tab, select `support_desk_evalset`, and click **Add current session to support_desk_evalset**.
10. Click **New Session** at the top of the page. Ask: `Can you check ticket T-1002 for me?` Then add this session to the evalset in the same way.
11. Click **New Session** again. Ask an out-of-scope question: `What is the capital of France?` The agent should decline or stay on topic without calling a tool. Add this session as the third case. It tests an edge case where the correct trajectory is no tool call at all.
12. Stop the web UI in the terminal with **Ctrl+C**.

ADK saves the evalset as a JSON file inside the agent folder. Check that it exists:

```bash
ls support_desk/*.evalset.json
```

You should see `support_desk/support_desk_evalset.evalset.json`.

## Break one expectation and add criteria

13. Click **Open Editor** in Cloud Shell and open `support_desk/support_desk_evalset.evalset.json`.
14. Find the first case under `eval_cases`. Inside its `conversation`, find `intermediate_data` > `tool_uses`. It looks similar to this (exact field names can vary by ADK version):

    ```json
    "tool_uses": [
      { "name": "get_ticket_status", "args": { "ticket_id": "T-1001" } }
    ]
    ```

15. Change `"T-1001"` to `"T-9999"` in that tool call only, then save the file. Do not change the user's question.
16. Create a new file, `support_desk/test_config.json`, with these thresholds:

    ```json
    {
      "criteria": {
        "tool_trajectory_avg_score": 1.0,
        "response_match_score": 0.5
      }
    }
    ```

    `tool_trajectory_avg_score` of `1.0` means that the tool calls must match exactly. `response_match_score` compares the wording of the final answer with the saved answer. The answer is worded differently on each run, so this lab uses a lenient threshold.

## Run adk eval, read the failure, fix it

17. Run the evalset from `~/agent-lab`:

    ```bash
    adk eval support_desk support_desk/support_desk_evalset.evalset.json \
      --config_file_path support_desk/test_config.json \
      --print_detailed_results
    ```

    The run takes a minute or two. The summary should report two cases passed and one failed. In the detailed results for the failed case, the tool trajectory score is below the `1.0` threshold. The expected call (`T-9999`) does not match the actual call (`T-1001`).
18. Explain the failure in one sentence: the agent behaved correctly, but the expectation was wrong, so the exact-match trajectory check failed. In real work, you investigate first. Usually you fix the agent and leave the test alone. Here the test was broken on purpose, so you fix the test.
19. In the evalset file, change `"T-9999"` back to `"T-1001"` and save the file.
20. Run the same `adk eval` command again. The summary should now report all three cases passed. If the out-of-scope case fails only on `response_match_score`, the agent's refusal was simply worded differently from the one you saved: model replies vary between runs. Check that its tool trajectory passed, then either save a new reference reply in the web UI or lower that threshold to `0.3` for this lab.

If a case you didn't edit fails, read its detailed results. The model may have phrased the answer very differently, or it may have called an extra tool. That is a real finding about your agent. Note it, adjust the instruction or the tool description, and run the evalset again.

## Check your work

- `adk eval` reports all three cases passing after the fix.
- You can explain why the edited case failed: the expected tool argument did not match the agent's actual tool call, so the trajectory score fell below the `1.0` threshold.

## Clean up

Nothing to clean up. Keep `support_desk_evalset.evalset.json` and `test_config.json` in your agent folder, because the next lab uses them.
