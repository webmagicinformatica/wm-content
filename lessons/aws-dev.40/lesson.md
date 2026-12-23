# Deploying containers: Amazon ECS task definitions and services, AWS Fargate and Amazon EKS

A new image is pushed and the service is updated, but the tasks keep stopping a few seconds after they start. The logs say `AccessDeniedException` when the container reads its database password. The image was fine; the wrong **role** had the permission. Deploying containers on AWS is mostly about describing the task correctly and letting the service replace it safely.

## Amazon ECS building blocks

- A **cluster** is a logical group for your tasks and services.
- A **task definition** is the blueprint, versioned as revisions: container images, CPU and memory, port mappings, environment variables, **secrets** (from Secrets Manager or Parameter Store), log configuration (`awslogs` to CloudWatch Logs), health checks and IAM roles.
- A **task** is a running copy of a task definition.
- A **service** keeps a **desired count** of tasks running, replaces failed ones, registers them with a load balancer **target group**, and can scale with **service auto scaling**.

## Fargate or EC2

- **AWS Fargate**: serverless; you pick CPU and memory per task and never manage instances. **Fargate Spot** runs interruptible work at a discount.
- **EC2 launch type**: tasks run on instances you manage in the cluster, through **capacity providers** and Auto Scaling groups. Use it for GPUs or special instance types, or to pack many tasks for cost.

## Two roles, two jobs

| Role | Used by | Typical permissions |
|---|---|---|
| **Task execution role** | The ECS agent, to start the task | Pull from ECR, write logs, read the secrets injected at start |
| **Task role** | Your application code | Call DynamoDB, S3, SQS and so on |

If a task can't start because it can't pull the image or read a secret, fix the **execution role**. If the code gets AccessDenied calling a service, fix the **task role**.

## Updating a service

Register a new task definition revision with the new image tag, then update the service. A **rolling update** is controlled by:

- **minimumHealthyPercent**: how many tasks must stay healthy during the deployment (e.g. 100%);
- **maximumPercent**: how many tasks may run in total (e.g. 200%), so new tasks start before old ones stop.

The **deployment circuit breaker** stops a deployment whose tasks keep failing to reach a steady state and, with rollback on, returns to the last working revision. Load balancer **health checks** decide when a new task is healthy. For blue/green, use ECS native blue/green or CodeDeploy.

**Amazon ECS Express Mode** creates a load-balanced service, with networking and scaling, from just a container image.

## Amazon EKS for developers

On **Amazon EKS** you deploy Kubernetes manifests:

- a **Deployment** describes the pods (image, resources, environment) and the **rolling update strategy** (`maxUnavailable`, `maxSurge`);
- a **Service** exposes the pods inside the cluster or through a load balancer;
- **readiness probes** keep traffic away from a pod until it's ready; **liveness probes** restart a stuck container;
- **EKS Pod Identity** gives pods AWS permissions through an IAM role, so no keys are stored in the cluster.

`kubectl apply -f deployment.yaml` updates the Deployment; `kubectl rollout status` and `kubectl rollout undo` follow and reverse it.

## Worked example

The failing tasks' stopped reason shows the password lookup failed while starting. The secret is injected through the task definition's `secrets` section, so the **task execution role** needs `secretsmanager:GetSecretValue` on it, and `kms:Decrypt` if it uses a customer managed key. The developer had added the permission to the task role. After moving it, the next deployment reaches steady state, and the circuit breaker no longer rolls back.

## Try it

1. In the ECS console, create a cluster (Fargate only) and a task definition for `public.ecr.aws/nginx/nginx:latest` with 0.25 vCPU and 0.5 GB, port 80, and logging to CloudWatch.
2. Run one task in a public subnet with a public IP, and open the IP in a browser.
3. Clean up: stop the task, deregister the task definition and delete the cluster and the log group.

## Exam tips

- Can't pull the image, write logs, or read injected secrets: **task execution role**. Code can't call AWS: **task role**.
- Zero-downtime rolling update: **minimumHealthyPercent 100**, **maximumPercent 200**.
- Failed deployments rolled back automatically: **deployment circuit breaker** with rollback.
- AWS permissions for Kubernetes pods: **EKS Pod Identity** (or IAM roles for service accounts).

## Key terms

- **Task definition**: the versioned blueprint for a task.
- **Service**: keeps the desired number of tasks running.
- **Fargate**: serverless compute for containers.
- **Readiness probe**: a check that a pod is ready for traffic.
