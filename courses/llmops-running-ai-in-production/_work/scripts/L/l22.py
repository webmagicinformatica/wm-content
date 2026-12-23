import sys; sys.path.insert(0, "/tmp/claude-0/s/322869351738/scratchpad")
from mk import build
KEY = "llmops-running-ai-in-production.22"
TITLE = "SLOs for LLM services: latency, availability and quality"
notes = r'''
# SLOs for LLM services: latency, availability and quality

An ordinary web service can say "99.9% of requests succeed in under 300 ms" and be done. An LLM feature can return HTTP 200 in under a second with an answer that is wrong, empty or not valid JSON. It can also take eight seconds to stream a perfectly good answer that users are happy with. SLOs for LLM services have to describe what users actually experience: how long they wait, whether they get a usable answer, and whether the answer is any good.

As a reminder: an **SLI** (service level indicator) is a ratio of good events to valid events; an **SLO** is a target for that ratio over a window; the **error budget** is what's left: 100% minus the target.

## Three SLIs for an LLM feature

| SLI | Good event | Typical window |
|---|---|---|
| Latency | First token (or full answer) within a threshold | 28 or 30 days, alert on shorter windows |
| Availability (usable answers) | A usable answer: not an error, timeout or invalid output | 28 or 30 days |
| Quality | A sampled answer passes the online evals | Longer windows, because samples are small |

## Latency: match the experience

- **Streaming chat**: users watch the screen, so measure **time to first token**. "95% of chat requests get a first token within 2 seconds."
- **Background tasks** (summaries, classification, batch enrichment): nobody watches tokens appear, so measure **end-to-end latency** against what the calling system needs.

Pick thresholds from what users need for that feature. A 2-second first token may be fine for a helpdesk and far too slow for code autocomplete.

## Availability: what counts as usable

Count a request as good only if the user got something they could use. Bad events include:

- errors and timeouts;
- rate-limited requests that were not retried successfully;
- invalid structured output that couldn't be repaired;
- empty answers.

Decide explicitly whether a **fallback answer** counts as good. If the fallback model is evaluated and good enough for that route, counting it as good is reasonable; if it is a polite "please try later", it is not. Whatever you decide, keep a separate fallback-rate metric so you can see how often you rely on it.

## Quality: online evals as an SLI

A quality SLI is the share of sampled responses that pass your online evals, for example a judge score above a threshold. It is slower and noisier than latency: with a 5% sample, you may score only a few hundred answers a day. Use longer windows, report it per topic, and treat a drop as a reason to investigate rather than an instant page.

## Setting targets

- **Start from measured baselines.** Use your benchmarks and a few weeks of production data, not wishes.
- **Ask what users need.** A target that users don't notice is too strict; one they complain about is too loose.
- **Mind your dependencies.** Your availability can't be better than your provider's unless you have fallbacks. Read the provider's status history before promising anything.
- **Leave room.** Internal SLOs should be stricter than any SLA you sign with customers.

## Worked example

The helpdesk team writes `docs/slo.md`:

```yaml
slos:
  - name: first-token-latency
    sli: share of chat requests with a first token within 2 s
    target: 95%
    window: 28d
  - name: usable-answers
    sli: share of requests returning a usable answer (fallbacks count)
    target: 99.5%
    window: 28d
  - name: answer-quality
    sli: share of sampled answers passing the online judge
    target: 90%
    window: 28d
```

With 100,000 requests in 28 days, the usable-answer SLO allows 500 bad requests. These targets are illustrative; yours come from your own measurements.

## Error budgets drive decisions

The error budget makes reliability a shared decision rather than an argument:

- **Budget left**: ship prompt and model changes at the normal pace.
- **Budget burning fast**: slow down, look at what changed, and fix.
- **Budget spent**: freeze prompt and model changes (except fixes) until reliability recovers.

Each budget tells you something different. A burning latency budget points at capacity or prompt length. A burning quality budget after a prompt release points at the prompt.

## Try it

1. For a feature you know, decide whether time to first token or end-to-end latency matches the user's experience.
2. Write the definition of a "usable answer" for it, including your decision on fallbacks.
3. Look up your current p95 and success rate and propose targets slightly better than today's.
4. Calculate the error budget in requests for a month of your traffic.

## Common mistakes

- Counting every HTTP 200 as success, including invalid or empty answers.
- End-to-end latency SLOs for streaming chat.
- Targets better than the provider can deliver, with no fallback.
- A quality SLI on a tiny sample with a one-hour window.
- Never deciding what happens when the budget is spent.

## Key terms

- **SLI**: the measured ratio of good events to valid events.
- **SLO**: the target for an SLI over a window.
- **Usable answer**: a response that is not an error, timeout, empty or invalid output.
- **Error budget**: the share of bad events the SLO allows.
- **Quality SLI**: the share of sampled answers that pass online evals.
'''
lines = [
 ("t1","title","Your LLM endpoint returns status two hundred in under a second, with an answer that's wrong, or empty, or broken JSON. By the usual definition, that request succeeded."),
 ("t2","title","SLOs for LLM services have to describe what users actually experience: how long they wait, whether they get a usable answer, and whether it's any good."),
 ("s1","three","Quick reminder: an SLI is the share of good events, an SLO is the target for it over a window, and the error budget is what's left. An LLM feature needs three SLIs."),
 ("s2","three","A latency SLI, for how long users wait. An availability SLI, for whether they get a usable answer. And a quality SLI, for whether the answer passes your evals."),
 ("l1","latency","Latency first. For streaming chat, users watch the screen, so measure time to first token. For example, ninety-five percent of chat requests get a first token within two seconds.", {"cap":"Latency first. For streaming chat, users watch the screen, so measure time to first token. For example, 95% of chat requests get a first token within 2 seconds."}),
 ("l2","latency","For background tasks, such as summaries or classification, nobody watches tokens appear. Measure end-to-end latency against what the calling system needs."),
 ("l3","latency","Thresholds depend on the feature. A two second first token may be fine for a helpdesk and far too slow for code autocomplete."),
 ("u1","usable","Next, availability. Count a request as good only if the user got something usable. Errors, timeouts, unrecovered rate limits, invalid output and empty answers are all bad events."),
 ("u2","usable","Then decide about fallbacks. If the fallback model is evaluated and good enough for that route, counting its answers as good is reasonable."),
 ("u3","usable","If the fallback is a polite please try later, it isn't. Either way, keep a separate fallback rate metric, so you can see how often you rely on it."),
 ("g1","quality","The quality SLI is the share of sampled answers that pass your online evals, for example a judge score above a threshold."),
 ("g2","quality","It is slower and noisier than latency. With a small sample you may score only a few hundred answers a day, so use long windows and look at it per topic."),
 ("g3","quality","Treat a drop in the quality SLI as a reason to investigate rather than an instant page. Small samples move around, and a real decline shows up as a trend."),
 ("e1","example","Here's how the helpdesk writes it down. First token latency: ninety-five percent within two seconds over twenty-eight days.", {"cap":"Here's how the helpdesk writes it down. First token latency: 95% within 2 seconds over 28 days."}),
 ("e2","example","Usable answers: ninety-nine point five percent, with fallbacks counted as good. With a hundred thousand requests a month, that allows five hundred bad ones.", {"cap":"Usable answers: 99.5%, with fallbacks counted as good. With 100,000 requests a month, that allows 500 bad ones."}),
 ("e3","example","Answer quality: ninety percent of sampled answers pass the online judge. These numbers are illustrative; yours come from your own measurements.", {"cap":"Answer quality: 90% of sampled answers pass the online judge. These numbers are illustrative; yours come from your own measurements."}),
 ("b1","budget","How do you set targets? Start from measured baselines and what users need, not from wishes. A target users never notice is too strict."),
 ("b1b","budget","Keep your internal SLOs stricter than any SLA you sign with customers, so you notice a problem before it costs you credits."),
 ("b2","budget","Mind your dependencies. Your availability can't be better than your provider's unless you have fallbacks, so read the provider's status history first."),
 ("b3","budget","Then let the error budget drive decisions. While budget remains, ship prompt and model changes normally. When it's spent, freeze them and fix reliability first."),
 ("b4","budget","Each budget points somewhere different. A burning latency budget suggests capacity or prompt length. A burning quality budget right after a release points at that release."),
 ("q1","quiz","Quick question. A helpdesk request returns status two hundred quickly, but the structured output fails validation and can't be repaired. Is it a good event for the availability SLI?"),
 ("q2","quiz","No. The user didn't get a usable answer, so it counts against the SLO, even though the status code was two hundred."),
 ("r1","recap","So, an LLM feature needs SLIs for latency, usable answers and quality."),
 ("r2","recap","Use time to first token for streaming chat, define usable answers explicitly, and decide whether fallbacks count."),
 ("r3","recap","Set targets from baselines and dependencies, and let the error budget decide when to freeze changes."),
 ("o1","outro","Next, we'll look at alerting without noise: symptoms, thresholds and on-call."),
]
scenes = [
 {"id":"title","template":"title","title":TITLE,"items":["Measure what users actually experience"]},
 {"id":"three","template":"bullets","title":"Three SLIs for an LLM feature",
  "items":["**Latency**: how long users wait","**Availability**: a usable answer","**Quality**: passes online evals"],
  "cues":[("s2","latency"),("s2","availability"),("s2","quality")]},
 {"id":"latency","template":"compare","title":"Latency that matches the experience",
  "items":["Streaming chat | Background task","Time to first token | End-to-end latency","Users watch the screen | Another system waits","Helpdesk: 2 s may be fine | Set by the caller's needs"],
  "cues":[("l1","first"),("l2","background"),("l3","helpdesk")]},
 {"id":"usable","template":"bullets","title":"What counts as a usable answer",
  "items":["Not an **error** or **timeout**","Not **invalid** or **empty** output","Decide: does a **fallback** count?","Track the **fallback rate** separately"],
  "cues":[("u1","errors"),("u1","invalid"),("u2","fallbacks"),("u3","separate")]},
 {"id":"quality","template":"bullets","title":"A quality SLI",
  "items":["Share of **sampled** answers passing evals","**Slower** and noisier than latency","**Long windows**, per topic"],
  "cues":[("g1","sampled"),("g2","slower"),("g2","windows")]},
 {"id":"example","template":"code","title":"The helpdesk's SLOs","language":"yaml",
  "code":"slos:\n  - name: first-token-latency\n    sli: share of chat requests with a first token within 2 s\n    target: 95%\n\n  - name: usable-answers\n    sli: share of requests returning a usable answer (fallbacks count)\n    target: 99.5%\n\n  - name: answer-quality\n    sli: share of sampled answers passing the online judge\n    target: 90%",
  "items":["Window: **28 days**","Illustrative targets from **baselines**"],
  "cues":[("e1","latency"),("e2","usable"),("e3","quality")]},
 {"id":"budget","template":"bullets","title":"Targets and error budgets",
  "items":["Targets from **baselines** and user needs","Can't beat your **provider** without fallbacks","Budget spent: **freeze** prompt and model changes"],
  "cues":[("b1","baselines"),("b2","provider"),("b3","freeze")]},
 {"id":"quiz","template":"quiz","title":"Status 200, but the JSON fails validation and can't be repaired. Good event for availability?",
  "items":["Yes, because the status code is 200","No, the user got no usable answer","Yes, if it was faster than the target","Only if the fallback model answered"],"answer":"B",
  "cues":[("q2","usable")]},
 {"id":"recap","template":"recap","title":"Quick recap",
  "items":["SLIs for **latency**, **usable answers**, **quality**","**TTFT** for chat; decide on **fallbacks**","**Baselines**, dependencies, budget decisions"],
  "cues":[("r1","latency"),("r2","first"),("r3","baselines")]},
 {"id":"outro","template":"outro","title":"Thanks for learning with us","items":["Next: alerting without noise"]},
]
yt = {"summary":"An LLM request can return status 200 with a useless answer, so classic availability SLOs aren't enough. This lesson shows how to define latency, usable-answer and quality SLIs for an LLM feature, when to use time to first token, whether fallback answers count, how to set targets from baselines and provider limits, and how error budgets decide when to freeze prompt and model changes.",
      "hashtags":["LLMOps","SRE"],
      "tags":["SLOs for LLM","LLM SLI","time to first token SLO","error budget","quality SLI","usable answer rate","LLM reliability","site reliability engineering","LLMOps"]}
build(KEY, notes, "Latency, usable answers and quality as SLIs", lines, scenes, yt, "llmops-llm-slos")
