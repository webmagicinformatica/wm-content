# Modern applications and GKE: containers managed for you

A travel booking company releases its website four times a year. Each release bundles hundreds of changes, needs a
weekend of downtime and often breaks something. Its competitors ship small improvements every day. The difference is
not effort; it is how the applications are built and run. Modern application development, and a managed platform such
as Google Kubernetes Engine (GKE), are how teams make that shift.

## What modern application development means

Modern application development combines three practices:

- **Microservices**: the application is split into small, independent services (search, booking, payment, loyalty),
  each with its own team.
- **Managed services**: the cloud provider runs the platforms underneath (databases, messaging, Kubernetes), so teams
  don't spend their time on servers.
- **Automated deployment (CI/CD)**: continuous integration and continuous delivery build, test and release each change
  automatically, so releases are small, frequent and safe to roll back.

## The business value

| Benefit | What it looks like |
|---|---|
| Faster delivery | Small changes reach customers in days or hours, not quarters |
| Cost optimisation | Each service scales on its own, so you pay for the capacity each part really needs |
| Scalability and resilience | A busy service grows without the rest; a failing service doesn't take down everything |
| Operational efficiency | Managed services and automation remove routine work such as patching and manual releases |

## GKE: managed Kubernetes

Microservices usually run in **containers**, and **Kubernetes** is the open-source system that runs containers across
many machines. Kubernetes started at Google, and **Google Kubernetes Engine (GKE)** is Google Cloud's managed Kubernetes
service, one of the most mature in the industry.

In GKE, Google runs the **control plane**, the part of Kubernetes that makes decisions about the cluster. Google also
handles **upgrades** and **security patches** for it. Your team deploys and manages its containerised applications.

## Autopilot and Standard

GKE has two modes of operation:

- **Autopilot**: Google also manages the **nodes** (the machines that run your containers): their size, scaling,
  security settings and upgrades. You pay for the resources your workloads request, rather than for whole machines.
  It is the recommended starting point for most teams.
- **Standard**: you manage the nodes yourself and pay for them. It gives more control for special needs.

## When GKE is a good fit

- You have **many containerised services** to run together.
- You want **portability**: Kubernetes is open source, so the same workloads can run on other platforms.
- A **platform team** wants Kubernetes' control and features (networking, policies, scheduling) without running
  Kubernetes itself.

If you only need to run a few stateless web services with the least operations, a serverless platform such as
Cloud Run may be simpler.

## A worked example

The travel company splits its website into services: search, booking, payment and loyalty. Each service is packaged in
a container and released through an automated CI/CD pipeline that runs tests on every change. All services run on a GKE
cluster in Autopilot mode. During a holiday sale, the search service scales up on its own while payment stays the same
size. When the payment team ships a fix, only that service is redeployed. The company now releases many times a week,
and a problem in loyalty no longer stops bookings.

## Try it

1. Pick a website you use and list four features it offers.
2. For each feature, write which team would own it if it were a separate service.
3. Decide which feature would need to scale the most during a sale, and why.

## Exam tips

- Modern application development: **microservices, managed services and CI/CD**, giving faster delivery, cost
  optimisation, scalability, resilience and efficiency.
- **GKE** is managed Kubernetes: Google runs the control plane, upgrades and patches.
- **Autopilot** means Google also manages the nodes, and you pay for what workloads request.
- Choose GKE for **many containers at scale** and portability; choose serverless for the least operations.

## Key terms

- **Microservices**: small, independent services that make up an application.
- **CI/CD**: automated building, testing and releasing of each change.
- **GKE (Google Kubernetes Engine)**: Google Cloud's managed Kubernetes.
- **Control plane**: the part of Kubernetes that manages the cluster.
- **Node**: a machine that runs containers.
- **Autopilot**: GKE mode where Google manages nodes too.
