# A troubleshooting playbook: infrastructure, pipelines, applications, observability and latency

Two engineers get the same alert. One opens ten console pages at random and guesses. The other follows the same short method every time and finds the cause in minutes. Troubleshooting is a skill you can practise, and a fixed playbook makes it calm and repeatable.

## The method

1. **Scope**: who is affected, which service, which region, since when? Is it everyone or one customer?
2. **Recent changes**: what was deployed, configured or granted just before it started? Check Cloud Deploy and Cloud Build history and Cloud Audit Logs.
3. **Signals**: read the metrics, logs and traces for the affected service around the start time.
4. **Hypothesis**: state one possible cause in a sentence.
5. **Test**: look for evidence that would prove it wrong; change one thing at a time.
6. **Mitigate**: when users are hurting, restore service first (roll back, drain traffic, add capacity), then keep finding the cause.

The rest of this page lists the usual causes for the five kinds of issue, and the page to open first for each.

## Infrastructure issues

| Symptom | Likely cause | Open first |
|---|---|---|
| "Quota exceeded" or resources won't create | Quota or system limit | **IAM & Admin > Quotas & System Limits** |
| `PERMISSION_DENIED` (403) | Missing IAM role, deny policy or organization policy | Audit logs, then **Policy Troubleshooter** |
| Timeouts between services | Firewall rule, route or DNS | **Network Intelligence Center > Connectivity Tests** |
| Pods evicted, nodes `NotReady` | Node memory or disk pressure | GKE node conditions, `kubectl describe node` |

## CI/CD pipeline issues

- **Build fails on permissions**: the build's service account lacks a role, such as Artifact Registry Writer to push the image or Logs Writer to write build logs. The build log names the failing step; grant the role to that service account, not to yourself.
- **Deploy fails on permissions**: the Cloud Deploy execution service account needs roles on the target, such as Cloud Run Developer, plus Service Account User on the runtime service account.
- **Image pull errors** (`ImagePullBackOff` on GKE, or Cloud Run reporting the image can't be found): wrong image path or tag, or the runtime's service account can't read the repository.
- **Failed verification**: a Cloud Deploy verify job or canary check failed; read its logs before retrying.

## Application issues

- **Crash loops**: a container that starts and exits repeatedly (`CrashLoopBackOff` on GKE; a Cloud Run revision that fails to start and listen on `$PORT`). Read the container's last log lines: a missing environment variable, secret or dependency is common.
- **OOM kills**: the container used more memory than its limit and was killed (exit code 137 on GKE). Raise the limit or fix the leak.
- **Error spike after a release**: compare the error rate by revision. If only the new revision fails, roll back first, then debug.

## Observability issues

When the problem is that you can't see anything:

- **No logs or metrics from a VM**: the Ops Agent isn't installed or running, or the VM's service account lacks Logs Writer and Monitoring Metric Writer.
- **Logs disappeared**: an exclusion filter on the `_Default` sink, or a changed sink filter.
- **Can't see logs others can see**: your IAM role or log view access.
- **Some traces missing**: sampling, or a service that drops the trace header.

## Performance and latency issues

- **The slow span**: open the trace waterfall and find the longest span.
- **Cold starts**: the first requests to a new Cloud Run instance are slow while it starts. Set minimum instances, use startup CPU boost and keep start-up work small.
- **Saturation**: CPU, memory, connections or concurrency at their limit. Scale out, raise limits or reduce concurrency per instance.
- **Regional distance**: users far from the region; serve from a closer region or use a global load balancer and caching.

## Worked example

After a Friday release, users report slow pages and some errors. **Scope**: one Cloud Run service in one region, all users. **Changes**: a new revision at 16:02. **Signals**: errors only on the new revision, and p95 latency up from 300 ms to 2 s. **Hypothesis**: the new code calls a slow external API on every request. **Test**: the trace waterfall shows a 1.6 s span to that API on every request. **Mitigate**: send 100% of traffic back to the previous revision, then add caching in the next release and record it in the postmortem.

## Try it

1. Open **IAM & Admin > Quotas & System Limits** in a project and filter for Cloud Run.
2. Open **Logging > Logs Explorer** and query `protoPayload.status.code=7` to find permission-denied audit entries.
3. On a Cloud Run service, open the **Revisions** tab and the **Metrics** tab and compare request counts by revision.
4. Clean up: nothing was created.

## Exam tips

- Look for the recent change first; when a release caused it, the best first action is usually a rollback.
- A build that fails on permissions needs a role on the build's service account.
- Missing VM logs: Ops Agent and its service account roles.
- Latency on first requests after scale-up: cold starts, fixed with minimum instances.
- Errors only on one revision or node point to that revision or node, not the whole platform.

## Key terms

- **Mitigation**: restoring service before the root cause is fixed.
- **Crash loop**: a container that starts and exits repeatedly.
- **OOM kill**: a process stopped for using more memory than its limit.
- **Cold start**: the delay while a new instance starts.
- **Saturation**: a resource at its limit.
