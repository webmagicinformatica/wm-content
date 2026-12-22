# Choosing a runtime for agents: Agent Runtime, Cloud Run or GKE

Your support-desk agent passes its evaluations. Now someone asks: where will it actually run? On Google Cloud there are three main answers for an agent built in code: **Agent Runtime**, **Cloud Run** and **Google Kubernetes Engine (GKE)**. Each one can host the same agent. They differ in who manages the servers, what comes built in, how they scale and what you pay for. These notes help you pick one from the use case, the requirements and the cost.

## What a runtime decides

A **runtime** is the place your agent's code runs once it leaves your laptop or Cloud Shell. The choice decides:

- **Who manages the servers**: Google Cloud, or your own team.
- **How the agent scales**: with traffic, down to zero, or on capacity you plan.
- **What comes built in**: for example sessions, memory and evaluation, or nothing beyond your container.
- **What you pay for**: idle time, requests, nodes, and the people time to operate it.

An agent built with the **Agent Development Kit (ADK)** is not tied to one runtime. The same agent code can move between all three, so the choice is about operations and fit, not about rewriting your agent.

## The three options

### Agent Runtime

Agent Runtime (formerly Agent Engine) is managed hosting built for agents. You hand it your agent, and Google Cloud runs and scales the infrastructure.

- **Managed sessions and Memory Bank**: conversation state and long-term memories work without a database of your own.
- **Evaluation built in**: it works with the Agent Platform evaluation tooling, so testing the deployed agent stays close to where it runs.
- **Trade-off**: you get less say over the container, the network and the serving stack, in exchange for far less to operate.

### Cloud Run

Cloud Run runs any container that listens for requests. It scales out with traffic and can **scale to zero**, so you don't pay for idle instances.

- It suits an agent that sits **behind your own API**. You choose the routes, the authentication and how other services call it.
- It does not give you managed agent features. You decide where sessions and memory live: for example a database you run, or the managed sessions and Memory Bank on Agent Platform (check the current documentation for how to connect them).
- Requests have a maximum timeout, so very long tasks need a different design. Check the current Cloud Run limits.

### GKE

GKE gives you a Kubernetes cluster where you control almost everything: nodes, networking, scaling rules and sidecars (helper containers that run next to your agent).

- That control matters most when you serve **self-hosted models**, for example an open model from Model Garden running on your own GPU nodes.
- It fits teams that already run a Kubernetes platform and want agents next to their other services.
- The cost is operations: someone has to upgrade clusters, size node pools and watch capacity, even when traffic is low.

| | Agent Runtime | Cloud Run | GKE |
|---|---|---|---|
| Who operates it | Google Cloud | Google Cloud runs the platform; you own the container | Your team, on a managed cluster |
| Built in for agents | Managed sessions, Memory Bank, evaluation | Nothing agent-specific | Nothing agent-specific |
| Scaling | Managed | With traffic, down to zero | Rules and node pools you configure |
| Control | Least | Medium: container, routes, auth | Most: nodes, network, GPUs |
| Best for | Least to operate | Agents behind your own API, spiky traffic | Self-hosted models, existing Kubernetes |

## Five decision points

When you compare the three, ask five questions:

1. **Control**: how much of the stack must you own? A custom serving stack or GPU nodes points to GKE.
2. **Scaling**: is traffic spiky, steady, or often zero? Often zero favours Cloud Run's scale to zero.
3. **Long-running tasks**: does a single request run for a long time? Check each runtime's timeout limits before you commit.
4. **Networking**: must the agent reach private systems in your VPC (Virtual Private Cloud, your private network), or sit behind specific ingress rules? Check what each runtime supports in the current documentation.
5. **Cost**: compare idle cost, per-request cost and the people time to operate it. Prices change, so check the current pricing pages for each service.

## Worked example: three scenarios

| Scenario | Deciding requirement | Runtime |
|---|---|---|
| A small team needs the support-desk agent with sessions and long-term memory, and wants as little to operate as possible | Managed sessions and memory, low operations | Agent Runtime |
| A team wants the agent behind its existing API, with traffic only during office hours | Own routes and authentication, scale to zero overnight | Cloud Run |
| A team must serve an open model on GPUs, next to services already on its Kubernetes cluster | Control of GPU nodes and the network | GKE |

The agent code is the same in all three. Only the deployment target and the surrounding services change. When you look at deploying an ADK agent to Agent Runtime and Cloud Run, you'll see this in practice.

## Try it

This exercise creates nothing in your project.

1. Open Cloud Shell in your lab project and change to your ADK agent folder.
2. Activate the Python virtual environment you created for ADK, then list the deployment targets ADK offers:

```bash
adk deploy --help
```

You should see a short usage message and a list of commands, one per deployment target. Target names can change between releases, so read them from this output rather than from memory.

3. Check which Cloud Run services already exist in your project:

```bash
gcloud run services list
```

If you haven't deployed anything yet, the list is empty or the command says there are no services.

4. On paper, write down your support-desk agent's needs against the five decision points (control, scaling, long-running tasks, networking, cost) and pick a runtime.
5. Clean up: nothing to clean up, because nothing was created.

## Exam tips

- Match the keyword to the runtime: "least operational effort" with "built-in sessions and memory" points to **Agent Runtime**; "own container", "own API" or "scale to zero" points to **Cloud Run**; "self-hosted model", "GPUs" or "existing Kubernetes platform" points to **GKE**.
- Agent Runtime is the new name for Agent Engine. Expect either name in older study material.
- On Cloud Run and GKE, sessions and memory are your choice: a database you run, or managed sessions and Memory Bank on Agent Platform.
- Long single requests and private networking are classic deciding details. Read the scenario for them before you look at the options.
- The choice is not permanent: the same ADK agent can move between runtimes.

## Key terms

- **Runtime**: the environment where deployed agent code runs and scales.
- **Agent Runtime**: managed agent hosting on Google Cloud (formerly Agent Engine), with managed sessions, Memory Bank and evaluation.
- **Cloud Run**: a managed service that runs containers serving requests, and can scale to zero.
- **GKE (Google Kubernetes Engine)**: managed Kubernetes clusters where you control nodes, networking and scaling.
- **Scale to zero**: no instances run when there is no traffic, so there are no idle instances to pay for.
- **Self-hosted model**: a model you serve on your own infrastructure, such as GPU nodes, instead of calling a managed model.
- **Sidecar**: a helper container that runs next to your main container in the same pod.
