# Final review: operating the solution and configuring access

The last two exam sections, ensuring successful operation and configuring access and security, are about half of the marks. Their questions often show a task and ask for the command, the console page or the role that does it. This checklist pairs each task with the `gcloud` command group behind it. Tick each line you could carry out from memory.

## The command groups to recognise

| Group | What it manages |
|---|---|
| `gcloud compute` | VMs, disks, snapshots, images, networks, firewalls, routes, addresses |
| `gcloud container` | GKE clusters and node pools |
| `gcloud run` | Cloud Run services, revisions and jobs |
| `gcloud functions` | Cloud Run functions |
| `gcloud storage` | Buckets and objects |
| `gcloud sql` | Cloud SQL instances, backups and replicas |
| `gcloud iam` | Service accounts, roles, workload identity pools |
| `gcloud projects` | Projects and their IAM policies |
| `gcloud logging` | Logs, sinks, buckets and log-based metrics |
| `gcloud monitoring` | Dashboards and some alerting resources |

## Compute operations

- **SSH**: `gcloud compute ssh VM --tunnel-through-iap` reaches a VM with no external IP through IAP; allow IAP's source range in the firewall. OS Login ties SSH access to IAM.
- **Snapshots and images**: `gcloud compute snapshots create` or `gcloud compute disks snapshot`; a **snapshot schedule** is a resource policy attached to a disk; `gcloud compute images create --source-disk` makes an image for new VMs.
- **Node pools**: `gcloud container node-pools create`, `update` and `delete`, with `--enable-autoscaling --min-nodes --max-nodes`.
- **Pod autoscaling**: the **HPA** adds Pods on a metric (`kubectl autoscale deployment web --cpu=60% --min=2 --max=10`); the **VPA** adjusts requests. In **Autopilot**, you pay for Pod resource requests, so set them carefully.
- **Cloud Run**: `gcloud run deploy` creates a new revision; `--no-traffic` deploys without sending users; `gcloud run services update-traffic --to-revisions=REV=10` splits traffic; `--min-instances`, `--max-instances` and `--concurrency` tune autoscaling.
- **Accelerators**: attach GPUs to Compute Engine VMs, GKE node pools or Cloud Run services.
- **AI and developer tools**: deploy agents to **Agent Runtime** on Gemini Enterprise Agent Platform; run notebooks in **Agent Platform Workbench** or BigQuery; give developers **Cloud Workstations**.

## Data operations

- **Lifecycle rules**: `gcloud storage buckets update gs://BUCKET --lifecycle-file=rules.json` to change class or delete by age.
- **Signed URLs**: `gcloud storage sign-url` gives time-limited access to one object without an account.
- **Queries**: `bq query`, `gcloud spanner databases execute-sql`, `cbt`, and `psql` or `mysql` for Cloud SQL and AlloyDB.
- **Backups and restores**: `gcloud sql backups create` and `restore`; point-in-time recovery for Cloud SQL, AlloyDB, Spanner and Firestore; restores of AlloyDB, Spanner, Firestore and Bigtable create a new resource.
- **Job status**: `bq ls -j`, `bq show -j`, `gcloud dataflow jobs list`; drain a streaming job to stop it without losing data.
- **Database Center** for fleet health; **CMEK** by granting the product's service agent the encrypter and decrypter role on the Cloud KMS key; the **Pricing Calculator** for estimates.

## Network operations

- `gcloud compute networks subnets expand-ip-range` (grow only).
- `gcloud compute addresses create` for static IPs; release unused external ones.
- `gcloud compute routes create` with a next hop, priority and tags.
- **Cloud DNS**: `gcloud dns managed-zones create` and `gcloud dns record-sets create`; private zones for internal names.
- **Cloud NAT**: `gcloud compute routers nats create` gives VMs without external IPs outbound internet access.
- **Firewalls**: `gcloud compute firewall-rules create`, or rules in Cloud NGFW network firewall policies.

## Monitoring and logging

- **Alerts**: alerting policies on resource metrics, with notification channels.
- **Custom metrics** from applications (for example with OpenTelemetry) and **log-based metrics** (`gcloud logging metrics create`).
- **Audit logs**: Admin Activity logs are always on; Data Access logs must be turned on for most services. **VPC Flow Logs** are set per subnet or per network, and **firewall rules logging** per rule.
- **Routing**: `gcloud logging sinks create` to BigQuery, Cloud Storage, Pub/Sub or a log bucket; **log buckets** set retention and location; **Observability Analytics** queries logs with SQL.
- **Agents and Prometheus**: the **Ops Agent** collects VM logs and metrics; **Managed Service for Prometheus** collects Prometheus metrics from GKE.
- **Diagnosis**: Cloud Trace, Cloud Profiler, Query Insights and index advisor.
- **Health and advice**: **Personalized Service Health** for Google Cloud incidents that affect you; **Active Assist** recommendations such as idle VMs and rightsizing; **Cloud Hub** for active events and application health; **Gemini Cloud Assist** for investigations.

## Access

- **Policies**: `gcloud projects get-iam-policy --flatten="bindings[].members"`; change with `add-iam-policy-binding`, not `set-iam-policy`.
- **Custom roles**: `gcloud iam roles create --file`.
- **Service accounts**: `gcloud iam service-accounts create`; attach with `--service-account` on a VM or Cloud Run service; control use with Service Account User and Token Creator on the account itself.
- **Impersonation and short-lived credentials**: `--impersonate-service-account`, or `gcloud auth print-access-token --impersonate-service-account`, instead of keys.
- **Workload Identity Federation**: external workloads such as CI pipelines or another cloud exchange their own tokens for short-lived Google credentials; **Workload Identity Federation for GKE** lets a Kubernetes service account act as an IAM principal.

## Exam tips

- Match the verb to the group: "expand a subnet" is `compute`, "add a node pool" is `container`, "split traffic" is `run`.
- No external IP but SSH needed points to IAP TCP forwarding; outbound internet without external IPs points to Cloud NAT.
- Keys are the last resort: prefer attached service accounts, impersonation and Workload Identity Federation.
- Send logs to BigQuery for analysis with a sink; keep them longer with a log bucket's retention.

## Key terms

- **Revision**: an immutable version of a Cloud Run service.
- **Sink**: a log router rule that sends matching logs to a destination.
- **Log-based metric**: a metric counted from matching log entries.
- **Impersonation**: acting as a service account with short-lived tokens.
- **Workload Identity Federation**: trading an external identity token for Google credentials.
