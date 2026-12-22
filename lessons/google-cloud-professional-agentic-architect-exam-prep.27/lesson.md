# Evaluating with ADK: evalsets, trajectories and criteria

You change one sentence in your support-desk agent's instruction. The replies still sound polite. But does the agent still look up the ticket before it answers, or has it started to guess? Checking that by hand after every change does not scale. The Agent Development Kit (ADK) can replay saved conversations against your agent and score them for you.

## What an evalset is

The basic unit of an ADK evaluation is the **eval case**. An eval case is one saved conversation with the agent. It can have one turn or several. For each turn it stores:

- the user's message
- the tool calls the agent should make, with their arguments, in order. This is the **trajectory**: the path the agent takes to reach its answer.
- a reference final answer

An **evalset** is a file that groups many eval cases. By convention its name ends in `.evalset.json`.

Each case starts from a fresh session, so one case cannot leak state into the next. A case can also set the starting session state.

## How an eval run works

1. ADK loads your agent module: the folder whose `agent.py` defines `root_agent`.
2. For each case, it starts a new session and sends the user turns.
3. It records the real tool calls and the final answer.
4. It compares them with the expected values and gives each criterion a score from 0 to 1.
5. A case passes only if every score meets its threshold.

Model output varies from run to run. You can run each case more than once and look at the results together.

## Creating eval cases

| Way | How | Good for |
|---|---|---|
| ADK web UI | Chat with the agent in `adk web`, open the **Eval** tab, create an evalset and add the current session | Real conversations, captured quickly |
| By hand | Write the JSON yourself | Edge cases you cannot easily reproduce in a chat, or cases built from your golden data |

After you save a case from the web UI, edit it so it holds what the agent **should** do, not just what it happened to do. UI labels can change between releases, so check the current ADK documentation.

Files saved from the web UI also hold ids, timestamps and the starting session state. The exact format can change between releases, so compare any hand-written file with one that your version of ADK saves.

## Criteria and thresholds

You tell ADK how strict to be in a small file called `test_config.json`:

```json
{
  "criteria": {
    "tool_trajectory_avg_score": 1.0,
    "response_match_score": 0.8
  }
}
```

- `tool_trajectory_avg_score` compares the real tool calls with the expected ones. By default they must match exactly: the same tools, the same arguments, in the same order. The score is averaged over the turns, so `1.0` means every turn matched.
- `response_match_score` measures how many words the final answer shares with the reference, using a metric called ROUGE-1. It runs from 0 to 1.
- If you give no file, ADK uses `1.0` for the trajectory and `0.8` for the response.

Keep the trajectory strict for tools that act, and keep the response threshold lower, because a correct answer can be worded in many ways. Newer releases add more criteria, such as model-judged response checks and relaxed trajectory matching. Check the current documentation for the list.

## Worked example

The support-desk agent has a `get_ticket_status` tool. The project looks like this:

```text
support_agent/
  __init__.py
  agent.py
  ticket_checks.evalset.json
  test_config.json
tests/
  test_support_eval.py
```

Here is an evalset with one case:

```json
{
  "eval_set_id": "ticket_checks",
  "name": "ticket_checks",
  "eval_cases": [
    {
      "eval_id": "status_t1002",
      "conversation": [
        {
          "invocation_id": "inv-1",
          "user_content": {
            "role": "user",
            "parts": [{"text": "What is the status of T-1002?"}]
          },
          "intermediate_data": {
            "tool_uses": [
              {"name": "get_ticket_status", "args": {"ticket_id": "T-1002"}}
            ],
            "intermediate_responses": []
          },
          "final_response": {
            "role": "model",
            "parts": [{"text": "Ticket T-1002 is waiting for parts."}]
          }
        }
      ],
      "session_input": {"app_name": "support_agent", "user_id": "test_user", "state": {}}
    }
  ]
}
```

Run it from the folder that contains `support_agent`:

```bash
adk eval support_agent \
  support_agent/ticket_checks.evalset.json \
  --config_file_path=support_agent/test_config.json \
  --print_detailed_results
```

The output gives a summary of passed and failed cases. With `--print_detailed_results` you also see each turn, with the expected and actual tool calls side by side and the scores.

For continuous integration, wrap the same evalset in a pytest test that calls the agent evaluator. Then a failing case fails the build like any other test. Install `pytest` and `pytest-asyncio` first. ADK looks for `test_config.json` in the same folder as the evalset, and `num_runs` runs each case more than once.

```python
import pytest
from google.adk.evaluation.agent_evaluator import AgentEvaluator


@pytest.mark.asyncio
async def test_ticket_checks():
    await AgentEvaluator.evaluate(
        agent_module="support_agent",
        eval_dataset_file_path_or_dir="support_agent/ticket_checks.evalset.json",
        num_runs=2,
    )
```

```bash
pytest tests/test_support_eval.py
```

### Reading a failing case

Suppose the status case fails. Its trajectory score is `0.0`, below its threshold of `1.0`. The detailed results show why: the case expected a call to `get_ticket_status` with `T-1002`, but the agent made no tool call at all. Instead it guessed and said the ticket was being processed. That answer sounds fine, which is exactly why a human reviewer might miss it.

So you fix the agent, not the test. Add a rule to the agent's instruction: always call `get_ticket_status` before you answer a question about a ticket, and never guess a status. Rerun `adk eval`, and the case passes.

The case is your specification. Change an expected value only when it is truly wrong, for example when a product rule changed, and review that change like code. Lowering a threshold just to get a pass hides the regressions the evalset exists to catch.

## Try it

1. Open Cloud Shell in your lab project. Go to the folder that contains your `support_agent` agent and activate its Python virtual environment.
2. Run `adk web`, open the web preview on port 8000, select `support_agent` and ask: "What is the status of T-1002?"
3. Open the **Eval** tab, create an evalset named `ticket_checks` and add the current session to it. ADK saves it in the agent folder as a `.evalset.json` file.
4. Create `support_agent/test_config.json` with the criteria shown above.
5. Stop `adk web` with Ctrl+C and run the `adk eval` command from the worked example. The summary should show the case passing.
6. Change the expected `ticket_id` in the evalset to `T-9999`, run it again and read the failure. Then restore `T-1002`.
7. Clean up: stop any running `adk web` process. Nothing was created in the project. Each run calls the model, which uses a small amount of billing; check the current pricing page.

## Exam tips

- Trajectory evaluation checks tool names, arguments and order. Response evaluation checks the final answer against a reference. A right answer with a low trajectory score means the agent took the wrong path.
- Keep trajectory thresholds strict for tools that act; keep response thresholds lower because wording varies.
- `adk eval` suits ad hoc runs; a pytest test with the agent evaluator suits CI.
- When a case fails, fix the agent. Change the expectation only when the specification itself was wrong.
- ADK evalsets are the development-time check. For model-based metrics and scoring at scale, look to the Gen AI evaluation service.

## Key terms

- **Eval case**: one saved conversation with the expected tool calls and a reference answer for each turn.
- **Evalset**: a file of eval cases, named `*.evalset.json`.
- **Trajectory**: the ordered tool calls, with arguments, that an agent makes to reach an answer.
- **Criterion**: one way of scoring a case, such as `tool_trajectory_avg_score` or `response_match_score`.
- **Threshold**: the minimum score a criterion needs for the case to pass.
- **ROUGE-1**: a metric based on the words two texts share.
