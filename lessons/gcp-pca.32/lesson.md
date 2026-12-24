# Developer tools: Cloud Shell Editor, Cloud Code and local emulators

A developer writes a service that publishes messages to Pub/Sub and stores records in Firestore. Every test run against the real services costs a little money, leaves test data behind and collides with a colleague's test in the same project. Setting up a laptop with the right tools takes a day. Google Cloud's developer tools fix both problems: ready-made environments for working with Google Cloud, and local **emulators** that let you test without touching real resources.

## Cloud Shell and Cloud Shell Editor

**Cloud Shell** is a browser-based terminal on a temporary virtual machine, already signed in as you. It comes with `gcloud`, `kubectl`, Terraform, Git, Docker and common language runtimes, and gives you **5 GB of persistent home directory** storage. Anything outside your home directory is lost when the session ends.

**Cloud Shell Editor** is a code editor in the same browser tab, based on Code OSS, so you can edit files in your home directory without installing anything. It suits quick changes, demos and tutorials.

## Cloud Code

**Cloud Code** is a set of extensions for **VS Code** and **JetBrains** IDEs, such as IntelliJ. It helps you:

- create, run and debug applications for **Kubernetes** and **Cloud Run**, including running them locally;
- browse Google Cloud resources and APIs from the IDE;
- use **Gemini Code Assist** for code completion, generation and explanations.

## The SDK command-line tools

The Google Cloud CLI includes:

| Tool | Use |
|---|---|
| `gcloud` | Most Google Cloud services; `gcloud storage` for Cloud Storage |
| `bq` | BigQuery: queries, datasets, tables, loads |
| `gsutil` | The older Cloud Storage tool; still works and still appears in exam material, but `gcloud storage` is recommended |

## Emulators

Emulators are local programs that imitate a Google Cloud service's API. You start them with `gcloud emulators` or `gcloud beta emulators` (check the reference for each one):

| Service | Command | Environment variable |
|---|---|---|
| Pub/Sub | `gcloud beta emulators pubsub start` | `PUBSUB_EMULATOR_HOST` |
| Firestore | `gcloud emulators firestore start` | `FIRESTORE_EMULATOR_HOST` |
| Bigtable | `gcloud beta emulators bigtable start` | `BIGTABLE_EMULATOR_HOST` |
| Spanner | `gcloud emulators spanner start` | `SPANNER_EMULATOR_HOST` |
| Datastore | `gcloud beta emulators datastore start` | `DATASTORE_EMULATOR_HOST` |

Google Cloud client libraries check these environment variables. When one is set, the library sends requests to the emulator instead of the real service, so the **same code** runs against both. The `env-init` command prints the right variable for you.

### Why use them

- **Fast**: no network round trips to Google Cloud.
- **No cost**: nothing is billed.
- **No shared state**: each developer or test run gets a clean, private copy.
- Good for unit tests and CI pipelines.

### Their limits

- They do not enforce **IAM**, so permission problems appear only against the real service.
- They do not reproduce real **performance**, quotas or scaling.
- Some features are missing or behave differently, and data is usually lost when the emulator stops.
- Always run integration tests against a real test project before release.

## Cloud Workstations

**Cloud Workstations** gives developers managed development environments that run on Google Cloud, inside your own VPC. Administrators define a configuration (machine type, container image with tools, IDE), and developers start a workstation from it and connect through the browser or a local IDE. Code stays on Google Cloud rather than on laptops, which helps security and makes onboarding quick.

## Worked example: same code, two targets

A test publishes a message to a topic. Locally, it runs against the emulator. In the test project, it runs against the real topic. Only one environment variable changes.

```bash
# Terminal 1
gcloud beta emulators pubsub start --project=demo-project

# Terminal 2
$(gcloud beta emulators pubsub env-init)
python3 publish_test.py

# Real service: remove the variable and use a real project
unset PUBSUB_EMULATOR_HOST
python3 publish_test.py
```

## Try it

1. Open Cloud Shell and start the Pub/Sub emulator: `gcloud beta emulators pubsub start --project=demo-project`. Install the component if prompted.
2. In a second Cloud Shell tab, run `$(gcloud beta emulators pubsub env-init)` and `echo $PUBSUB_EMULATOR_HOST`.
3. Install the client in a virtual environment (`python3 -m venv ~/venv && . ~/venv/bin/activate && pip install google-cloud-pubsub`), then run:

```bash
python3 - <<'PY'
from google.cloud import pubsub_v1
pub = pubsub_v1.PublisherClient()
topic = pub.topic_path("demo-project", "demo-topic")
pub.create_topic(name=topic)
print(pub.publish(topic, b"hello").result())
PY
```

4. You see a message ID, and no real topic exists in any project.
5. Clean up: press Ctrl+C in the first tab to stop the emulator and run `unset PUBSUB_EMULATOR_HOST`.

## Exam tips

- "Test without cost or shared state" points to the emulators plus an environment variable.
- Emulators don't enforce IAM; still test against a real project before release.
- "Managed, secure developer environments with code kept off laptops" is Cloud Workstations.
- Prefer `gcloud storage` over `gsutil` for new scripts.

## Key terms

- **Emulator:** a local imitation of a Google Cloud service's API.
- **Cloud Shell:** a browser terminal with tools and 5 GB of persistent home storage.
- **Cloud Code:** IDE extensions for Kubernetes and Cloud Run development.
- **Cloud Workstations:** managed developer environments on Google Cloud.
