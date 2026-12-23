import sys; sys.path.insert(0, "/tmp/claude-0/s/322869351738/scratchpad")
from mk import build
KEY = "llmops-running-ai-in-production.23"
TITLE = "Capacity planning and autoscaling for inference"
notes = r'''
# Capacity planning and autoscaling for inference

Launch day: marketing sends an email to every Nimbus Notes user, and helpdesk traffic jumps fivefold in ten minutes. With a hosted API, requests start failing with HTTP 429 because you hit your token limit. With a self-hosted model, requests queue up, time to first token climbs to twenty seconds, and the autoscaler is still waiting for a GPU node to boot. Capacity for LLMs works differently from ordinary web services, and the usual "scale on CPU" rule doesn't help.

## Hosted APIs: capacity is your rate limit

When a provider runs the model, your capacity is the limit the provider gives you:

- limits are usually counted in **requests per minute** and **tokens per minute**, per model and often per region or deployment;
- both count: a few long prompts can hit the token limit long before the request limit;
- limits vary by account, tier and model; check your current limits in the provider's console and documentation.

Plan before launch:

- estimate peak tokens per minute: peak requests per minute times average input plus output tokens;
- ask for higher limits, or buy **provisioned throughput** (reserved capacity) where the provider offers it, well before launch;
- spread load across regions or providers behind your gateway, with fallbacks;
- set per-user and per-team quotas so one client can't use the whole limit.

## Self-hosted: capacity is GPU memory and compute

When you run the model, one replica's capacity depends on GPU memory (weights plus the KV cache for every active sequence) and compute. The practical question is: **how many concurrent sequences, and how many tokens per second, can one replica sustain while meeting your latency SLO?** Beyond that point, requests still succeed but queue, and TTFT climbs.

## Measure, then divide

You can't calculate this reliably from specifications. Measure it:

1. Load test one replica with realistic prompt and output lengths, increasing concurrency step by step.
2. Find the highest concurrency where your SLO still holds (for example, TTFT p95 under 2 seconds).
3. Divide expected peak concurrency by that number, then add headroom for spikes and for a replica being replaced.

Illustrative example: one replica holds the SLO up to 8 concurrent requests; peak is 40 concurrent; 40 / 8 = 5 replicas; with about 30% headroom, plan for 7.

## Scale on the right signal

CPU is a poor signal for inference: the GPU does the work, and a saturated server may show modest CPU. Scale on what the inference server reports:

| Signal | What it tells you |
|---|---|
| Waiting requests (queue depth) | Requests the server can't start yet |
| Running requests | Current concurrency |
| KV cache usage | How close memory is to full |
| TTFT | The symptom users feel |

On Kubernetes, the Horizontal Pod Autoscaler (HPA) with custom metrics or **KEDA** (Kubernetes Event-driven Autoscaling) can scale on a Prometheus query:

```yaml
apiVersion: keda.sh/v1alpha1
kind: ScaledObject
metadata:
  name: vllm-scaler
spec:
  scaleTargetRef:
    name: vllm
  minReplicaCount: 2
  maxReplicaCount: 8
  triggers:
    - type: prometheus
      metadata:
        serverAddress: http://prometheus.monitoring:9090
        query: sum(vllm:num_requests_waiting)
        threshold: "5"
```

This adds replicas when the average number of waiting requests per replica goes above five. `minReplicaCount: 2` keeps warm capacity.

## Cold starts

A new inference replica is slow to become ready:

- a **GPU node** may take minutes to provision;
- the **model weights** (many gigabytes) must be downloaded and loaded into GPU memory;
- the server may warm up before it serves at full speed.

So: keep warm capacity (a minimum replica count), scale early on queue growth rather than late on errors, pre-scale before known peaks such as a marketing email, and cache model weights on the node or in fast shared storage so new pods don't download them from the internet.

## Load shedding and queues

When you are full, slowing everyone down is the worst option. Better:

- **queue** low-priority work (batch summaries) and process it when there is room;
- **reject** excess requests quickly with a clear message (HTTP 429 or 503 with a retry hint) instead of letting every request time out;
- protect interactive traffic first.

## Try it

1. Estimate the peak tokens per minute for a feature: peak requests per minute times average tokens per request.
2. Compare it with your provider limit or your measured replica capacity.
3. Write the scaling signal and threshold you would use, and the minimum replicas you'd keep warm.
4. Decide which requests you would queue or reject first when full.

## Common mistakes

- Scaling inference on CPU utilisation.
- Planning from request counts and ignoring tokens per minute.
- Asking the provider for higher limits on launch day.
- Scaling to zero for an interactive feature with multi-minute cold starts.
- No load shedding, so overload turns into timeouts for everyone.

## Key terms

- **Tokens per minute (TPM)**: a provider rate limit on tokens processed.
- **Provisioned throughput**: reserved model capacity bought from a provider.
- **Queue depth**: requests waiting for the server to start them.
- **KEDA**: Kubernetes Event-driven Autoscaling, which scales on external metrics.
- **Cold start**: the time for a new replica to become ready.
- **Load shedding**: rejecting or deferring work deliberately when full.
'''
lines = [
 ("t1","title","Launch day. A marketing email goes out, and helpdesk traffic jumps fivefold in ten minutes. Requests start failing, or queue for twenty seconds before the first word."),
 ("t2","title","Capacity for LLMs works differently from ordinary web services, and the usual rule of scaling on CPU doesn't help. Here's how to plan it and scale it."),
 ("h1","hosted","With a hosted API, your capacity is your rate limit. It's usually counted in requests per minute and tokens per minute, per model and often per region."),
 ("h2","hosted","Both limits count. A few long prompts can hit the token limit long before the request limit. Estimate peak tokens per minute: peak requests times average tokens per request."),
 ("h3","hosted","Before launch, not on launch day, ask for higher limits or buy provisioned throughput, which is reserved capacity, where the provider offers it."),
 ("h4","hosted","And spread load across regions or providers behind your gateway, with per-user quotas so one client can't use the whole limit."),
 ("g1","measure","When you host the model, capacity is GPU memory and compute. The question is how many concurrent requests one replica can serve while still meeting your latency SLO."),
 ("g1b","measure","Past that point, requests still succeed, but they wait in a queue, and time to first token climbs. The answer comes, just too late to meet the SLO."),
 ("g2","measure","You can't reliably calculate that from specifications, so measure it. Load test one replica with realistic prompt and output lengths, raising concurrency step by step."),
 ("g3","measure","Say it holds the SLO up to eight concurrent requests, and your peak is forty. Forty divided by eight is five replicas."),
 ("g4","measure","Add headroom for spikes and for a replica being replaced, about thirty percent here, and you plan for seven. These numbers are illustrative; measure your own."),
 ("s1","signal","Now, what should trigger scaling? Not CPU. The GPU does the work, and a saturated inference server can show modest CPU."),
 ("s2","signal","Scale on what the inference server reports: waiting requests, which is the queue depth, and KV cache usage, which shows how close memory is to full."),
 ("s3","signal","Time to first token is the symptom users feel, so alert on it, but scale earlier, on the queue."),
 ("k1","keda","On Kubernetes, KEDA, or the horizontal pod autoscaler with custom metrics, can scale on a Prometheus query. Here, KEDA targets the vLLM deployment."),
 ("k2","keda","The minimum of two replicas keeps warm capacity, so a spike never starts from zero, and the maximum of eight caps GPU cost if something goes wrong."),
 ("k3","keda","The trigger sums waiting requests from vLLM, and adds replicas when there are more than five waiting per replica."),
 ("k4","keda","Scaling on the queue means new replicas start while users are still being served, before errors appear, which is exactly when you want them."),
 ("c1","cold","Why scale early? Because new replicas start slowly. A GPU node can take minutes to provision, and the weights, many gigabytes, must be downloaded and loaded into memory."),
 ("c2","cold","So keep warm capacity, pre-scale before known peaks like that marketing email, and cache model weights on the node or in fast storage."),
 ("c3","cold","And when you are full anyway, shed load. Queue low-priority work such as batch summaries, and reject excess requests quickly with a clear retry message, instead of letting everyone time out."),
 ("q1","quiz","Quick question. Your vLLM pods show forty percent CPU, but waiting requests keep rising and time to first token has tripled. What should the autoscaler use?"),
 ("q2","quiz","The waiting requests from the inference server. CPU doesn't show GPU saturation, so a CPU-based autoscaler would never add replicas here."),
 ("r1","recap","So, for hosted APIs, capacity is your rate limit in requests and tokens per minute, and you raise it before launch."),
 ("r2","recap","For self-hosted models, measure one replica at your SLO, divide peak demand by it, and add headroom."),
 ("r3","recap","Scale on queue depth or KV cache usage, keep warm capacity for slow cold starts, and shed load when full."),
 ("o1","outro","Next, we'll look at incident response for AI features: outages, bad answers and runaway cost."),
]
scenes = [
 {"id":"title","template":"title","title":TITLE,"items":["Plan for the peak, scale on the right signal"]},
 {"id":"hosted","template":"bullets","title":"Hosted APIs: capacity is your rate limit",
  "items":["**Requests** and **tokens** per minute","Estimate **peak tokens** per minute","Raise limits or **provisioned throughput** early","Spread across **regions** and providers"],
  "cues":[("h1","requests"),("h2","estimate"),("h3","provisioned"),("h4","regions")]},
 {"id":"measure","template":"diagram","title":"Self-hosted: measure, then divide",
  "items":["Load test one replica -> 8 concurrent at SLO","Peak 40 concurrent -> 5 replicas: 40 / 8","5 replicas -> 7 replicas: plus headroom"],
  "cues":[("g2","load"),("g3","peak"),("g4","headroom")]},
 {"id":"signal","template":"compare","title":"Which signal to scale on",
  "items":["Poor signal | Good signal","CPU utilisation | Waiting requests","Error rate (too late) | KV cache usage","Requests per second | Queue growth"],
  "cues":[("s1","CPU"),("s2","waiting"),("s2","KV")]},
 {"id":"keda","template":"code","title":"Scaling vLLM with KEDA","language":"yaml",
  "code":"apiVersion: keda.sh/v1alpha1\nkind: ScaledObject\nmetadata:\n  name: vllm-scaler\nspec:\n  scaleTargetRef:\n    name: vllm\n\n  minReplicaCount: 2\n  maxReplicaCount: 8\n\n  triggers:\n    - type: prometheus\n      metadata:\n        serverAddress: http://prometheus.monitoring:9090\n        query: sum(vllm:num_requests_waiting)\n        threshold: \"5\"",
  "items":["**KEDA** scales on a Prometheus query","Minimum replicas keep **warm** capacity"],
  "cues":[("k1","KEDA"),("k2","minimum"),("k3","trigger")]},
 {"id":"cold","template":"bullets","title":"Cold starts and full servers",
  "items":["GPU nodes and weights load **slowly**","Keep **warm capacity**, pre-scale for peaks","**Cache** model weights near the node","**Shed load**: queue or reject quickly"],
  "cues":[("c1","slowly"),("c2","warm"),("c2","cache"),("c3","shed")]},
 {"id":"quiz","template":"quiz","title":"vLLM pods at 40% CPU; waiting requests rising; TTFT tripled. Scale on what?",
  "items":["CPU utilisation of the pods","Waiting requests from the server","Memory of the API gateway","The number of HTTP 500 errors"],"answer":"B",
  "cues":[("q2","waiting")]},
 {"id":"recap","template":"recap","title":"Quick recap",
  "items":["Hosted: **rate limits**, raised before launch","Self-hosted: **measure one replica**, add headroom","Scale on **queue depth**; plan for **cold starts**"],
  "cues":[("r1","hosted"),("r2","measure"),("r3","queue")]},
 {"id":"outro","template":"outro","title":"Thanks for learning with us","items":["Next: incident response for AI features"]},
]
yt = {"summary":"LLM capacity works differently from ordinary web services. This lesson explains capacity as rate limits for hosted APIs and as GPU memory and compute for self-hosted models, how to size replicas from a load test, why to autoscale on queue depth or KV cache usage with KEDA instead of CPU, and how to handle slow cold starts and overload.",
      "hashtags":["LLMOps","Kubernetes"],
      "tags":["LLM capacity planning","autoscaling inference","KEDA vLLM","tokens per minute limit","provisioned throughput","GPU cold start","load shedding","LLM inference","LLMOps"]}
build(KEY, notes, "Rate limits, replicas and the right scaling signal", lines, scenes, yt, "llmops-capacity")
