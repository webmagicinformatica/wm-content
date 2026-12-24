# Serverless with Cloud Run and Cloud Run functions

A small team runs a ticket-booking website for local theatres. Most of the week, almost nobody visits. Then tickets for
a popular show go on sale and thousands arrive in minutes. If the team buys servers for that peak, they sit idle most
of the time. If it buys for the quiet days, the site falls over on sale day. Serverless computing removes that dilemma.

## What serverless means

**Serverless** computing lets you run code or containers without provisioning or managing servers. The provider
handles capacity, scaling, patching and availability. Three things follow:

- **No servers to manage**: no operating systems to patch and no capacity to plan.
- **Automatic scaling**, including **down to zero** when there are no requests.
- **Pay for use**: you pay while your code is handling work, not for idle machines.

## Cloud Run

**Cloud Run** runs any **container** on Google's serverless platform. Because it runs containers, you can use any
language, library or framework that fits in one. Cloud Run can run:

- **services**: web applications and APIs that respond to requests, each with an HTTPS address out of the box;
- **jobs**: tasks that run to completion, such as a nightly data export;
- **worker pools**: background work that pulls tasks from a queue rather than answering web requests.

Cloud Run scales the number of container instances up and down with demand, and it can attach GPUs, which makes it a
simple way to serve AI models.

## Cloud Run functions

**Cloud Run functions** (formerly Cloud Functions) run small pieces of code in response to **events**. You write a
single function; Google packages and runs it. Typical triggers:

- a file uploaded to Cloud Storage (resize an image, scan a document);
- a message arriving on Pub/Sub (process an order);
- an HTTP request (a simple webhook).

Functions suit short, focused, event-driven tasks. When the code grows into an application, a Cloud Run service is
usually the better home.

## When serverless fits

- Web apps and APIs, especially with **spiky or unpredictable** traffic.
- **Event-driven processing**, such as reacting to uploads or messages.
- **AI inference endpoints** that are busy at some times and idle at others.
- **Small teams** that want to spend their time on features, not infrastructure.

## The trade-offs

Serverless gives you less control over the environment: you can't tune the operating system or install agents on the
host. Very long-running processes, or workloads with very specialised needs, may suit GKE or Compute Engine better.
Check the current documentation for limits such as request timeouts.

## Choosing compute on Google Cloud

| If you need | Choose |
|---|---|
| Full control of the operating system, lift and shift, special licences | Compute Engine (VMs) |
| Many containers at scale with Kubernetes' features and portability | GKE |
| The least operations: run a container or function and pay for use | Cloud Run or Cloud Run functions |

## A worked example

The theatre team packages its booking website as a container and deploys it as a **Cloud Run service**. On quiet days
it scales to zero or close to it, so the bill is small. When a show goes on sale, Cloud Run adds instances in seconds to
meet the crowd, then removes them afterwards. When a theatre uploads a seating plan image to Cloud Storage, a **Cloud
Run function** creates a smaller version for phones. A **Cloud Run job** exports the day's sales each night.

## Try it

1. Think of a website or app whose traffic changes a lot during the day or year.
2. Sketch its traffic over a week, then sketch how many servers it would need if capacity followed demand.
3. Name one event in that app (an upload, a payment, a sign-up) that a function could react to.

## Exam tips

- **Serverless**: no servers to manage, automatic scaling (including to zero) and pay for use.
- **Cloud Run** runs any container; **Cloud Run functions** run code triggered by events.
- Spiky traffic and a small team point to **Cloud Run**; full operating-system control points to **Compute Engine**.
- Cloud Functions is now **Cloud Run functions**; older material uses the old name.

## Key terms

- **Serverless**: running code without managing servers, scaling automatically and paying for use.
- **Cloud Run**: Google Cloud's serverless platform for containers (services, jobs and worker pools).
- **Cloud Run functions**: event-driven functions on Cloud Run, formerly Cloud Functions.
- **Scale to zero**: running no instances, and paying nothing for compute, when there is no work.
- **Event-driven**: code that runs in response to something happening, such as an upload or a message.
