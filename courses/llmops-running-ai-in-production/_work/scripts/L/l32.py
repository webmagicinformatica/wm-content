import sys; sys.path.insert(0, "/tmp/claude-0/s/322869351738/scratchpad")
from mk import build
KEY = "llmops-running-ai-in-production.32"
TITLE = "Running inference on Kubernetes: GPUs, KServe, llm-d and the Inference Gateway"
notes = r'''
# Running inference on Kubernetes: GPUs, KServe, llm-d and the Inference Gateway

Your platform team runs everything on Kubernetes, and now they want to host an open model there too. They deploy three vLLM pods behind an ordinary Service, and it works, until traffic grows. Then one pod has a queue of twenty requests and a full KV cache while its neighbour sits idle, because the Service spreads requests round-robin without knowing how busy each model server is. Serving LLMs on Kubernetes adds a few building blocks for exactly these problems.

## GPUs in Kubernetes

Kubernetes doesn't see GPUs by default. The **NVIDIA device plugin**, usually installed as part of the **NVIDIA GPU Operator** (which also manages drivers and monitoring), advertises GPUs as a resource named `nvidia.com/gpu`. Pods request whole GPUs in their resource limits.

Clusters normally have **GPU node pools**, grouped by GPU type. GPU nodes carry a **taint** so ordinary pods don't land on expensive hardware, and inference pods carry the matching **toleration** (plus a node selector or affinity for the GPU type they need).

## Start simple: a Deployment of vLLM

A plain Deployment is a valid start:

```yaml
containers:
  - name: vllm
    image: vllm/vllm-openai          # pin a tag or digest in production
    args: ["--model", "Qwen/Qwen2.5-1.5B-Instruct"]
    ports:
      - containerPort: 8000
    resources:
      limits:
        nvidia.com/gpu: 1
    readinessProbe:
      httpGet: {path: /health, port: 8000}
```

Add a volume or cache for the model weights so restarts don't download them again, a readiness probe so traffic arrives only after the model has loaded, and resource limits. The labs do the same with Ollama on a kind cluster, without a GPU.

## KServe

**KServe** is a model-serving platform on Kubernetes. It wraps serving in custom resources so you declare *what* to serve and KServe creates the pods, routing and scaling. Its **LLMInferenceService** resource targets LLM serving with vLLM and integrates the Gateway API Inference Extension described next, so teams get LLM-aware routing without wiring it by hand.

## The Gateway API Inference Extension

Ordinary load balancing treats every request as equal. LLM requests aren't: one may have a 10,000-token prompt, and servers differ in queue length and free KV cache. The **Gateway API Inference Extension** (often called the Inference Gateway) adds:

- an **InferencePool** resource (v1 since 2025), a group of model server pods that serve the same model;
- an **endpoint picker** that the gateway asks for each request, and which chooses the pod with the best current state: shortest queue, most free KV cache, and, where configured, a pod that already holds the prompt's prefix in cache.

The result is lower latency under load and better use of expensive GPUs than round-robin.

## llm-d

**llm-d** is an open-source distributed inference stack built on vLLM and the Inference Extension. It adds:

- **KV-cache-aware routing**, so requests with a shared prefix go where that prefix is already cached;
- **disaggregated prefill and decode**, running the compute-heavy prefill and the memory-heavy decode on separate pods that can scale independently.

Several platforms build on these pieces; for example, GKE Inference Gateway uses llm-d's endpoint picker. You don't need llm-d for a small deployment; it matters at larger scale, with many replicas and long shared prompts.

## Autoscaling and GPU cost

- Scale on inference metrics (waiting requests, KV cache usage) with **KEDA** or the HPA with custom metrics, as covered with capacity planning.
- GPUs are expensive when idle: scale down idle replicas, consider scale to zero for non-interactive models, and keep a warm minimum for interactive ones.
- Share GPUs where it is safe, for example several small models on one GPU, and keep a cost view per model.

## Worked example

| Stage | Setup |
|---|---|
| Lab | Ollama Deployment and the helpdesk on kind, CPU only, a ConfigMap for the prompt version |
| First production | vLLM Deployment on one GPU node pool, readiness probes, weights cached, KEDA on waiting requests |
| Growth | KServe LLMInferenceService or an InferencePool with the endpoint picker, several replicas |
| Large scale | llm-d with prefix-aware routing and disaggregated prefill and decode |

Each step adds complexity only when the previous one becomes the bottleneck.

## Try it

1. Write the resource limits, taint toleration and readiness probe for one inference pod.
2. Explain to a colleague why round-robin causes uneven queues for LLM servers.
3. Decide which stage of the table your current or planned service is at, and what would move it to the next.

## Common mistakes

- No readiness probe, so traffic reaches pods that are still loading weights.
- Ordinary pods scheduled onto GPU nodes because there's no taint.
- Floating image tags for inference servers.
- Adopting a distributed stack before a single Deployment has been measured.
- GPU replicas left running all night with no traffic.

## Key terms

- **`nvidia.com/gpu`**: the Kubernetes resource name for NVIDIA GPUs.
- **Taint and toleration**: a way to keep pods off nodes unless they explicitly allow it.
- **KServe**: a Kubernetes model-serving platform; LLMInferenceService is its LLM resource.
- **InferencePool**: the Inference Extension's group of model server pods.
- **Endpoint picker**: the component that chooses the best pod for each request.
- **llm-d**: a distributed inference stack built on vLLM and the Inference Extension.
'''
lines = [
 ("t1","title","Three vLLM pods sit behind an ordinary Kubernetes Service. One has twenty requests queued and a full KV cache, while its neighbour sits idle."),
 ("t2","title","The Service spreads requests round-robin, without knowing how busy each model server is. Serving LLMs on Kubernetes adds a few building blocks for exactly this."),
 ("g1","gpus","Start with GPUs. Kubernetes doesn't see them by default. The NVIDIA device plugin, usually installed by the GPU Operator, advertises them as a resource called nvidia dot com slash GPU.", {"cap":"Start with GPUs. Kubernetes doesn't see them by default. The NVIDIA device plugin, usually installed by the GPU Operator, advertises them as a resource called nvidia.com/gpu."}),
 ("g2","gpus","Clusters group GPU machines into node pools by GPU type. GPU nodes carry a taint, so ordinary pods stay off expensive hardware, and inference pods carry the matching toleration."),
 ("g3","gpus","Pods request whole GPUs in their resource limits, and a node selector or affinity picks the GPU type they need, so a small model doesn't take the biggest card."),
 ("d1","deploy","A plain Deployment of vLLM is a valid start. The container runs the vLLM OpenAI-compatible server with a model, and you pin its image in production."),
 ("d2","deploy","It requests one GPU in its resource limits."),
 ("d3","deploy","And it has a readiness probe, so traffic arrives only after the model has loaded. Add a cache for the weights so restarts don't download them again."),
 ("d4","deploy","The labs do the same with Ollama on a kind cluster, without a GPU, with the prompt version in a config map."),
 ("k1","kserve","KServe is a model-serving platform on Kubernetes. You declare what to serve, and it creates the pods, routing and scaling. Its LLM Inference Service resource targets LLM serving with vLLM.", {"cap":"KServe is a model-serving platform on Kubernetes. You declare what to serve, and it creates the pods, routing and scaling. Its LLMInferenceService resource targets LLM serving with vLLM."}),
 ("k2","kserve","For platform teams, that means one resource per model instead of hand-written pods, routes and autoscalers, which is easier to review and keep consistent."),
 ("p1","picker","It also integrates the Gateway API Inference Extension, the fix for our uneven queues. LLM requests aren't equal: prompts differ hugely in length, and servers differ in queue and free cache."),
 ("p2","picker","The extension adds an InferencePool, a group of model server pods serving the same model. It has been at version one since twenty twenty-five.", {"cap":"The extension adds an InferencePool, a group of model server pods serving the same model. It has been at v1 since 2025."}),
 ("p3","picker","For each request, the gateway asks an endpoint picker, which chooses the pod with the shortest queue and the most free KV cache, instead of simply taking turns."),
 ("p4","picker","The result is lower latency under load, and better use of expensive GPUs."),
 ("p5","picker","Where configured, the picker can also prefer a pod that already holds the prompt's prefix in cache, which saves prefill work."),
 ("l1","llmd","llm-d is an open-source distributed inference stack built on vLLM and the inference extension. It routes requests to pods that already hold their prompt prefix in the KV cache."),
 ("l2","llmd","It can also split prefill and decode onto separate pods that scale independently. GKE Inference Gateway uses llm-d's endpoint picker."),
 ("l3","llmd","You don't need llm-d for a small deployment. It matters at scale, with many replicas and long shared prompts."),
 ("s1","stages","So grow in stages. The lab runs Ollama and the helpdesk on kind. A first production setup runs vLLM on a GPU node pool, with KEDA scaling on waiting requests."),
 ("s2","stages","With growth, add KServe or an InferencePool with the endpoint picker. At large scale, consider llm-d. Each step adds complexity only when the previous one becomes the bottleneck."),
 ("s3","stages","And watch GPU cost throughout: scale down idle replicas, share GPUs where it's safe, and keep a warm minimum only for interactive models."),
 ("q1","quiz","Quick question. What does the Inference Gateway's endpoint picker do differently from a normal Service?"),
 ("q2","quiz","It routes each request to the pod with the best current state, such as the shortest queue and most free KV cache, instead of round-robin."),
 ("r1","recap","So, GPUs appear as nvidia dot com slash GPU, on tainted node pools, and a plain vLLM Deployment with probes is a fine start.", {"cap":"So, GPUs appear as nvidia.com/gpu, on tainted node pools, and a plain vLLM Deployment with probes is a fine start."}),
 ("r2","recap","KServe's LLM Inference Service and the InferencePool with its endpoint picker add LLM-aware routing.", {"cap":"KServe's LLMInferenceService and the InferencePool with its endpoint picker add LLM-aware routing."}),
 ("r3","recap","llm-d adds prefix-aware routing and split prefill and decode for large scale."),
 ("o1","outro","Next, we'll look at deployment strategies: rolling, blue green, canary and feature flags.", {"cap":"Next, we'll look at deployment strategies: rolling, blue/green, canary and feature flags."}),
]
scenes = [
 {"id":"title","template":"title","title":TITLE,"items":["LLM-aware serving on Kubernetes"]},
 {"id":"gpus","template":"bullets","title":"GPUs in Kubernetes",
  "items":["**NVIDIA GPU Operator** and device plugin","Resource: `nvidia.com/gpu`","GPU **node pools**, **taints** and tolerations"],
  "cues":[("g1","NVIDIA"),("g1","resource"),("g2","taint")]},
 {"id":"deploy","template":"code","title":"A plain vLLM Deployment","language":"yaml",
  "code":"containers:\n  - name: vllm\n    image: vllm/vllm-openai          # pin a tag or digest\n    args: [\"--model\", \"Qwen/Qwen2.5-1.5B-Instruct\"]\n    ports:\n      - containerPort: 8000\n\n    resources:\n      limits:\n        nvidia.com/gpu: 1\n\n    readinessProbe:\n      httpGet: {path: /health, port: 8000}",
  "items":["**Cache** the weights","Lab: **Ollama** on **kind**"],
  "cues":[("d1","container"),("d2","GPU"),("d3","readiness")]},
 {"id":"kserve","template":"bullets","title":"KServe",
  "items":["**KServe**: declare what to serve","**LLMInferenceService** for vLLM"],
  "cues":[("k1","declare"),("k1","service")]},
 {"id":"picker","template":"diagram","title":"The Inference Gateway",
  "items":["Gateway -> Endpoint picker","Endpoint picker -> InferencePool","InferencePool -> vLLM pod A: short queue","InferencePool -> vLLM pod B: full KV cache"],
  "cues":[("p1","extension"),("p2","InferencePool"),("p3","picker"),("p3","shortest")]},
 {"id":"llmd","template":"bullets","title":"llm-d",
  "items":["Built on **vLLM** and the extension","**Prefix-aware** routing","**Disaggregated** prefill and decode"],
  "cues":[("l1","vLLM"),("l1","prefix"),("l2","split")]},
 {"id":"stages","template":"bullets","title":"Grow in stages",
  "items":["Lab: **Ollama** on **kind**","**vLLM** on GPUs, **KEDA** scaling","**KServe** or InferencePool","**llm-d** at large scale"],
  "cues":[("s1","lab"),("s1","production"),("s2","KServe"),("s2","llm-d")]},
 {"id":"quiz","template":"quiz","title":"What does the endpoint picker do differently from a normal Service?",
  "items":["Encrypts traffic between pods","Picks the pod with the best queue and cache","Downloads model weights in advance","Sends each request to every pod"],"answer":"B",
  "cues":[("q2","routes")]},
 {"id":"recap","template":"recap","title":"Quick recap",
  "items":["`nvidia.com/gpu`, taints, a plain **Deployment**","**KServe** and the **endpoint picker**","**llm-d** for large scale"],
  "cues":[("r1","GPUs"),("r2","KServe"),("r3","llm-d")]},
 {"id":"outro","template":"outro","title":"Thanks for learning with us","items":["Next: deployment strategies"]},
]
yt = {"summary":"Serving LLMs on Kubernetes needs more than a Deployment and a Service. This lesson explains how GPUs are exposed to pods, a simple vLLM Deployment with probes, KServe's LLMInferenceService, the Gateway API Inference Extension with its InferencePool and endpoint picker, and when llm-d's prefix-aware routing and disaggregated serving pay off.",
      "hashtags":["LLMOps","Kubernetes"],
      "tags":["LLM inference on Kubernetes","Gateway API Inference Extension","InferencePool","KServe LLMInferenceService","llm-d","vLLM Kubernetes","nvidia.com/gpu","Kubernetes GPUs","LLMOps"]}
build(KEY, notes, "GPUs, KServe, the endpoint picker and llm-d", lines, scenes, yt, "llmops-k8s-inference")
