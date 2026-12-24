# Serverless and managed services: beyond IaaS, PaaS and SaaS

A small team builds an app that gets a burst of traffic in the morning and almost nothing at night. They could rent virtual machines and keep them running all day, patching them every month. Or they could hand more of the work to the provider and pay only when the app is actually used. Managed services and serverless are the names for handing over that extra work.

## A spectrum, not three boxes

IaaS, PaaS and SaaS are often drawn as three separate boxes. It is more useful to see them as points on a slider that shows how much you hand over to the provider:

| Point on the slider | You manage | The provider manages |
|---|---|---|
| On-premises | Everything, including the building | Nothing |
| IaaS (virtual machines) | Operating system, runtime, app, data | Hardware, virtualisation, facilities |
| PaaS and managed services | App code, settings, data | Operating system, runtime, patching |
| Serverless | Code or container, configuration, data | Servers, scaling, capacity |
| SaaS | Users, access, your data | The whole application |

The further right you go, the less operations work you do and the less control you keep.

## Managed services

A **managed service** is software the provider installs, runs, patches and backs up for you. A managed database is the classic example: you choose the engine, the size and the backup settings, and the provider handles the servers underneath. A managed Kubernetes service is another: the provider runs the control plane, and you run your workloads on it.

With a managed service you still make sizing choices, and you usually pay for the capacity you choose, whether you use it or not.

## Serverless

**Serverless** goes one step further. There are still servers, but you never see them or choose their size. A serverless service:

- scales automatically with demand, often all the way down to zero when nothing is happening;
- charges per request or per second of actual use, so idle time costs little or nothing;
- needs no patching, capacity planning or operating system work from you.

Examples on the three big clouds:

- **Functions**: AWS Lambda, Azure Functions, Cloud Run functions (formerly Cloud Functions).
- **Serverless containers**: Cloud Run, Azure Container Apps, Amazon ECS on AWS Fargate.
- **Serverless data**: Amazon DynamoDB in on-demand mode, BigQuery.

## Functions as a service

**Functions as a service** (FaaS) runs small pieces of code in response to **events**. An event might be a file uploaded to storage, an HTTP request, a message on a queue or a schedule. The platform starts a copy of your function, runs it, and stops it when the work is done. If a thousand events arrive at once, it runs many copies in parallel.

Think of a taxi you call per trip: there is no car to park and no driver to pay while you sleep.

## Trade-offs

Serverless is not free of costs or limits:

- **Limits**: functions have a maximum run time per call and a range of memory sizes. Check each provider's current documentation for the exact values.
- **Cold starts**: when a new copy starts after a quiet period, the first request waits a little longer.
- **Provider-specific designs**: event sources, permissions and deployment tools differ between clouds, so moving later takes work.
- **Cost at high steady load**: pay-per-use is cheap when traffic is spiky or low. For heavy traffic around the clock, reserved virtual machines can cost less.

## A quick decision guide

| Your need | A good starting point |
|---|---|
| Steady heavy load where you want full control | Virtual machines |
| A web app or API | A serverless container or a PaaS |
| Reacting to events, such as uploads or messages | Functions |
| A standard business tool, such as email or a CRM | SaaS |

## A worked example

A photo-sharing site lets users upload pictures. Each upload must be resized into a thumbnail.

- **On virtual machines**, the team runs a server all day waiting for uploads, patches it, and adds servers when traffic grows.
- **With a function**, each upload event starts the function, which creates the thumbnail and stops. At night, when nobody uploads, it runs zero copies and costs almost nothing. In the morning rush it runs many copies at once.

The website itself, a steady web app, could run on a serverless container platform, and the account database on a managed database service.

## Try it

1. Open the product pages for AWS Lambda, Azure Functions and Cloud Run functions.
2. For each, find the list of supported event sources, or triggers.
3. Find the pricing page and note which units it charges for (requests, compute time or both). Don't write down prices: they change.
4. Nothing was created, so there is nothing to clean up.

## Common mistakes

- Thinking serverless means no servers exist. They exist; the provider manages them.
- Assuming a managed service is serverless. Many managed services still bill for the size you pick, even when idle.
- Putting long-running jobs in functions and hitting the run-time limit.
- Ignoring cold starts for user-facing requests that must answer quickly.

## Key terms

- **Managed service**: software the provider runs, patches and backs up for you, with sizes you still choose.
- **Serverless**: a service with no servers to see or size, which scales automatically and bills by use.
- **Scale to zero**: running no copies at all when there is no work.
- **Functions as a service (FaaS)**: small pieces of code run in response to events.
- **Event**: something that happens, such as an upload or a request, that can start code.
- **Cold start**: the extra delay when a new copy of a function or container starts.
