# Cost guardrails for AI apps: budgets, limits and alerts

On a Friday evening, a small change ships: when a tool call fails, the agent tries again. Over the weekend a tool is down, and the agent tries again, and again, thousands of times. On Monday the bill is many times the usual week. Nobody did anything strange. There were simply no limits.

Cost guardrails are limits you put in place *before* launch, at the provider and in your own code, so that a bug, a leaked key or a busy bot can't turn into a large bill.

## How the bill is calculated

Model APIs charge by the **token**, a small piece of text (roughly a short word or part of a word). Every call has two counts:

```text
cost of one call = input tokens  x  input price per token
                 + output tokens x  output price per token
```

Three facts follow from this formula:

- **Output tokens usually cost several times more than input tokens.** A verbose answer costs more than a long question.
- **Long conversations resend their history every turn.** Turn 20 of a chat sends turns 1 to 19 again as input.
- **Documents in the prompt are input tokens on every call.** Pasting a 50-page manual into each request multiplies the input.

Prices differ by provider and model and they change, so never hard-code them from memory: **check the provider's current pricing page**.

## How surprise bills happen

| Cause | What it looks like |
|---|---|
| A loop that never stops | An agent retries a failing tool, or a script re-processes the same items |
| A leaked key | Calls you didn't make, often from unknown locations |
| A bot on a public endpoint | Thousands of requests from one client, no login |
| Huge inputs | Whole documents or long histories pasted into every prompt |
| Retries without a cap | Every error triggers more calls at the worst moment |

## Provider-side guardrails

Set these up in the provider's console before you write much code:

- **Separate projects or workspaces per environment** (development, staging, production), so a test script can't spend production money and costs are reported separately.
- **Spend limits or budget alerts** where the provider offers them. Alerts tell you; hard limits stop spending. Check what your provider supports.
- **Keys scoped to one project**, created per environment and per service, so a leaked key has a small blast radius and can be revoked alone.

## App-side guardrails

Provider limits are coarse. Your own code knows who is calling and why:

- **`max_tokens` on every call**, so no single answer can run long.
- **A cap on input size**: reject or trim inputs over a limit, and trim long histories.
- **A per-user and per-day quota**: count tokens per user and refuse politely when the quota is used.
- **A step limit for agents**: a maximum number of tool calls or model calls per task.
- **A kill switch**: one setting that turns the AI feature off, or switches it to a cheaper mode, without a deploy.

## Measure from day one

Log every call with the **model, input tokens, output tokens, latency and an estimated cost**, plus who made the call. The API response tells you the token counts (in the OpenAI-compatible format, the `usage` block). With this log you can answer "what did yesterday cost, and who spent it?" in one query, and you can see a runaway loop within minutes instead of at the end of the month.

## Worked example: cost per request and per user

The TrailMart Copilot answers a support question. Measured averages from the log: 2,000 input tokens (instructions, retrieved help pages, the question) and 300 output tokens.

Use **illustrative** prices, not any provider's real ones: 1 unit of money per million input tokens and 5 units per million output tokens.

```text
input:  2,000 / 1,000,000 x 1 = 0.002
output:   300 / 1,000,000 x 5 = 0.0015
per request                   = 0.0035
```

If an active user asks 10 questions a day, that is 0.035 per user per day, about 1.05 per user per month. Now you can set a quota (for example 20 questions a day), a monthly budget for the expected number of users, and an alert well below it. Notice that the 300 output tokens cost almost as much as the 2,000 input tokens.

Rule of thumb: **estimate cost per request and per active user before launch. If you can't, you are not ready to launch.**

## Try it

1. Make one call to any chat model (local or hosted) and read the `usage` block in the response.
2. Write down the input and output token counts.
3. Look up the model's current input and output prices on the provider's pricing page (or use the illustrative prices above for a local model).
4. Work out the cost per request, then per user per month for 10 requests a day.
5. Decide one quota and one alert threshold you would set. Nothing to clean up.

## Common mistakes

- Setting a budget alert and assuming it stops spending. Many alerts only notify.
- Using one key for every environment and service.
- Forgetting that conversation history and retrieved documents are resent on every turn.
- Logging nothing about tokens until the first large bill arrives.
- Letting an agent loop with no step limit.

## Key terms

- **Token**: the unit models read, write and bill by.
- **`max_tokens`**: a request parameter that caps the length of the answer.
- **Quota**: a limit on usage per user, team or key over a period.
- **Kill switch**: a setting that turns a feature off quickly without a deploy.
- **Budget alert**: a notification when spending passes a threshold.
