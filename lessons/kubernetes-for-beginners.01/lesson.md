# Start here: what Kubernetes does and how you will learn it

Running one container on your laptop is easy. You build an image, run it, and open the port. Now imagine three hundred containers across twenty machines. One machine fails at night. A new version has to go out without downtime. Traffic doubles on a Monday morning. Somebody has to decide where each container runs, notice when one dies, and keep everything reachable. That job is what Kubernetes does.

## What Kubernetes is and why it matters

Kubernetes is an open source system that runs containers across a group of machines, called a **cluster**, and keeps them running the way you asked. You don't tell it "start this container on that machine". You describe the result you want, for example "three copies of the API, each with this image", and Kubernetes works to make it true and keep it true.

Think of a busy port. Docker gives you the shipping container: a standard box that holds your application and everything it needs. Kubernetes is the port itself: the cranes, the schedules, the inspectors and a harbour master who keeps every box where the manifest says it should be.

## How it works: what Kubernetes does for you

- **Schedules** containers onto machines that have room for them.
- **Restarts and replaces** containers that crash, and moves work away from machines that fail.
- **Gives stable network names**, so one part of your app can find another even when containers come and go.
- **Rolls out new versions** gradually, and can roll back.
- **Scales** the number of copies up and down.
- **Keeps the desired state** you declare. It keeps comparing what you asked for with what is running, and fixes the difference.

That last point is the heart of it. You write down the desired state as a file, and Kubernetes keeps working towards it, every minute of every day.

## What Kubernetes is not

| It is not... | What that means for you |
|---|---|
| A build tool | You still build images elsewhere, for example in a CI pipeline |
| A full platform (PaaS) by itself | It gives building blocks; teams add tools for builds, logs and deployment |
| A replacement for good application design | An app that can't restart cleanly or run as several copies will still struggle |

## Where it runs

Kubernetes runs on every major cloud as a managed service, such as **Amazon EKS**, **Azure Kubernetes Service** and **Google Kubernetes Engine**, and on your own machines on premises. The open source project ships a new minor version about three times a year. In December 2026 the current version is v1.38. You will also run a small cluster on your own computer for practice.

## The path you will follow

The topics build on each other in this order:

1. Containers: what they are and how they work inside
2. The cluster and kubectl, the command line tool
3. Pods, the smallest unit you deploy
4. Workload controllers such as Deployments
5. Networking: Services, DNS and traffic routing
6. Configuration and storage
7. Scheduling and scaling
8. Security for application teams
9. Packaging and delivery with Helm, Kustomize and GitOps
10. Operating in production

## Worked example: the labs and the Tasklist app

The labs run in a **GitHub Codespace**: a cloud development environment that opens in your browser. It has Docker, and a setup script installs kind, kubectl and Helm. **kind** (Kubernetes in Docker) runs a whole cluster as containers, so you can create one in a minute and throw it away when you like.

You work on one small app, **Tasklist**: a web front end, an API and Redis to store tasks. It starts as a single Pod. Lab by lab it gains a Deployment, health checks, Services, configuration, storage, autoscaling and security settings, until it is a production-ready release. Because each lab builds on the last, you finish with something real that you understand piece by piece.

Here is a taste of declaring desired state, the idea you will use in every lab:

```bash
kubectl create deployment web --image=nginx:1.29 --replicas=3
kubectl get pods -l app=web
```

You asked for three copies. Delete one Pod, and Kubernetes notices that only two are running and starts a new one.

## How to study

For each topic: watch the video, read the notes, do the lab, then take the section quiz. Most important of all, break things on purpose in your lab cluster. Delete Pods, use a wrong image name, remove a label. Seeing how Kubernetes reacts teaches more than any diagram.

## Try it

If you already have Docker, kind and kubectl installed, you can see self-healing now. Otherwise, come back to this after the first lab.

1. Create a throwaway cluster: `kind create cluster --name try`.
2. Create three copies of a web server: `kubectl create deployment web --image=nginx:1.29 --replicas=3`.
3. List them: `kubectl get pods -l app=web`.
4. Delete one Pod by name: `kubectl delete pod <pod-name>`.
5. List again and see a new Pod with a different name, only seconds old.
6. Clean up: `kind delete cluster --name try`.

## Common mistakes

- Expecting Kubernetes to build your images. It only runs images that already exist in a registry or on the node.
- Starting containers by hand on cluster machines. Kubernetes doesn't know about them and won't look after them.
- Skipping the basics of containers. Most Kubernetes problems are easier to solve once you know what a container is.
- Only watching videos. The labs and the broken experiments are where the ideas stick.

## Key terms

- **Kubernetes**: an open source system that runs and manages containers across a cluster of machines.
- **Cluster**: a group of machines that Kubernetes manages as one system.
- **Desired state**: the result you declare, such as "three copies of this image".
- **kind**: Kubernetes in Docker, a tool that runs a cluster as containers for learning and testing.
- **Codespace**: a cloud development environment from GitHub that opens in your browser.
- **Tasklist**: the small app you deploy and improve in the labs.
