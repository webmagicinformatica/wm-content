# Containers on AWS: Amazon ECR, Amazon ECS, Amazon EKS and AWS Fargate

Your team has packaged its application as a container image. On AWS it must run as several copies, restart when it crashes and scale with traffic. That takes three choices: **where the image lives** (Amazon ECR), **which orchestrator runs it** (Amazon ECS or Amazon EKS), and **what capacity it runs on** (EC2 instances or AWS Fargate).

## Amazon ECR: the image registry

- **Private repositories**: your pipeline pushes images; IAM policies (and repository policies) control who can push and pull.
- **Image scanning**: basic scanning on push, or enhanced continuous scanning with Amazon Inspector.
- **Lifecycle policies**: expire old or untagged images automatically, for example keep only the last 30 tags.
- Images can also be replicated to other Regions or accounts.

## Amazon ECS: AWS's own orchestrator

| Concept | What it is |
|---|---|
| **Task definition** | A versioned description of the app: image, CPU and memory, ports, environment, logging, roles |
| **Task** | A running copy of a task definition |
| **Service** | Keeps a desired number of tasks running, replaces failed ones and registers them with a load balancer |
| **Cluster** | The logical group that services and tasks run in |
| **Task IAM role** | Credentials the application code uses to call AWS |
| **Task execution role** | Credentials ECS uses to pull the image and write logs |

An **Application Load Balancer** in front of a service spreads traffic across tasks and registers new tasks automatically.

## Amazon EKS: managed Kubernetes

AWS runs and scales the Kubernetes **control plane** across several AZs; you run workloads with standard tools (`kubectl`, Helm) and manifests that also work on other Kubernetes clusters. Choose EKS when the team already uses Kubernetes, needs its ecosystem, or runs across several clouds. Choose ECS when you want the simplest AWS-native option with less to learn and operate. An EKS cluster has an hourly charge for the control plane; check the current pricing page.

## Capacity: EC2 or Fargate

| | EC2 capacity | AWS Fargate |
|---|---|---|
| Servers | Instances in your account that you patch, size and scale | None visible to you |
| Billing | Per instance, whatever runs on it | Per task, for the vCPU and memory requested, per second |
| Cost profile | Usually cheaper for large, steady, well-packed fleets | Simple and efficient for variable or small workloads |
| Special hardware | GPUs and other instance types | Standard CPU and memory |
| Discounted capacity | Spot Instances | Fargate Spot (ECS) |

Both ECS and EKS can use either kind of capacity.

## Scaling a service

- **Service Auto Scaling** changes the number of tasks (ECS) with target tracking on average CPU, memory or ALB request count per target. On EKS, the Horizontal Pod Autoscaler plays this role.
- Run at least two tasks spread across Availability Zones, so one failure never takes the whole service down.
- On **Fargate**, capacity follows the tasks automatically.
- On **EC2**, instances must scale too: an ECS **capacity provider** grows and shrinks the Auto Scaling group to fit the tasks (on EKS, tools such as Karpenter or Cluster Autoscaler do this).

## On your own hardware

- **ECS Anywhere** registers your own servers with an ECS cluster and runs tasks on them, managed from AWS.
- **EKS Anywhere** runs Kubernetes clusters on your own infrastructure using the same Kubernetes distribution as EKS.

## Worked example

A web shop builds images in its pipeline and pushes them to ECR, where enhanced scanning flags vulnerabilities and a lifecycle policy keeps the last 30 images. The storefront runs as an ECS service on Fargate behind an Application Load Balancer, with a task role that may read one S3 bucket and target tracking on request count per target. A nightly image-processing job runs as ECS tasks on Fargate Spot. The data science team, which already uses Kubernetes, runs model training on an EKS cluster with GPU instances.

## Try it

1. In the ECR console in `us-east-1`, choose **Create repository**. Visibility: Private, Name: `lab-app`. Turn on **Scan on push**.
2. Open the repository and choose **View push commands** to see the exact `docker` commands for your account (you can run them from AWS CloudShell, which includes Docker, or from any machine with Docker).
3. Under **Lifecycle policy**, create a rule that expires untagged images older than 1 day.
4. Clean up: delete the `lab-app` repository.

## Exam tips

- "Containers without managing servers" or "least operational overhead" points to AWS Fargate.
- "Already uses Kubernetes" or "open-source Kubernetes tooling" points to Amazon EKS.
- "Containers that need GPUs" points to EC2 capacity.
- "Give a container its own AWS permissions" points to an ECS task IAM role.
- "Run containers on premises managed from AWS" points to ECS Anywhere or EKS Anywhere.

## Key terms

- **Container image**: a packaged application with its dependencies.
- **Task definition**: the ECS blueprint for running containers.
- **Service**: keeps a desired number of ECS tasks running.
- **Control plane**: the Kubernetes components that schedule and manage workloads.
- **Fargate**: serverless compute for containers.
