# Performance monitoring and Active Assist recommendations

Your service meets its SLO, but the monthly bill keeps rising and a few requests are slow at peak. Where do you look first? You need two kinds of information: how each service and agent is performing, and what Google Cloud has noticed about the resources you run. This page covers both.

## Four signals for every service

Application performance monitoring starts with the same four signals for every service:

- **Latency**: how long requests take. Look at the 95th or 99th percentile, not only the average.
- **Throughput**: how many requests per second the service handles.
- **Errors**: the share of requests that fail, for example HTTP 5xx responses.
- **Saturation**: how full the service is: CPU, memory, instance count against its maximum, or connections against a pool limit.

On Google Cloud you get most of these without extra code. Cloud Run, GKE and load balancers send request count, latency and error metrics to Cloud Monitoring. Saturation comes from CPU and memory utilisation and from the instance or replica count. Put the four signals for each service on one dashboard, and compare them before and after every change.

## Cloud Profiler: where the time goes

Metrics tell you that a service is slow or busy. **Cloud Profiler** tells you which functions use the CPU and memory. It samples running code in production with low overhead and shows the result as a **flame graph**: the widest bars are the functions that cost the most.

- It supports Go, Java, Node.js and Python. Profile types such as CPU time, wall time and heap depend on the language.
- You add a small agent library to the app and start it when the app starts.
- The service's identity needs the **Cloud Profiler Agent** role (`roles/cloudprofiler.agent`).
- You can compare profiles between two versions to see whether a release made a function slower.

For a Python service the start-up code is short:

```python
import googlecloudprofiler

googlecloudprofiler.start(service="hello-devops", service_version="v4")
```

Use Profiler when a service needs more CPU than it should, or when right-sizing shows memory you can't explain.

## Performance of agents

An AI agent is a service whose requests have several steps: model calls and tool calls. The same signals apply per step:

- **Step latency**: time spent in each model call and each tool call. A trace with one span per step shows this directly.
- **Tool errors**: failed or retried tool calls, which add latency and tokens.
- **Tokens per request**: input and output tokens. Tokens drive both latency and cost.

Emit these with OpenTelemetry traces and metrics, as you would for any other service, and watch them on the same dashboard as the agent's error rate.

## Active Assist and the Recommender

**Active Assist** is Google Cloud's set of tools that analyse your usage and suggest improvements. The engine behind it is the **Recommender** service. Each **recommender** looks at one kind of resource and produces:

- **Insights**: observations based on usage, such as "this VM's CPU stayed low" or "this role's permissions were not used in the last 90 days".
- **Recommendations**: an action to take, with its expected impact, such as a cost saving or a security improvement.

Recommendations fall into categories:

| Category | Example |
|---|---|
| Cost | Delete an idle VM, an idle disk or an unused external IP address; change a machine type |
| Security | Replace a broad IAM role with a smaller one |
| Performance | Move an overloaded VM to a larger machine type |
| Reliability | Act on risks before they cause an outage |
| Manageability | Keep resources and projects tidy and easier to run |

There is also a sustainability category. Check the current documentation for the full list of recommenders.

## Where you find them

- The **Recommendation Hub** in the console groups recommendations for your project or organization by category, with the estimated impact of each.
- Many resource pages show recommendations in context, for example a column in the VM instances list.
- The `gcloud recommender` commands and the Recommender API let you list them and record what you did, so you can build reports or automation.

A recommendation has a **state**: active, claimed (someone is working on it), succeeded, failed or dismissed. Recording the state keeps the list honest, so the team doesn't review the same idea every week.

## Worked example: an idle VM

A team left a test VM running in `us-central1-a`. The idle VM recommender notices low CPU and network use and suggests stopping or deleting it, with a monthly saving.

1. List the recommendations for that zone:

```bash
gcloud recommender recommendations list \
  --project=$PROJECT_ID --location=us-central1-a \
  --recommender=google.compute.instance.IdleResourceRecommender
```

2. Note the recommendation ID and its `etag`, then claim it while you check with the owner:

```bash
gcloud recommender recommendations mark-claimed REC_ID \
  --project=$PROJECT_ID --location=us-central1-a \
  --recommender=google.compute.instance.IdleResourceRecommender \
  --etag=ETAG
```

3. After you stop or delete the VM, run `mark-succeeded` the same way. If the VM is needed, run `mark-dismissed` instead.

## Try it

This only reads data and costs nothing.

1. In the console, search for **Recommendations** and open the Recommendation Hub for your lab project. A new project may show none yet.
2. In Cloud Shell, list IAM recommendations, which are global:

```bash
gcloud recommender recommendations list \
  --project=$PROJECT_ID --location=global \
  --recommender=google.iam.policy.Recommender
```

3. List IAM insights the same way with `gcloud recommender insights list --insight-type=google.iam.policy.Insight`, adding the same project and location flags.
4. Nothing was created, so there is nothing to clean up.

## Exam tips

- "Find idle or oversized resources across many projects" points to **Active Assist recommendations**, not a custom script.
- "Which function uses the CPU in production" points to **Cloud Profiler**; metrics alone can't answer it.
- Recommendations come with an estimated impact. Review them, then record the outcome by claiming, completing or dismissing them.
- For agents, measure latency per step, tool errors and tokens per request, not just the overall response time.

## Key terms

- **Saturation**: how close a resource is to its limit.
- **Cloud Profiler**: continuous, low-overhead CPU and memory profiling of production code.
- **Flame graph**: a chart of where code spends its time, widest bars first.
- **Recommender**: the service behind Active Assist that produces insights and recommendations.
- **Insight**: an observation from usage data that may lead to a recommendation.
- **Recommendation state**: active, claimed, succeeded, failed or dismissed.
