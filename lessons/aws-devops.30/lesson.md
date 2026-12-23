# Troubleshooting scaling and containers: Auto Scaling activities, ECS task failures and EKS pods

Traffic is rising, but the Auto Scaling group stays at four instances. On the container side, an ECS service keeps starting tasks that stop a minute later, and in the Kubernetes cluster a new pod has said `ImagePullBackOff` for an hour. Each of these looks mysterious from the outside, yet each one writes down its own cause in an activity history, a stopped reason or an event. The habit that solves most of them: read the message first.

## EC2 Auto Scaling: launches that fail

Open the group's **Activity** tab (the activity history). Each failed launch has a status message, for example:

- **Insufficient capacity**: AWS does not have enough of that instance type in that Availability Zone right now. Add more instance types and more zones to the group.
- **Quota exceeded**: the account has reached its vCPU quota for that instance family. Request an increase in Service Quotas.
- **Invalid launch template** or **AMI not found**: the template refers to a deleted AMI, a missing security group or a wrong parameter.

Also check:

- **Suspended processes**: if someone suspended `Launch`, `Terminate` or `ReplaceUnhealthy`, the group stops doing that job.
- **Health check grace period too short**: instances are marked unhealthy before the application starts, and are replaced in a loop.

## Scaling that does not happen

- The alarm behind the policy is in **INSUFFICIENT_DATA**, often because the metric name or dimensions are wrong.
- The policy uses the **wrong metric**, one that does not move with load.
- A **cooldown** or warm-up period is still running.
- The group is already at its **maximum capacity**.

## Amazon ECS: tasks that stop

Every stopped task has a **stopped reason**. Read it in the console or with the CLI:

```bash
aws ecs describe-tasks --cluster prod --tasks 0123456789abcdef0123456789abcdef \
  --query "tasks[].[stoppedReason,containers[].reason]"
```

Common ones:

- **CannotPullContainerError**: the image cannot be pulled. Wrong tag, missing permission, or no network path to the registry.
- **Essential container in task exited**: the application exited; read its logs.
- **ResourceInitializationError**: often the task could not fetch secrets from Secrets Manager or Parameter Store, or could not reach them.
- **OutOfMemoryError**: the container used more memory than its limit.

**Service events** (on the service's **Events** tab) explain placement and health problems, such as no container instance with enough CPU or memory, or tasks that **failed load balancer health checks** and were replaced.

### Roles and networking

- The **task execution role** is used by ECS itself: to pull images from Amazon ECR, fetch secrets and write logs. A missing permission here causes pull and secret errors.
- The **task role** is used by your application code to call AWS services.
- In **awsvpc** network mode, each task gets its own elastic network interface and private IP address. A subnet that runs out of free IP addresses stops new tasks from starting.
- Tasks in **private subnets** need a NAT gateway or **VPC endpoints** to pull from ECR: the ECR API and Docker endpoints, an S3 gateway endpoint for image layers, and a CloudWatch Logs endpoint for logs.

## Amazon EKS: pods that do not run

Start with the pod status and then its events:

```bash
kubectl get pods -n shop
kubectl describe pod web-7d9f8c6b5-x2kq4 -n shop
kubectl get events -n shop --sort-by=.lastTimestamp
```

- **Pending**: the scheduler cannot place the pod, usually not enough CPU or memory on any node, or taints and node selectors that no node matches. Check that Karpenter or the node group is adding nodes, and read its logs.
- **ImagePullBackOff**: the image name or tag is wrong, or the node cannot pull it (permissions or network).
- **CrashLoopBackOff**: the container starts and exits repeatedly. Read the previous container's logs with `kubectl logs --previous`.

Pods that call AWS services get permissions through **IAM roles for service accounts** or **EKS Pod Identity**; an access denied error from the application often means the pod is not using the role you expected.

## Container Insights

**CloudWatch Container Insights with enhanced observability** collects detailed metrics and logs for ECS and EKS, down to the task, pod and container, so you can see restarts, memory pressure and failures in one place.

## A worked example

An ECS service in private subnets shows tasks stopping with `CannotPullContainerError`. The stopped reason mentions a timeout while connecting to the registry. The subnets have no NAT gateway, so the team adds interface endpoints for the ECR API and ECR Docker, an S3 gateway endpoint and a CloudWatch Logs endpoint. New tasks start normally.

## Try it

1. In the ECS console, create a Fargate task definition that uses an image tag that does not exist, such as `public.ecr.aws/nginx/nginx:does-not-exist`.
2. Run one task from it in a cluster.
3. Open the stopped task and read its **stopped reason**.
4. Clean up: deregister the task definition and delete the cluster if you created it.

## Exam tips

- Auto Scaling not launching: read the **activity history**; insufficient capacity means more instance types or zones.
- `CannotPullContainerError` in private subnets: **ECR VPC endpoints and an S3 gateway endpoint**, or a NAT gateway.
- Secrets fail to load at task start: check the **task execution role**, not the task role.
- Pod `Pending`: no node fits; check **Karpenter** or node group scaling.
- Tasks failing to start in awsvpc mode: check for **subnet IP exhaustion**.

## Key terms

- **Activity history**: the Auto Scaling record of launches and terminations with reasons.
- **Stopped reason**: the ECS message that explains why a task stopped.
- **Task execution role**: the role ECS uses to pull images, fetch secrets and send logs.
- **CrashLoopBackOff**: a Kubernetes status for a container that keeps restarting.
