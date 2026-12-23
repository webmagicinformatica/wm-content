# Serverless computing: no servers to manage, pay per execution

A photo-sharing app needs to make a thumbnail every time someone uploads a picture. Some hours there are no uploads; on a busy evening there are thousands a minute. Keeping a server running all day for that would waste money at quiet times and struggle at busy times. **Serverless computing** runs the thumbnail code **only when a photo arrives**, and scales by itself.

## What serverless means

**Serverless** doesn't mean there are no servers. It means **you don't manage them**. The **cloud provider** looks after the servers, the operating system, **scaling** and the infrastructure. You deploy **code** or a **workflow**, and you **pay when it runs**.

Serverless is a form of **platform as a service (PaaS)**: there's **no operating system to patch** and **no capacity to plan**.

## Event-driven

Serverless code is **event-driven**: it runs **in response to an event**, called a **trigger**. Common triggers:

- An **HTTP request** (someone calls an API).
- A **timer** (every night at 2 a.m.).
- A **new file** in Azure Storage.
- A **message** arriving in a queue.
- A change in a database.

## Scales automatically, even to zero

On a **consumption** plan (**Flex Consumption** is the one Microsoft now recommends for Azure Functions), the platform **adds instances** automatically when many events arrive at once, and **removes** them when things go quiet, **down to zero**. When nothing runs, **you pay nothing** for compute. You're billed for **executions** and the **resources used while running**.

## Serverless in Azure

| Service | Runs | Example |
|---|---|---|
| **Azure Functions** | **Code** (C#, JavaScript, Python, Java, PowerShell and more) | Make a thumbnail when a photo is uploaded |
| **Azure Logic Apps** | **Workflows** designed visually, with hundreds of ready-made **connectors** | When an email with an invoice arrives, save the attachment and post a message to the finance team |

**Functions** suit developers writing code. **Logic Apps** suit people who want to **connect services** and automate business processes with little or no code.

## Trade-offs

Serverless isn't right for everything:

- **Execution time limits** on consumption plans: very long-running jobs may need a different plan or service.
- **Cold starts**: after a quiet period, the first request can take a little longer while an instance starts.
- **Less control** over the environment: you can't tune the operating system.
- Steady, heavy, always-on workloads can be cheaper on a dedicated plan or VMs.

## Serverless compared

| | Virtual machines (IaaS) | App Service (PaaS) | Serverless |
|---|---|---|---|
| You manage | OS, runtime, app | App and settings | Just the code or workflow |
| Runs | All the time | All the time | Only when triggered |
| Scaling | You configure | Rules you set | Automatic, to zero |
| Billing | Per second while running | Per plan | Per execution |

## A worked example

1. The photo app writes an **Azure Function** with a **blob trigger**.
2. A user uploads a photo to **Azure Storage**; the function runs and saves a thumbnail.
3. On a busy evening, thousands of uploads arrive; the platform **scales out** to many instances.
4. At 3 a.m. there are no uploads; it **scales to zero**, and the meter stops.
5. A **Logic App** emails a weekly upload report to the product team, with no code.

## Exam tips

- Clue words: **"run code when a file is uploaded"**, **"no infrastructure to manage"**, **"pay only when it runs"**.
- **Azure Functions** = serverless **code**; **Azure Logic Apps** = serverless **workflows**.
- Serverless is **event-driven** and **scales automatically**.

## Key terms

- **Trigger**: the event that starts a function or workflow.
- **Cold start**: the delay when a new instance starts after a quiet period.
- **Connector**: a ready-made link to a service in Logic Apps.
