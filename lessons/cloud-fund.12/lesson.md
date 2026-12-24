# Serverless functions compared: AWS Lambda, Azure Functions and Cloud Run functions

A website lets users upload photos, and each photo needs a small thumbnail. Uploads come in bursts: hundreds at lunchtime, almost none at night. Keeping a server running all day to wait for them wastes money. A **serverless function** runs only when a photo arrives, and costs nothing while nothing happens.

## What a function is

A **function** is a small piece of code that runs when an **event** happens. You upload the code and say which event should start it. You never choose a server, patch an operating system or decide how many copies to run. The platform does the rest: it starts copies when events arrive, runs many in parallel when they arrive together, and stops them when the work is done.

Think of a motion-sensor light. It switches on when something happens, and costs nothing while the room is empty.

## The three services

| | AWS | Microsoft Azure | Google Cloud |
|---|---|---|---|
| Service | AWS Lambda | Azure Functions | Cloud Run functions |
| Notes | Works with many AWS event sources | Several hosting plans, including consumption-based plans | Formerly Cloud Functions; now part of Cloud Run |

Each supports popular languages such as Python, JavaScript (Node.js), Java and .NET; check each provider's page for the current list and versions.

## Triggers

A **trigger** is the event that starts a function. Common ones on all three clouds:

- **HTTP requests**: a function answers a web request or a webhook.
- **File uploads**: a new object in object storage, such as a photo in a bucket.
- **Messages**: a message on a queue or a topic.
- **Database changes**: a record is added or changed.
- **Schedules**: run every night at a set time, like a timer.

## Limits to know

Functions are built for short tasks, and each service sets limits. Check the provider's current documentation for the exact values, because they change and differ between plans.

- **Maximum run time** per call: measured in minutes, not hours, by default.
- **Memory sizes**: you choose from a range; processor power often grows with memory.
- **Cold starts**: when a new copy starts after a quiet period, the first request waits a little longer while the code loads.

## Pricing

Functions are usually billed on two things:

- the **number of requests**, or calls;
- the **compute time**, measured by how long each call runs and how much memory it was given.

Each provider includes a monthly free allowance, and there is nothing to pay while the function is idle. Check the pricing page for current amounts. Remember that other services the function uses, such as storage or logging, are billed separately.

## Good fits and poor fits

| Good fits | Poor fits |
|---|---|
| Resizing an uploaded image | A video encode that runs for hours |
| Answering a webhook from another service | A busy website with steady heavy traffic all day |
| A nightly clean-up job on a schedule | Work that needs a server to stay running and hold state |
| Processing messages from a queue | Very low-latency requests that can't tolerate a cold start |

For steady heavy traffic, a container platform or virtual machines can be cheaper and more predictable. A simple test: if the work is short, triggered by an event, and arrives unevenly, a function is worth a look.

## A worked example

The photo website builds its thumbnail feature with a function:

1. A user uploads `beach.jpg` to a storage bucket.
2. The upload creates an event, which triggers the function.
3. The function reads the photo, makes a small thumbnail and writes `beach-thumb.jpg` to a second bucket. Writing to a different bucket matters: if it wrote back to the same bucket, the new file would trigger the function again in a loop.
4. The function stops. At lunchtime, hundreds of copies run side by side; at night, none run and the bill does not grow.

The same design works on AWS Lambda with Amazon S3, on Azure Functions with Azure Blob Storage, and on Cloud Run functions with Cloud Storage.

## Try it

1. Open the documentation for AWS Lambda, Azure Functions or Cloud Run functions.
2. Find the list of triggers or event sources, and find the storage upload trigger.
3. Find the page of limits and note the maximum run time and memory range for the default plan.
4. Nothing was created, so there is nothing to clean up.

## Common mistakes

- Writing a function's output back to the bucket that triggers it, which creates a loop.
- Using functions for long jobs and hitting the run-time limit.
- Ignoring cold starts for requests where users are waiting.
- Assuming "nothing to pay when idle" covers storage, logs and other services too.

## Key terms

- **Function**: a small piece of code run by the platform when an event happens.
- **Event**: something that happens, such as an upload, a message or a request.
- **Trigger**: the link between an event source and a function.
- **Cold start**: the delay when a new copy of a function starts.
- **Compute time**: run time multiplied by the memory given, used for billing.
- **Free allowance**: the monthly amount of requests and compute time included at no charge.
