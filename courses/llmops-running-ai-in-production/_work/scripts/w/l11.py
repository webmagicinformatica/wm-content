from h import *
L = Lesson("11", "llmops-pinning-model-versions", "Change models on purpose, never by surprise")
L.l("t1","title","Your feature calls a model by a short alias. One morning the answers change style, a JSON field goes missing, and your code didn't change at all.")
L.l("t2","title","The alias now points to a newer model. Here is how to pin exact versions, plan for retirements, and upgrade models with evidence instead of surprises.")
L.l("a1","alias","Many providers offer aliases, names such as latest, that always point to their newest model in a family.")
L.l("a2","alias","That is convenient for experiments. But an alias can move to a new model under you, and the new model may answer differently, format output differently, or cost a different amount.")
L.l("a3","alias","In production, pin a dated or exact version, and change it on purpose, through the same process as any other release.")
L.l("d1","deprecate","Pinning brings a second duty. Providers retire models on published schedules, and after the retirement date, calls to that model fail.")
L.l("d2","deprecate","So track deprecation notices from every provider you use. Follow their announcements, and put the dates in your team's calendar.")
L.l("d3","deprecate","Keep the model name in configuration, not scattered through code, so the switch is a one-line change. And budget real time to migrate, because the testing takes longer than the edit.")
L.l("u1","upgrade","Treat a model upgrade as a release. First, run your eval set on the old and the new model, side by side.")
L.l("u2","upgrade","Compare quality, latency, cost per request and output format. A better model that breaks your JSON parser is not an upgrade yet.")
L.l("u3","upgrade","Then canary it: send a small share of real traffic to the new model and watch the same numbers. Only then roll it out to everyone.")
L.l("u4","upgrade","And keep the old version available for a quick rollback, at least until its retirement date.")
L.l("c1","config","Remember that the model name is not the whole version. Parameters are part of it too: temperature, max tokens, the system prompt, the tools and the response format.")
L.l("c2","config","So keep them together in one versioned config file. Here, each prompt version pins its primary model and fallback model.")
L.l("c3","config","And it pins the temperature and the maximum number of output tokens. Change any line, and it is a new version that goes through evals.")
L.l("s1","selfhosted","Self-hosted models need pinning too. Model repositories on Hugging Face can change, so pin the exact revision, a commit, not just the model name.")
L.l("s1b","selfhosted","The same goes for local tools. Ollama tags can be updated upstream, so record the model ID that Ollama lists, and check it again after every pull.")
L.l("s2","selfhosted","Pin the inference server's container image by its digest, not by a floating tag such as latest. Otherwise a restart can quietly upgrade your server.")
L.l("i1","inventory","Finally, keep a model inventory. For each feature, list the model and its exact version, the owner, and any deprecation date.")
L.l("i2","inventory","When a retirement notice arrives, the inventory tells you in minutes which features are affected and who has to act.")
L.l("i3","inventory","Here is how it plays out. A retirement notice names a model that two features use. The inventory points to the helpdesk and a summariser, and their owners get the task.")
L.l("i4","inventory","They run both eval sets on the replacement. Quality holds, but the summariser's output format differs slightly, so they fix the parser and run the evals again.")
L.l("i5","inventory","Then they canary the helpdesk for a week, roll it out, and update the inventory. Months before the deadline, the migration is done.")
L.l("q1","quiz","Quick question. A provider announces that a model you use retires in four months. What is the best first step?")
L.l("q2","quiz","Check your model inventory for affected features, then run your evals on the replacement and plan a canary well before the date.")
L.l("r1","recap","So, pin exact or dated versions in production, because aliases can move under you.")
L.l("r2","recap","Track retirements, keep model names in config, and treat every upgrade as a release with evals and a canary.")
L.l("r3","recap","Parameters are part of the version, self-hosted models need pinned revisions and image digests, and an inventory shows who is affected.")
L.l("o9","outro","Next, we'll look at structured output and tool schemas as contracts.")

L.s("title","title","Pinning model versions and surviving deprecations",["Change models on purpose, never by surprise"])
L.s("alias","compare","Alias vs pinned version",["Alias | Pinned version","Moves to new models | Stays the same","Changes under you | You change it on purpose","Fine for experiments | Right for production"],
    [("a1","newest"),("a2","under"),("a3","production")])
L.s("deprecate","bullets","Surviving retirements",["Providers **retire models** on schedules","Track **deprecation notices**","Model name in **config**","Budget time to **migrate**"],
    [("d1","retire"),("d2","deprecation"),("d3","configuration"),("d3","migrate")])
L.s("upgrade","diagram","An upgrade is a release",["Evals: old vs new -> Compare: quality, latency, cost, format","Compare -> Canary -> Full rollout"],
    [("u1","eval"),("u3","canary")])
L.s("config","code","config/models.yaml",["Parameters are **part of the version**","Any change goes through **evals**"],
    code="answer_v2:\n  model: qwen2.5:1.5b\n  fallback_model: qwen2.5:0.5b\n\n  temperature: 0.2\n  max_tokens: 400",
    language="yaml", cues=[("c2","primary"),("c3","temperature")])
L.s("selfhosted","bullets","Pinning self-hosted models",["Pin the **model revision** (a commit)","Pin the **image digest**, not a tag"],
    [("s1","revision"),("s2","digest")])
L.s("inventory","bullets","A model inventory",["**Feature** and model version","**Owner** and **deprecation date**","Shows **who is affected**"],
    [("i1","feature"),("i1","owner"),("i2","affected")])
L.s("quiz","quiz","A model you use retires in four months. Best first step?",["Wait for the retirement date and then switch","Check the inventory, run evals on the replacement","Switch to the provider's latest alias today","Ask users to report any changes they notice"],[("q2","inventory")],answer="B")
L.s("recap","recap","Quick recap",["**Pin** exact versions; aliases move","Upgrades are **releases**: evals and canary","Parameters, revisions and **digests** count too"],
    [("r1","pin"),("r2","upgrade"),("r3","parameters")])
L.s("outro","outro","Thanks for learning with us",["Next: structured output and tool schemas"])

NOTES = r"""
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
"""
L.save(NOTES, "Aliases can move to a new model under you, and providers retire models on published schedules. This lesson shows how to pin exact model versions and parameters, treat a model upgrade as a release with evals and a canary, pin self-hosted model revisions and image digests, and keep a model inventory.",
 ["LLMOps","ModelManagement"], ["pin LLM model version","model deprecation","model retirement","LLM model upgrade","model inventory","image digest pinning","canary release","LLMOps"])
