# Lab: Deploy a container to Cloud Run and watch it scale to zero

## Goal

Deploy a ready-made container image to Cloud Run with one command, open it in your browser, and see in the metrics how Cloud Run starts instances for requests and goes back to zero when traffic stops.

## Where and cost

- **Where:** your own Google Cloud account (the free trial works), in the Google Cloud console and Cloud Shell in your browser.
- **Time:** about 20 minutes.
- **Cost:** Cloud Run charges for request time and has a monthly free allowance; a few test requests stay well inside it. Check the Cloud Run pricing page for the current free allowance. The service costs nothing while it has no traffic.

## Before you start

Use the project `cloudfund-labs-<initials>` from the earlier lab, linked to your trial billing account.

## 1. Open Cloud Shell in your project

1. In the Google Cloud console, select `cloudfund-labs-<initials>` in the project picker at the top.
2. Select **Activate Cloud Shell** (the terminal icon at the top right) and wait for the prompt.
3. Check the project:

```bash
gcloud config get-value project
```

It should print your project ID. If not, run `gcloud config set project <your-project-id>`.

## 2. Enable Cloud Run and deploy

4. Enable the Cloud Run API (this takes up to a minute):

```bash
gcloud services enable run.googleapis.com
```

5. Deploy Google's public sample image as a service named `hello`:

```bash
gcloud run deploy hello \
  --image=us-docker.pkg.dev/cloudrun/container/hello \
  --region=us-central1 \
  --allow-unauthenticated
```

6. If asked to enable other APIs, answer `y`. When it finishes, it prints a **Service URL** ending in `.run.app`.

You gave Cloud Run only a container image. You did not create a server, choose a machine size or set up a load balancer: Cloud Run did that for you.

If your organization's policy blocks public services, the deploy prints an error about `allUsers`. In that case deploy again without `--allow-unauthenticated`, then run `gcloud run services proxy hello --region=us-central1` and open the local address Cloud Shell offers through **Web Preview**.

## 3. Open the service and look at it in the console

7. Open the Service URL in a new tab. You should see the sample page saying the service is running.
8. Refresh the page five or six times to send a few requests.
9. In the console, open the navigation menu > **Cloud Run**, then select the service **hello**.
10. Look at the tabs:
    - **Metrics:** request count, request latency and **container instance count**.
    - **Revisions:** one revision, `hello-00001-...`, receiving 100% of traffic.
    - **Logs:** one line per request you sent.
11. Wait about 15 minutes without opening the URL, then look at **Metrics** again. The instance count falls back to zero. Open the URL once more: the first request may be a little slower while a new instance starts (a cold start).

## Check your work

- The `hello` service URL shows the sample page.
- In Cloud Run, the service shows its revision and its metrics, including requests you sent.

## Clean up

Delete the service:

```bash
gcloud run services delete hello --region=us-central1
```

Answer `y`. Keep the project for later labs, or delete the whole project from **IAM & Admin > Settings > Shut down** if you are finished with Google Cloud.
