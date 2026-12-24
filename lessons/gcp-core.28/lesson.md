# Cloud Run services: deploy, revisions, traffic splitting and autoscaling

You have a new version of your API ready. Deploying it to every user at once feels risky: if it has a bug, everyone sees it. Cloud Run lets you deploy the new version without sending it any traffic, test it at its own URL, give it ten percent of users, and move everyone across only when you are confident. If something goes wrong, you route traffic back in seconds.

## What Cloud Run runs

**Cloud Run** runs **stateless containers** on Google's infrastructure, with no servers or clusters to manage. Your container must listen for requests on the port given in the `PORT` environment variable (8080 by default).

Cloud Run has three kinds of resource:

- **Services** for request-driven work: web apps and APIs that answer HTTP requests. Each service gets a stable HTTPS URL.
- **Jobs** for tasks that run to completion, such as a nightly export.
- **Worker pools** for always-on work that pulls from a queue rather than receiving requests.

## Deploying and revisions

```bash
gcloud run deploy hello \
    --image=us-central1-docker.pkg.dev/my-project/apps/hello:v1 \
    --region=us-central1
```

You can also deploy straight from source with `gcloud run deploy hello --source . --region=us-central1`; Cloud Build builds the image for you and stores it in Artifact Registry.

Every deploy creates a new **revision**: an **immutable** snapshot of the image and its settings. Revisions are like saved versions of a document. You never change a revision; you create a new one, and the old ones stay available.

## Traffic splitting

By default, a new revision receives 100% of the traffic as soon as it is ready. For a safer rollout:

1. Deploy with `--no-traffic` and a **tag**. The tag gives the revision its own URL, so you can test it while users still reach the old one.
2. Send a small share of traffic to it.
3. Move all traffic once you are happy.

```bash
gcloud run deploy hello --image=us-central1-docker.pkg.dev/my-project/apps/hello:v2 \
    --region=us-central1 --no-traffic --tag=green
gcloud run services update-traffic hello --region=us-central1 --to-tags=green=10
gcloud run services update-traffic hello --region=us-central1 --to-latest
```

You can also route by revision name with `--to-revisions=REVISION=PERCENT`. To **roll back**, route 100% of traffic to an earlier revision. No rebuild is needed.

## Autoscaling

Cloud Run adds and removes **instances** (copies of your container) as requests arrive.

- It scales **to zero** when there is no traffic, unless you set **minimum instances**.
- **Maximum instances** caps how far it scales; the default limit is 100.
- **Concurrency** is how many requests one instance handles at once; the default is 80. Lower it for heavy requests, raise it for light ones.
- **Minimum instances** keep some instances warm to avoid **cold starts**, the delay while a new instance starts. Warm instances cost money even when idle.
- You also set **CPU**, **memory** and a **request timeout** per service.

```bash
gcloud run services update hello --region=us-central1 \
    --min-instances=1 --max-instances=20 --concurrency=40
```

## Billing

- **Request-based billing**: CPU is allocated only while requests are being handled, and you pay for that time. Good for typical APIs.
- **Instance-based billing**: CPU is always allocated while an instance exists, and you pay for the instance's whole lifetime. Good for background work inside a service.

Check the current pricing page for rates and the free tier.

## Access, identity and configuration

- **Public**: `--allow-unauthenticated` lets anyone call the service, for websites and public APIs.
- **Private**: callers need the **Cloud Run Invoker** role and must send an identity token.
- **Ingress settings** limit where requests may come from: all, internal only, or internal plus a load balancer.
- The **service identity** is the service account the container runs as. Give each service its own service account with only the roles it needs.
- **Environment variables** pass configuration; **secrets** come from **Secret Manager**, for example `--set-secrets=DB_PASSWORD=db-password:latest`.

## Networking

- **Direct VPC egress** (or a Serverless VPC Access connector) lets a service reach private IPs in your VPC network, such as a Cloud SQL private IP.
- **Custom domains** are usually set up through an external Application Load Balancer with a serverless network endpoint group.

## Worked example

A team runs `hello` at revision 1. They deploy version 2 with `--no-traffic --tag=green`, test the green URL, then move 10% of traffic to it and compare error rates for the two revisions in the service's metrics. Errors stay low, so they move 100% with `--to-latest`. A week later, a bug appears in version 2; they route 100% back to revision 1 in one command while they fix it.

## Try it

1. Deploy Google's sample container: `gcloud run deploy hello --image=us-docker.pkg.dev/cloudrun/container/hello --region=us-central1 --allow-unauthenticated`.
2. Open the URL it prints.
3. Deploy again with an environment variable, `--update-env-vars=COLOR=blue --no-traffic --tag=blue`, and open the tagged URL shown in the console's **Revisions** tab.
4. Split traffic: `gcloud run services update-traffic hello --region=us-central1 --to-tags=blue=50`.
5. Clean up: `gcloud run services delete hello --region=us-central1`.

## Exam tips

- Each deploy creates an immutable revision; roll back by routing traffic to an earlier one.
- Test a new version safely with `--no-traffic` and `--tag`, then shift a percentage.
- Avoid cold starts with minimum instances; cap cost with maximum instances.
- Private services need callers with the Cloud Run Invoker role.

## Key terms

- **Revision**: an immutable version of a service's image and settings.
- **Traffic splitting**: dividing requests between revisions by percentage.
- **Concurrency**: requests handled at once by one instance.
- **Cold start**: the delay while a new instance starts.
- **Service identity**: the service account a service runs as.
