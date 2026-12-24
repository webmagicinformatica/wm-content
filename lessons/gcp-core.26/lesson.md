# Choosing where code runs: Compute Engine, GKE, Cloud Run, Cloud Run functions and App Engine

Your team has three apps to move to Google Cloud: an old Windows application, a containerised API whose traffic jumps at lunchtime, and a platform of about forty microservices. Google Cloud has several places to run code, and the right one depends on what each app needs and how much you want to manage yourself. It's like the difference between owning a car, leasing one, taking a taxi or ordering a delivery: the less you manage, the less you can customise.

## A spectrum of control

From most control to least management:

| Platform | What you give it | What you manage | Billing model |
|---|---|---|---|
| **Compute Engine** | A virtual machine image | OS, patches, scaling, everything inside the VM | Per second of VM time (plus disks) |
| **GKE Standard** | Containers in Kubernetes | Node pools, node sizes, upgrades policy | Per node (VM), plus a cluster fee |
| **GKE Autopilot** | Containers in Kubernetes | Your workloads only; Google manages nodes | Per Pod resource requests, plus a cluster fee |
| **Cloud Run** | A container image | Your container and its settings | Per request and instance time used |
| **Cloud Run functions** | A function's source code | Your function code | Runs as a Cloud Run service, billed the same way |
| **App Engine** | Source code for a supported runtime | Your app | Per instance time |

Check each product's pricing page for current prices and any free tiers.

**Cloud Run functions** (formerly Cloud Functions) is for small pieces of code that respond to an HTTP request or an event. You deploy source code, and it runs as a Cloud Run service behind the scenes.

**App Engine** is Google's original platform as a service. It is still supported, but new apps usually choose Cloud Run, which runs any container and offers similar convenience.

## Questions to ask

- **Is it already a container?** Cloud Run or GKE are natural fits. If not, Compute Engine runs it as it is, or you can containerise it.
- **Does it need special hardware or an OS?** GPUs, a specific Windows version, or kernel settings point to Compute Engine or GKE. Cloud Run supports some GPUs too; check the documentation for what is available.
- **Stateful or stateless?** Stateless request handlers suit Cloud Run. Databases and apps that keep local state suit VMs, managed databases or GKE with persistent storage.
- **Request-driven, event-driven or always on?** Requests suit Cloud Run; events suit Cloud Run functions or Cloud Run with Eventarc; always-on background work suits Cloud Run worker pools, GKE or VMs.
- **Should it scale to zero?** Cloud Run and Cloud Run functions can scale to zero instances, so you pay nothing for compute when idle. VMs and GKE nodes keep running.
- **What are your team's Kubernetes skills?** GKE gives you the full Kubernetes API, but someone must understand it. Autopilot removes node management.

## AI agents

AI agents have their own managed options too. **Agent Runtime** on **Gemini Enterprise Agent Platform** (formerly Vertex AI Agent Engine) hosts agents for you. For custom agents with their own frameworks, Cloud Run and GKE work well.

## Migration paths

Many teams move in two steps:

1. **Lift and shift**: move existing servers to Compute Engine VMs with **Migrate to Virtual Machines**, with few changes.
2. **Modernise**: containerise the apps over time and move them to Cloud Run or GKE.

## Worked example: three apps

- **The legacy Windows app** needs a specific Windows Server setup and can't be containerised easily. **Compute Engine** with a Windows Server image is the fit; you manage the OS.
- **The containerised API with spiky traffic** is stateless and request-driven. **Cloud Run** scales out at lunchtime and back down at night, and you pay per request and instance time.
- **The microservices platform with forty services** needs service discovery, rolling updates and shared policies across many teams. **GKE Autopilot** gives the full Kubernetes API without managing nodes.

## Try it

1. Open the console and visit **Compute Engine**, **Kubernetes Engine**, **Cloud Run** and **App Engine**. On each, open the "Create" page and note what the platform asks you for: an image, a cluster, a container or source code.
2. Write down one app you know (a website, a script, a background job) and answer the six questions above for it.
3. Choose a platform and write one sentence explaining why.
4. Nothing to clean up, as nothing was created.

## Exam tips

- Full control of the OS, special licences or legacy apps: Compute Engine.
- Stateless containers with scale to zero and no infrastructure to manage: Cloud Run.
- Many microservices needing the Kubernetes API: GKE, with Autopilot as the recommended mode.
- Small pieces of code triggered by events: Cloud Run functions.
- Moving servers with few changes: Migrate to Virtual Machines, then modernise.

## Key terms

- **Platform as a service (PaaS)**: you bring code; the platform runs it.
- **Serverless**: no servers to manage; scales automatically, often to zero.
- **Scale to zero**: no running instances, and no compute charge, when there is no traffic.
- **Lift and shift**: moving an app with as few changes as possible.
- **Stateless**: keeps no data between requests in the instance itself.
