# Lab: Test with the Pub/Sub emulator, then deploy the real topic with Terraform

**Goal:** develop against the Pub/Sub emulator with no cloud resources, then create the real topic and subscription with Terraform and run the same code against them.

**Where and cost:** your `pca-lab` project, in Cloud Shell (two tabs). About 30 minutes. The emulator is free; a real topic with a few messages falls within Pub/Sub's free monthly allowance.

**Before you start:** continue in the project from the earlier labs. Terraform and Python are already installed in Cloud Shell.

```bash
export PROJECT=$(gcloud config get-value project)
mkdir -p ~/pubsub-lab && cd ~/pubsub-lab
```

## Start the emulator

1. In the first Cloud Shell tab, start the emulator:

   ```bash
   gcloud beta emulators pubsub start --project=local-test
   ```

   If gcloud asks to install the Pub/Sub emulator component, answer `Y` (on some Cloud Shell images it tells you to run `sudo apt-get install google-cloud-cli-pubsub-emulator` instead; run that, then start again). When it prints `Server started, listening on 8085`, leave this tab running.
2. Open a second tab (the **+** in the Cloud Shell toolbar), go to the lab folder and point client libraries at the emulator:

   ```bash
   cd ~/pubsub-lab
   $(gcloud beta emulators pubsub env-init)
   echo $PUBSUB_EMULATOR_HOST
   ```

   It prints `localhost:8085`. While this variable is set, the client library talks to the emulator, not Google Cloud.

## Run a script against the emulator

3. Install the Python client:

   ```bash
   python3 -m venv ~/venv && . ~/venv/bin/activate
   pip install --quiet google-cloud-pubsub
   ```

4. Create `demo.py`. It creates the topic and subscription unless told to skip, publishes one message and pulls it:

   ```bash
   cat > demo.py <<'PY'
   import os, sys
   from google.cloud import pubsub_v1

   project = os.environ.get("PROJECT_FOR_DEMO", "local-test")
   create = "--no-create" not in sys.argv
   publisher = pubsub_v1.PublisherClient()
   subscriber = pubsub_v1.SubscriberClient()
   topic = publisher.topic_path(project, "orders")
   sub = subscriber.subscription_path(project, "orders-sub")

   if create:
       publisher.create_topic(name=topic)
       subscriber.create_subscription(name=sub, topic=topic)

   publisher.publish(topic, b"order 1001 created").result()
   for attempt in range(5):  # a single pull can come back empty
       resp = subscriber.pull(subscription=sub, max_messages=1, timeout=30)
       for m in resp.received_messages:
           print("received:", m.message.data.decode())
           subscriber.acknowledge(subscription=sub, ack_ids=[m.ack_id])
       if resp.received_messages:
           break
   PY
   python3 demo.py
   ```

   It prints `received: order 1001 created`. Nothing was created in Google Cloud.

## Stop the emulator

5. In the first tab, press **Ctrl+C** to stop the emulator. In the second tab, unset the variable so clients use the real service again:

   ```bash
   unset PUBSUB_EMULATOR_HOST
   ```

## Create the real resources with Terraform

6. Create `main.tf`:

   ```bash
   cat > main.tf <<'TF'
   terraform {
     required_providers {
       google = { source = "hashicorp/google" }
     }
   }

   variable "project" { type = string }

   provider "google" {
     project = var.project
   }

   resource "google_pubsub_topic" "orders" {
     name = "orders"
   }

   resource "google_pubsub_subscription" "orders_sub" {
     name  = "orders-sub"
     topic = google_pubsub_topic.orders.id
     ack_deadline_seconds = 20
   }
   TF
   ```

7. Initialise, plan and apply:

   ```bash
   gcloud services enable pubsub.googleapis.com
   terraform init
   terraform plan -var="project=$PROJECT"
   terraform apply -var="project=$PROJECT" -auto-approve
   ```

   The plan shows `2 to add`; apply ends by reporting that 2 resources were added. In the console, **Pub/Sub > Topics** now lists `orders`.

## Run the same script against the real topic

8. Run the script against your project, skipping the create steps because Terraform owns those resources:

   ```bash
   PROJECT_FOR_DEMO=$PROJECT python3 demo.py --no-create
   ```

   It prints `received: order 1001 created` again, this time through the real Pub/Sub service. The code didn't change; only the environment did.

## Check your work

- The script worked against the emulator (step 4) and against the real topic (step 8).
- `terraform state list` shows `google_pubsub_topic.orders` and `google_pubsub_subscription.orders_sub`.

## Clean up

```bash
terraform destroy -var="project=$PROJECT" -auto-approve
cd ~ && rm -rf ~/pubsub-lab
```

`terraform destroy` reports `2 destroyed`.
