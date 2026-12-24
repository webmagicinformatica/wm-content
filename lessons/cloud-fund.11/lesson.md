# Containers and Kubernetes services compared: Amazon ECS and EKS, AKS and Azure Container Apps, GKE and Cloud Run

You have packaged your web app as a container image, and it runs on your laptop. Now it needs to run for real: on several machines, restarted if it crashes, scaled up at busy times and updated without downtime. Each cloud offers more than one way to do that, from full Kubernetes to services where you just hand over the image.

## Why a service at all

Running one container is easy. Running many, reliably, needs:

- **scheduling**: deciding which machine each container runs on;
- **restarts**: replacing containers that crash or machines that fail;
- **scaling**: adding and removing copies as load changes;
- **networking**: giving containers addresses and spreading traffic across them;
- **rolling updates**: replacing old versions with new ones a few at a time.

Doing this yourself is a lot of work. Container services do it for you.

## Step one: a registry

Before any service can run your image, you push it to a **container registry**, a private store for images:

- **Amazon ECR** (Elastic Container Registry)
- **Azure Container Registry**
- **Artifact Registry** on Google Cloud

## Managed Kubernetes

**Kubernetes** is the open-source standard for running containers across many machines. It has a **control plane** that makes decisions, and **nodes** (VMs) that run your containers in units called **pods**.

All three clouds run the control plane for you:

- **Amazon EKS** (Elastic Kubernetes Service)
- **Azure Kubernetes Service (AKS)**
- **Google Kubernetes Engine (GKE)**, which also has an **Autopilot** mode where Google manages the nodes as well and you pay for the resources your pods request

You still decide how workloads are deployed, and in standard modes you choose and look after the nodes. Kubernetes is portable: the same configuration files work on any of the three, with small changes.

## Provider-native orchestration

**Amazon ECS** (Elastic Container Service) is a simpler, AWS-only scheduler. It has fewer concepts than Kubernetes and works closely with other AWS services. ECS can run your containers on EC2 instances you manage, or on **AWS Fargate**, where there are no servers for you to manage.

## Serverless containers

With serverless containers, you give the platform an image and a few settings. It runs the containers, gives them an HTTPS address, scales them with traffic, often down to zero, and charges for what you use:

- **Cloud Run** on Google Cloud
- **Azure Container Apps**
- **Amazon ECS on AWS Fargate**; ECS Express Mode can set up the HTTPS address and scaling for you
- **AWS App Runner** is closed to new customers, so for new work on AWS prefer ECS on Fargate, for example with ECS Express Mode.

## How to choose

| Situation | Good fit |
|---|---|
| A large platform with many teams, a need for portability, and staff with Kubernetes skills | Managed Kubernetes (EKS, AKS, GKE) |
| A team on AWS that wants something simpler than Kubernetes | Amazon ECS on AWS Fargate |
| A web app or API that should need as little operations work as possible | Serverless containers (Cloud Run, Azure Container Apps, ECS on Fargate) |

A useful rule: start with the simplest service that meets your needs, and move to Kubernetes when you need what only it offers.

## A worked example

A small team has one web API packaged as a container image.

1. They push the image to their cloud's registry.
2. They deploy it to a serverless container service: Cloud Run, Azure Container Apps, or ECS on Fargate.
3. The platform gives the API an HTTPS address, runs two copies at busy times, and scales down at night.

A year later, the company has thirty services and several teams. They move to managed Kubernetes for shared tooling and more control, reusing the same images.

## Try it

1. Open the product pages for Amazon ECS, Azure Container Apps and Cloud Run.
2. Find the quickstart for each and note the inputs it asks for: usually an image, a region and a port.
3. Compare those inputs with a managed Kubernetes quickstart, which also asks about clusters and nodes.
4. Nothing was created, so there is nothing to clean up.

## Common mistakes

- Choosing Kubernetes for one small app because it is popular, then spending more time on the cluster than on the app.
- Forgetting the registry: services pull images from it, and it needs access rules.
- Assuming serverless containers have no limits. Check request timeouts and size limits on the provider's current page.
- Starting new AWS work on App Runner, which no longer accepts new customers.

## Key terms

- **Container registry**: a private store for container images.
- **Kubernetes**: the open-source system for running containers across many machines.
- **Control plane**: the part of Kubernetes that makes scheduling decisions; managed for you on EKS, AKS and GKE.
- **Node**: a VM that runs containers in a Kubernetes cluster.
- **Pod**: the smallest unit Kubernetes runs, holding one or more containers.
- **GKE Autopilot**: a GKE mode where Google also manages the nodes.
- **AWS Fargate**: AWS's serverless compute for containers, used with ECS or EKS.
- **Serverless containers**: services that run an image and scale it for you, often to zero.
