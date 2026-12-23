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
