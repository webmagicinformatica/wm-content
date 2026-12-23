# The CloudWatch agent: memory, disk and logs from EC2, Amazon ECS and Amazon EKS

An instance runs out of disk space at 3 a.m. and the application stops writing. The next morning you look in Amazon CloudWatch and find CPU, network and disk operations, but nothing about free space. That data never left the instance. Collecting it is the job of the **CloudWatch agent**.

## What the agent collects

EC2 metrics come from the hypervisor, outside the operating system. The unified **CloudWatch agent** runs inside the operating system (Linux, Windows or macOS), on EC2 or on servers outside AWS, and sends:

- **System metrics**: memory used, disk space used, swap, processes, per-CPU detail, network connections
- **Custom application metrics** through **StatsD** and **collectd**
- **Log files**: application and system logs shipped to CloudWatch Logs
- **Traces** and OpenTelemetry data in newer versions, for CloudWatch Application Signals

By default, its metrics land in the **CWAgent** namespace, with dimensions such as `InstanceId`, `path` and `device`.

## What it needs

1. **Permissions.** Attach an instance profile with the AWS managed policy `CloudWatchAgentServerPolicy`. Add `AmazonSSMManagedInstanceCore` if you install and configure it through AWS Systems Manager. On servers outside AWS, the agent uses credentials from a named profile.
2. **A network path** to the CloudWatch and CloudWatch Logs endpoints: an internet gateway, a NAT gateway, or **interface VPC endpoints** for `monitoring` and `logs` in private subnets.
3. **A configuration file** (JSON) that lists the metrics, the collection interval and the log files with their log group names.

## Configuring it

You can write the JSON by hand or run the wizard (`amazon-cloudwatch-agent-config-wizard`). A short example that collects memory and disk space every 60 seconds and ships a log file:

```json
{
  "metrics": {
    "append_dimensions": { "InstanceId": "${aws:InstanceId}" },
    "metrics_collected": {
      "mem":  { "measurement": ["mem_used_percent"], "metrics_collection_interval": 60 },
      "disk": { "measurement": ["used_percent"], "resources": ["/"], "metrics_collection_interval": 60 }
    }
  },
  "logs": {
    "logs_collected": {
      "files": { "collect_list": [
        { "file_path": "/var/log/messages", "log_group_name": "/ec2/messages", "log_stream_name": "{instance_id}" }
      ] }
    }
  }
}
```

Store the configuration in **Systems Manager Parameter Store** (for example a parameter named `AmazonCloudWatch-linux`) so every instance can load the same file.

## Installing and managing it at scale

For one instance you can install the package and start it by hand. For a fleet, use Systems Manager:

- **Run Command** with `AWS-ConfigureAWSPackage` to install the `AmazonCloudWatchAgent` package, then `AmazonCloudWatch-ManageAgent` to load the configuration from Parameter Store and start it
- **State Manager** associations to keep the agent installed and configured on new instances
- **Quick Setup** can set all of this up across accounts

On the instance itself, `amazon-cloudwatch-agent-ctl -a status` shows whether it is running, and `-a fetch-config` loads a new configuration.

## Containers: Container Insights

For **Amazon ECS**, **Container Insights** collects cluster, service and task metrics such as CPU and memory reservation and use. On EC2 capacity, the CloudWatch agent runs as a daemon on each container instance to add instance-level detail. **Container Insights with enhanced observability** adds more detailed metrics.

For **Amazon EKS**, install the **Amazon CloudWatch Observability** add-on. It runs the CloudWatch agent and Fluent Bit as DaemonSets to collect node, pod and container metrics and container logs, and it supports Application Signals. The nodes or the add-on's service account (with EKS Pod Identity or IAM roles for service accounts) need permission to write to CloudWatch.

## Troubleshooting

| Symptom | Likely cause |
|---|---|
| No CWAgent namespace at all | Agent not running, or no permission (check the instance profile) |
| Agent running, no data | No route to the CloudWatch endpoints from a private subnet |
| Some metrics missing | Not listed in the configuration, or wrong `resources` path |
| Logs missing | Wrong `file_path`, or no `logs:PutLogEvents` permission |

The agent's own log is at `/opt/aws/amazon-cloudwatch-agent/logs/amazon-cloudwatch-agent.log` on Linux.

## Try it

1. Launch a small Amazon Linux instance with an instance profile that has `CloudWatchAgentServerPolicy` and `AmazonSSMManagedInstanceCore`.
2. In Systems Manager, run `AWS-ConfigureAWSPackage` to install `AmazonCloudWatchAgent`.
3. Save the JSON above as a parameter and run `AmazonCloudWatch-ManageAgent` with that parameter.
4. After a few minutes, find `mem_used_percent` under **CWAgent** in the CloudWatch metrics console.
5. Clean up: terminate the instance, delete the parameter and the log group `/ec2/messages`.

## Exam tips

- Memory and disk space on EC2 mean the CloudWatch agent; detailed monitoring does not add them.
- "Agent installed but no metrics" usually means a missing IAM permission or no network route.
- Use Systems Manager to install and configure the agent on many instances; keep the config in Parameter Store.
- Container Insights covers ECS and EKS; on EKS use the CloudWatch Observability add-on.

## Key terms

- **CloudWatch agent**: software inside the OS that sends system metrics and logs to CloudWatch.
- **CWAgent**: the default namespace for the agent's metrics.
- **Container Insights**: CloudWatch's metrics and logs for ECS and EKS clusters.
- **CloudWatch Observability add-on**: the EKS add-on that installs the agent and Fluent Bit.
