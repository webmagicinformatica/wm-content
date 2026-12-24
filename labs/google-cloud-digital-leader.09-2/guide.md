# Lab: Deploy a container to Cloud Run and watch it scale

**Goal:** deploy a sample container to Cloud Run, see serverless scaling and revisions, and link it to your migration plan.

**Where and cost:** your own Google Cloud project with the free trial credit or billing, in the Google Cloud console. Cloud Run has a free tier; a few requests stay inside it. You set a budget alert first, so any spending is visible early. About 30 minutes.

**Before you start**

- You need a Google Cloud project with billing enabled (the free trial credit for new customers works). Check the current trial offer on the Google Cloud website.
- **Warning:** creating resources in a billed project can cost money. Follow the clean-up steps when you finish.

## Create a project and a budget

1. In the console (**console.cloud.google.com**), open the project picker at the top and select **New project**. Name it `cdl-cloud-run-lab` and select **Create**. Or use your existing trial project.
2. Open the navigation menu and go to **Billing** > **Budgets and alerts**. Select **Create budget**.
3. Name it `cdl-labs`. Under **Scope**, choose your project.
4. Under **Amount**, choose **Specified amount** and enter a small amount in your billing currency.
5. Under **Actions**, keep threshold rules at **50%**, **90%** and **100%** of actual spend, and keep **email alerts to billing admins and users** turned on. Select **Finish**.

A budget sends alerts; it doesn't stop spending on its own. That is why the clean-up step matters.

## Deploy the sample service

1. In the search bar, type `Cloud Run` and open it. Enable the API if asked.
2. Select **Deploy container** > **Service** (or **Create service**).
3. Choose **Deploy one revision from an existing container image**, and in **Container image URL** enter:

   ```text
   us-docker.pkg.dev/cloudrun/container/hello
   ```

4. **Service name:** `hello`. **Region:** a region near you.
5. Under **Authentication**, choose **Allow unauthenticated invocations** (it may be labelled **Allow public access**), so you can open it in a browser.
6. Select **Create**. Wait for the green tick.

Command-line fallback, in Cloud Shell:

```bash
gcloud run deploy hello \
  --image=us-docker.pkg.dev/cloudrun/container/hello \
  --region=REGION \
  --allow-unauthenticated
```

Replace `REGION` with the region you chose, for example `europe-west1`. The command prints a **Service URL** when it finishes.

## Use it and watch the metrics

1. On the service page, select the **URL** at the top. A page says the service is running.
2. Refresh it five to ten times.
3. Open the **Metrics** tab. Look at **Request count** and **Container instance count**. With no traffic, instances scale down, toward zero, so an idle service costs little or nothing.

## Create a new revision

1. Select **Edit and deploy new revision**.
2. Find the **Maximum number of instances** setting (under **Revision scaling** or the container's settings) and set it to `2`.
3. Select **Deploy**.
4. Open the **Revisions** tab. You see two revisions, and **100%** of traffic moved to the new one. Cloud Run keeps old revisions, so you could send traffic back.

## Write three lines

1. What you didn't have to manage: servers, operating systems, patching or scaling.
2. How you'd pay: for the resources used while handling requests, not for idle servers.
3. One workload from your migration table that could run here, for example the refactored customer website.

## Check your work

Your service answered at its URL, you saw its metrics and two revisions, and your notes answer the three questions.

## Clean up

1. In Cloud Run, select the `hello` service and select **Delete**. Confirm.
   Fallback: `gcloud run services delete hello --region=REGION`, using the region you deployed to.
2. If you created the project only for this lab and won't use it for the security and cost labs, go to **IAM and Admin** > **Settings** > **Shut down**. Otherwise keep the project and its budget.
