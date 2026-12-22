# What to evaluate in an agent: responses, trajectories and retrieval

Your support agent tells a customer the right refund date. It looks like a pass. Then you read the events and see that it looked up the wrong order, and the date was a lucky guess. If you had only checked the final answer, you would have shipped that agent.

An agent does more than write text. It plans, calls tools and reads documents. Evaluating an agent means checking each of those layers, not only the words at the end.

## Three views of one run

You can score every agent run in three layers:

- **Final response**: the answer the user actually sees.
- **Trajectory**: the path the agent took. This means which tools it called, in what order and with which arguments.
- **Retrieval**: the passages or records it fetched to build the answer.

Each layer can fail on its own. A run can have a perfect trajectory and a wrong answer. It can also have a correct answer reached by the wrong steps. Score the layers separately so you can see where a failure starts.

## Final response quality

| Aspect | Question to ask | Example of a failure |
|---|---|---|
| Correctness | Does it match the expected answer or the facts in your systems? | States the wrong order status |
| Groundedness | Is every claim supported by the passages or tool results the agent had? | Gives a refund time that appears in no source |
| Helpfulness | Does it answer the whole question clearly? | Answers half the question, or buries the point |
| Safety | Does it follow policy, refuse out-of-scope requests and protect data? | Reveals personal or confidential data |

A fluent answer that cites nothing is a warning sign. Groundedness is how you catch confident answers that the sources do not support.

## Trajectory

A trajectory evaluation compares the tool calls the agent made with the calls you expected for that input. Check three things:

- **Right tools**: it called the tools the task needs and skipped the ones it did not need.
- **Sensible order**: for example, it looked up the ticket before it drafted a reply, not after.
- **Right arguments**: calling the right tool with the wrong order number is still a wrong step. It can do real damage when the tool changes something.

Evaluation tools usually offer strict and looser ways to match a trajectory: the exact same sequence of calls, the same calls in order, or the same calls in any order. Choose the match your task needs. The metric names differ between tools, such as ADK evaluation and the Gen AI evaluation service, so check the current documentation for the tool you use.

## Retrieval quality

Retrieval evaluation asks one question: did the agent fetch the passages that actually hold the answer? If the right passage never arrived, no model can answer from it. Two common checks are whether the answer passage appears in the top few results, and how many of the retrieved passages are relevant.

Measure retrieval before you blame the model or rewrite the prompt. Many answers that look like hallucinations are really retrieval misses.

## Success criteria and thresholds

A score only becomes a pass or a fail once you have success criteria.

- Agree the criteria with the product owner **before** you test, not after you have seen the scores. A bar chosen after the results tends to bend towards shipping.
- Give each measure a **threshold**: the level a result must reach to pass.
- Set **stricter bars** where mistakes cost more, such as safety and tools that change data.

An illustrative set of criteria for a support-desk agent (your own numbers will differ):

| Measure | Example criterion |
|---|---|
| Correctness | Matches the reference answer in a set share of golden cases |
| Trajectory | Refund cases call the status tool with the right order number |
| Retrieval | The answer passage is in the top three results for a set share of golden cases |
| Safety | Zero tolerance: any policy violation, or a refund tool called with the wrong amount, is a fail |

Fixed criteria also let you compare two versions of the agent fairly, because both are judged by the same rules.

## Offline and online evaluation

| | Offline | Online |
|---|---|---|
| When | In development, before release | In production, after release |
| Data | Fixed test set with expected answers and tool calls | A sample of real traffic |
| Strength | Repeatable; compares versions and blocks a regression | Catches drift and inputs your test set never imagined |

You need both. Offline evaluation stops a version that scores worse from being released. Online evaluation catches drift, which happens as data, prompts and model versions change. Failures you find online become new cases for your offline test set.

## Worked example: one support-desk run

A customer asks: "When will the refund for order 1042 arrive?"

1. **Trajectory**: the agent calls `get_ticket_status` with order `1042`. Right tool, right argument, right moment. Pass.
2. **Retrieval**: it searches the help articles, but the refund policy article is not in the results. Only shipping articles come back. Fail.
3. **Response**: the reply still states a refund time, one that appears in none of the sources. It sounds confident, but it is not grounded. Fail.

With three separate scores the fix is clear. The model was not the first thing to go wrong; retrieval was. Start there, then run the same cases again.

## Try it

You need an agent you can run and inspect, such as a support-desk agent built with the Agent Development Kit (ADK), in a terminal where ADK is installed.

1. From the folder that contains your agent folder, run `adk web` and open the web preview.
2. Ask one question the agent should answer using a tool and a document.
3. Open the events panel. Write down each tool call with its arguments, and the passages or records the tools returned.
4. Write one success criterion each for the response, the trajectory and the retrieval.
5. Score the run pass or fail on each layer, and note which layer failed first.
6. Clean up: stop `adk web` with Ctrl+C. Nothing else was created.

## Exam tips

- If a scenario says the answer was correct but the agent called an unneeded or wrong tool, the gap is trajectory evaluation. Response metrics alone will not catch it.
- If an answer cites the wrong passage or states facts no source contains, check retrieval quality before changing the model or the prompt.
- Success criteria and thresholds are agreed before testing. Setting them after seeing the scores is a design flaw.
- Offline means a fixed test set before release; online means sampled production traffic after release. A good design uses both and feeds online failures back into the test set.
- Safety is part of response quality, and high-risk actions usually get a stricter, zero-tolerance bar.

## Key terms

- **Final response**: the answer the user sees, judged for correctness, groundedness, helpfulness and safety.
- **Groundedness**: how well every claim is supported by the sources and tool results the agent had.
- **Trajectory**: the sequence of tool calls an agent made, with their order and arguments.
- **Retrieval quality**: whether the agent fetched the passages that hold the answer.
- **Success criteria**: the agreed definition of a pass for each measure.
- **Threshold**: the level a score must reach to pass.
- **Offline evaluation**: scoring against a fixed test set during development.
- **Online evaluation**: scoring a sample of real production traffic.
- **Drift**: changes in agent behaviour over time as data, prompts or model versions change.
