# Event-driven apps: Cloud Run functions, Cloud Run jobs, Pub/Sub and Eventarc

A photo site needs a thumbnail every time someone uploads a picture, and a report needs rebuilding every night. You could run a server that checks the bucket every minute and waits for midnight, but it would sit idle most of the time. In an **event-driven** design, nothing runs until something happens. Events are like doorbells: nothing moves until someone rings, then exactly the right person answers.

## Cloud Run functions

**Cloud Run functions** (formerly Cloud Functions) lets you deploy a single function, a small piece of code, without building a container yourself. Behind the scenes it is built into a container and **runs as a Cloud Run service**, so it shares Cloud Run's scaling, billing and settings.

You can deploy with `gcloud functions deploy`, or with `gcloud run deploy --source` and the `--function` flag, which names the function to run.

There are two kinds of trigger:

- **HTTP functions** answer HTTP requests, such as a webhook.
- **Event-driven functions** run when an event occurs, such as a file upload. Events arrive in the **CloudEvents** format, an open standard that describes the event's source, type and data.

## Eventarc: routing events

**Eventarc** routes events from over a hundred Google Cloud sources to a destination. Common sources:

- **Cloud Storage**: an object is finalized (uploaded), deleted or archived.
- **Pub/Sub**: a message is published to a topic.
- **Cloud Audit Logs**: an API call is recorded, for example a VM is created.

Destinations include Cloud Run services and functions, GKE services and **Workflows**. You create an **Eventarc trigger** with **event filters** (which events) and a **service account** that has permission to invoke the destination.

## Pub/Sub push to Cloud Run

Pub/Sub can deliver messages to Cloud Run with a **push subscription**: it sends each message as an HTTPS request to the service's URL, signed with a service account's identity.

- If the service doesn't return success, Pub/Sub **retries**.
- After a set number of failed attempts, a message can go to a **dead-letter topic**, so one bad message doesn't block the rest.
- Because a message can be delivered more than once, write **idempotent** handlers: processing the same message twice must give the same result.

## Cloud Run jobs

A **Cloud Run job** runs containers that do their work and **exit**, rather than waiting for requests.

- A job execution can run several **tasks in parallel**. Each task gets the environment variable `CLOUD_RUN_TASK_INDEX` (0, 1, 2 ...) so it can pick its share of the work, plus `CLOUD_RUN_TASK_COUNT`.
- Failed tasks can be **retried** up to a limit you set.
- **Cloud Scheduler** can start a job on a schedule, such as every night at 02:00.

## Orchestrating more steps

- **Workflows** runs a series of steps in order, calling services and APIs, with conditions, retries and waits.
- **Cloud Tasks** queues individual pieces of work and delivers them to a handler at a controlled rate.

## Worked example

A photo is uploaded to `gs://example-uploads-2731`. Eventarc sees the **object finalized** event and invokes the function `make-thumbnail`. The function writes the thumbnail and publishes a message to the Pub/Sub topic `thumbnails`. A push subscription delivers it to the Cloud Run service `notify`, which emails the user. Every night at 02:00, Cloud Scheduler starts the job `rebuild-report`, which runs five parallel tasks, each handling a fifth of the data by its task index.

```bash
gcloud functions deploy make-thumbnail --gen2 --runtime=python312 \
    --region=us-central1 --source=. --entry-point=handler \
    --trigger-bucket=example-uploads-2731

gcloud pubsub subscriptions create notify-push --topic=thumbnails \
    --push-endpoint=https://notify-example.a.run.app/ \
    --dead-letter-topic=thumbnails-dead --max-delivery-attempts=5

gcloud run jobs create rebuild-report --region=us-central1 \
    --image=us-central1-docker.pkg.dev/my-project/apps/report:v1 --tasks=5
gcloud run jobs execute rebuild-report --region=us-central1
```

`--trigger-bucket` creates the Eventarc trigger for new objects in that bucket. Replace the push endpoint with your service's real URL.

## Try it

1. Create a topic: `gcloud pubsub topics create demo-events`.
2. Create a job from Google's sample image: `gcloud run jobs create demo-job --image=us-docker.pkg.dev/cloudrun/container/job:latest --tasks=3 --region=us-central1`.
3. Run it: `gcloud run jobs execute demo-job --region=us-central1`, then open **Cloud Run > Jobs** in the console and look at the three tasks and their logs.
4. In the console, open **Eventarc > Triggers > Create trigger** and look at the list of event providers, without saving.
5. Clean up: `gcloud run jobs delete demo-job --region=us-central1` and `gcloud pubsub topics delete demo-events`.

## Exam tips

- React to a Cloud Storage upload or an audit log entry: an Eventarc trigger (or a function with an event trigger).
- Run-to-completion batch work, possibly in parallel and on a schedule: Cloud Run jobs with Cloud Scheduler.
- Messages that keep failing: a dead-letter topic; duplicates: idempotent handlers.
- Multi-step orchestration: Workflows; rate-controlled queued work: Cloud Tasks.

## Key terms

- **Event-driven**: code runs in response to events rather than on a timer or loop.
- **CloudEvents**: an open format for describing events.
- **Eventarc trigger**: a rule that routes matching events to a destination.
- **Push subscription**: Pub/Sub delivers messages as HTTPS requests.
- **Dead-letter topic**: where undeliverable messages go.
- **Idempotent**: safe to run more than once with the same result.
