# Pinning model versions and surviving deprecations

A feature calls a model by a short alias. One morning the answers change style, a JSON field goes missing, and your code didn't change. The alias now points to a newer model. Models are dependencies, and like any dependency they need pinning, upgrade plans and an inventory.

## Aliases versus pinned versions

Many providers offer aliases that always point to the newest model in a family (names such as "latest"), alongside dated or exact versions that stay fixed.

| Alias | Pinned version |
|---|---|
| Moves to new models over time | Stays the same until retired |
| Changes behaviour under you | You change it on purpose |
| Fine for experiments | Right for production |

In production, pin a dated or exact version and change it through the same process as any release. Naming schemes differ between providers; check each provider's model documentation for which names are fixed.

## Deprecations and retirements

Providers retire models on published schedules. After the retirement date, calls fail.

- **Track notices**: follow each provider's deprecation announcements and put dates in the team calendar.
- **Keep the model name in config**, not scattered through code.
- **Budget time to migrate**: the testing takes far longer than editing one line.

## A model upgrade is a release

1. **Run the eval set** on the old and new model side by side.
2. **Compare** quality (per test tag), latency (TTFT and total), cost per request and **output format**. A better model that breaks your parser is not ready.
3. **Canary**: send a small share of real traffic to the new model and watch the same numbers.
4. **Roll out** fully, and keep the old version available for quick rollback until the retirement date.

## Parameters are part of the version

The model name is not the whole story. These change behaviour too:

- temperature and other sampling settings;
- max tokens;
- the system prompt and prompt version;
- tool definitions;
- response format (for example a JSON schema).

Keep them together in one versioned file. The lab's `config/models.yaml` pins settings per prompt version:

```yaml
answer_v2:
  model: qwen2.5:1.5b
  fallback_model: qwen2.5:0.5b
  temperature: 0.2
  max_tokens: 400
```

Any change to this file is a new version and goes through evals and review.

## Pinning self-hosted models

- **Model revision**: repositories on Hugging Face can be updated. Pin the exact commit. With vLLM, for example: `vllm serve Qwen/Qwen2.5-1.5B-Instruct --revision <commit-sha>`, using the commit id from the model's history page.
- **Inference server image**: pin by digest (`image@sha256:...`), not a floating tag such as `latest`, so a node restart can't quietly upgrade the server.
- **Ollama tags** can also be updated upstream; record the model digest shown by `ollama list` and re-check it after pulling.

## Keep a model inventory

| Feature | Model and version | Owner | Deprecation date |
|---|---|---|---|
| Helpdesk answers | `qwen2.5:1.5b` | Support platform team | none announced |
| Ticket triage | `qwen2.5:0.5b` | Support platform team | none announced |

When a retirement notice arrives, the inventory shows in minutes which features are affected and who acts. It also helps with governance and audits.

## Worked example

A provider announces that a model used by two features retires in four months.

1. The inventory shows the helpdesk and a summariser use it; owners are notified.
2. The team picks the suggested replacement and runs both eval sets on old and new.
3. Results: quality equal or better, latency slightly better, one output format difference in the summariser. They fix the parser and re-run.
4. They canary the helpdesk at a small share of traffic for a week, then roll out; the summariser follows.
5. The config change, eval results and approvals are linked in the pull request, and the inventory is updated.

## Try it

1. In the lab repository, find every place the model name appears. Move them into one config value.
2. Run `docker exec ollama ollama list` and record the ID shown for each model in a `docs/models.md` inventory, with owner and purpose.
3. Write a five-step upgrade checklist for your team, using the steps above.
4. Nothing to clean up.

## Common mistakes

- Using an alias in production and discovering changes from user complaints.
- Learning about a retirement when calls start failing.
- Changing temperature or max tokens without running evals, because "it's not the model".
- Floating image tags for inference servers.

## Key terms

- **Alias**: a model name that moves to newer models.
- **Pinned version**: an exact, dated or immutable model identifier.
- **Deprecation / retirement**: the provider's notice that a model will stop working, and the date it does.
- **Canary**: a small share of traffic sent to a new version first.
- **Image digest**: an immutable content hash for a container image.
