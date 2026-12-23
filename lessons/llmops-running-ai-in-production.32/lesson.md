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
