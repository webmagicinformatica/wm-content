# Collecting logs: Ops Agent, OpenTelemetry, Cloud Audit Logs and VPC Flow Logs

A service starts failing at night. You open Cloud Logging and find request logs from Cloud Run, but nothing from the virtual machine that runs the payment worker, and no record of who changed a firewall rule an hour earlier. The logs you need were never collected.

Before you can query, route or alert on logs, you need to know which logs Google Cloud collects for you, which ones you must switch on, and which ones you must send yourself.

## What arrives without any setup

Many managed services write **platform logs** to Cloud Logging automatically:

- **Cloud Run** writes a request log for every request (method, URL, status, latency) and captures anything your container writes to standard output and standard error.
- **GKE** collects system logs and workload logs (your containers' output) by default.
- **Load balancers** can write a log entry per request. You turn this on per backend service and choose a sample rate.

If your application writes **structured JSON** as a single line to standard output, Cloud Logging stores it as `jsonPayload` instead of plain text. Special fields are lifted into the log entry itself: `severity` sets the level, `message` becomes the summary line, and `logging.googleapis.com/trace` links the entry to a trace.

```python
import json
print(json.dumps({"severity": "ERROR", "message": "payment declined", "orderId": "A-1001"}), flush=True)
```

A plain `print("payment declined")` would arrive as text with no severity, which makes filtering much harder.

## Compute Engine: the Ops Agent

A virtual machine is your operating system, so Google Cloud can't see inside it without help. The **Ops Agent** runs on the VM and sends both logs and metrics: system logs, application log files you list in its configuration, and metrics such as memory and disk use that the hypervisor can't measure.

- Install it per VM with Google's install script, or for many VMs at once with an agent policy.
- Configure it in `/etc/google-cloud-ops-agent/config.yaml`: receivers (where logs come from), processors (parsing) and pipelines.
- The VM's service account needs the **Logs Writer** and **Monitoring Metric Writer** roles.

```bash
curl -sSO https://dl.google.com/cloudagents/add-google-cloud-ops-agent-repo.sh
sudo bash add-google-cloud-ops-agent-repo.sh --also-install
```

The Ops Agent replaces the older separate Logging and Monitoring agents.

## OpenTelemetry for apps and other environments

**OpenTelemetry** is the open standard for traces, metrics and logs. Applications use an OpenTelemetry SDK, and an **OpenTelemetry Collector** receives, processes and exports the data. Google provides a build of the Collector and exporters for Google Cloud, so the same pipeline can send telemetry from GKE, from on-premises servers or from another cloud. This is the usual answer for hybrid and multicloud sources. Check the current documentation for the recommended exporter and endpoint.

## Cloud Audit Logs

Audit logs answer "who did what, where and when". There are four types:

| Type | What it records | On by default |
|---|---|---|
| Admin Activity | Changes to configuration or metadata (create a VM, change IAM) | Always on, can't be turned off |
| Data Access | Reads of configuration or data, and writes of user data | Off, except for BigQuery |
| System Event | Google systems changing resources (for example a live migration) | Always on |
| Policy Denied | Access refused because of a security policy, such as a VPC Service Controls perimeter | Written by default |

Data Access logs can be very large, which is why they are off. Turn them on per service, and per log type (read or write), in **IAM & Admin > Audit Logs**, only where you need the evidence.

## Network logs: VPC Flow Logs and service mesh access logs

**VPC Flow Logs** record a sample of network flows to and from VM interfaces: source and destination addresses, ports, bytes and timing. You turn them on per subnet and set the **sample rate** and **aggregation interval**. Use them for security investigations, connectivity problems and traffic cost analysis.

**Cloud Service Mesh** can write an access log entry for each request that passes through the mesh proxies, which helps when the problem is between services.

Both can produce a lot of data, so start with sampling and raise it only while you investigate.

## Source considerations

Every log you collect costs money to store and time to search. Before you turn on a source, ask:

- **Will anyone use it?** A debug log nobody reads is pure cost.
- **How much will it produce?** Flow logs and Data Access logs grow with traffic.
- **Can it be sampled?** Most network and load balancer logs can.
- **Does it need to be structured?** Structured logs are cheaper to query well.

## Worked example

A team runs a web front end on Cloud Run, a worker on a Compute Engine VM and a database behind a private subnet. Cloud Run request and container logs arrive automatically, and the app writes JSON. The worker VM gets the Ops Agent with a receiver for its application log file. Admin Activity audit logs already exist; the team turns on Data Access logs only for Secret Manager. VPC Flow Logs are turned on for the database subnet with a low sample rate.

## Try it

1. In the console, open **Logging > Logs Explorer** and set the resource to a Cloud Run revision or Compute Engine VM you already have.
2. Run `gcloud logging read 'logName:"cloudaudit.googleapis.com%2Factivity"' --limit 5` to see recent Admin Activity entries.
3. Open **IAM & Admin > Audit Logs** and look at which services have Data Access logs on. Don't change anything.
4. Clean up: nothing was created.

## Exam tips

- Admin Activity and System Event audit logs are always on; Data Access logs are off by default except for BigQuery.
- Missing memory or application logs from a VM usually means the Ops Agent isn't installed or its service account lacks Logs Writer.
- Hybrid or multicloud sources point to OpenTelemetry and a collector.
- Flow logs are per subnet with a sample rate: choose them for network questions, not for application errors.

## Key terms

- **Platform logs**: logs a Google Cloud service writes for you.
- **Structured log**: a JSON log line stored as `jsonPayload`.
- **Ops Agent**: the agent that sends VM logs and metrics.
- **OpenTelemetry Collector**: a service that receives, processes and exports telemetry.
- **Data Access audit logs**: records of reads and data writes, off by default.
- **VPC Flow Logs**: sampled records of network flows per subnet.
