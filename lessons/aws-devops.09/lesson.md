# Deploying containers safely: Amazon ECS rolling, blue/green, linear and canary deployments, and Amazon EKS

A new container image goes out to an Amazon ECS service. The tasks start, fail their health check, stop, start again, and keep cycling for an hour while half the old tasks are gone. Nobody set a circuit breaker, nobody shifted traffic gradually, and the "rollback" meant redeploying a tag that had been overwritten. Container platforms give you strong deployment controls, but only if you choose and configure them.

## Amazon ECS rolling updates

The default ECS deployment replaces tasks a batch at a time:

- **minimumHealthyPercent** is how many tasks must stay running during the deployment, as a percentage of the desired count.
- **maximumPercent** is how many tasks may run at once, so new tasks can start before old ones stop.
- The **deployment circuit breaker** watches whether new tasks reach a steady state. If they keep failing, it marks the deployment failed and, with rollback turned on, returns the service to the last completed deployment.
- **CloudWatch alarms** can also be attached to the deployment, so a rise in errors or latency fails and rolls back the deployment.

Rolling updates are cheap and simple, but old and new versions serve traffic side by side, and rollback means rolling back task by task.

## Built-in blue/green, linear and canary

Amazon ECS added native **blue/green** deployments in July 2025 and **linear** and **canary** deployments in October 2025, without needing AWS CodeDeploy:

- ECS starts the new revision (green) alongside the current one (blue), behind an Application Load Balancer, a Network Load Balancer or Service Connect, using two target groups.
- **Blue/green** moves all production traffic at once after the green tasks are healthy, optionally after test traffic through a separate listener.
- **Canary** moves a small percentage first, waits, then moves the rest.
- **Linear** moves traffic in equal steps with a wait after each.
- A **bake time** keeps blue running after the shift, so rollback is instant: traffic simply moves back.
- **Lifecycle hooks** call AWS Lambda functions at stages such as after scale-up or after the test traffic shift, so automated tests can approve or fail the deployment.

Blue/green and its variants temporarily run two copies of the service, so they cost more during a deployment.

## CodeDeploy for ECS

AWS CodeDeploy blue/green deployments for ECS still work and you will see them in existing setups and exam questions: an AppSpec file names the task definition and container, CodeDeploy shifts traffic between two target groups with configurations such as `CodeDeployDefault.ECSCanary10Percent5Minutes`, and hooks run Lambda validation functions. For new services, AWS now recommends the native ECS strategies.

## Images that really roll back

A rollback is only as good as the image it returns to. Reference images by **digest** or by **immutable tags** (turn on tag immutability in Amazon ECR). If `latest` or `v1` was overwritten, "rolling back" pulls the broken image again.

## Amazon EKS

- **Kubernetes rolling updates** on a Deployment use `maxSurge` and `maxUnavailable`, and only send traffic to pods whose **readiness probe** passes.
- **Progressive delivery** (canary and blue/green with analysis) comes from tools such as **Argo Rollouts** or **Flagger**.
- **GitOps** tools such as **Argo CD** and **Flux** apply what is in a Git repository to the cluster, so a deployment is a commit and a rollback is a revert.
- **Cluster upgrades** move the control plane one Kubernetes minor version at a time, then the nodes. EKS Auto Mode manages and updates nodes for you.

## Troubleshooting

- Tasks start and stop repeatedly: read the **stopped reason** (image pull error, essential container exited, failed health check) and the service events.
- The circuit breaker rolled back: the new tasks never became healthy; check the container logs and the target group health check path and grace period.
- Pods stuck `Pending` or in `CrashLoopBackOff`: `kubectl describe pod` and the pod's events usually name the cause.

## Try it

1. Open an existing ECS service in a test cluster and choose **Update service**.
2. Under **Deployment options**, look at the deployment strategy choices and turn on the **deployment circuit breaker** with rollback.
3. Note the minimum and maximum healthy percentages, then cancel without changing anything else if this is a shared service.
4. Nothing to clean up if you cancelled.

## Exam tips

- "Stop a failing ECS deployment automatically and return to the last good version": the **deployment circuit breaker with rollback**, or **deployment alarms**.
- "Shift 10% of traffic, wait, then the rest, on ECS without extra services": **ECS native canary**; CodeDeploy for ECS is the older answer.
- "Instant rollback": blue/green with a **bake time** keeps the old version ready.
- "Deploy to EKS from Git and roll back with a revert": **GitOps** with Argo CD or Flux.

## Key terms

- **Circuit breaker**: an ECS setting that fails and optionally rolls back a deployment whose tasks never become healthy.
- **Bake time**: how long the old version stays running after traffic moves, ready for rollback.
- **Readiness probe**: a Kubernetes check that decides whether a pod receives traffic.
- **Image digest**: the unique content hash of an image, which can't be reassigned.
