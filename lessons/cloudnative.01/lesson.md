# What cloud native means: the CNCF definition, microservices and the twelve factors

Picture an online shop built as one large application. A small bug in the invoice code ships on a Friday, the whole application crashes, and nobody can browse, add to a cart or pay until it is fixed. Scaling it means copying the entire application, even if only the search page is busy. Cloud native is a set of ideas that came out of problems like this one.

## The CNCF definition in plain words

The Cloud Native Computing Foundation (CNCF) hosts Kubernetes and many related open source projects. Its definition of cloud native says, in short:

- Cloud native technologies help organisations **build and run scalable applications** in modern, dynamic environments: public, private and hybrid clouds.
- **Containers, service meshes, microservices, immutable infrastructure and declarative APIs** are typical examples of the approach.
- These techniques give **loosely coupled** systems that are **resilient, manageable and observable**.
- Combined with **robust automation**, they let engineers make high-impact changes **frequently and predictably**, with little manual work.

Notice what the definition does not say. It does not say "runs in the cloud". Cloud native describes **how software is built and run**, and it works the same in a public cloud, in your own data centre or on a laptop.

## Monolith or microservices

A **monolith** is one application that holds every feature and is deployed as a single unit. **Microservices** split the application into small services, each owning one job (catalog, cart, payments) and talking to the others over the network.

Think of a monolith as one big shop where a broken till closes everything. Microservices are a food court: one stall can close for repairs while the rest keep serving.

| | Monolith | Microservices |
|---|---|---|
| Deploy | Everything at once | Each service on its own |
| Scale | Copy the whole application | Scale only the busy service |
| Teams | Share one codebase | Own one service each |
| Failure | One bug can stop everything | A failure can stay in one service |
| Cost | Simple calls inside one process | Network calls, distributed data, more moving parts |

Microservices are not free. Every call between services can be slow or fail, each service usually keeps its own data, and there are many more things to deploy and watch. That is why the rest of the cloud native toolbox exists.

## Immutable infrastructure

With **immutable infrastructure**, you never patch a running server or container. To change something, you build a new image and **replace** the old instances with new ones. Containers suit this well: an image is built once, tested, and then run unchanged everywhere, so the container becomes the unit of delivery. If a release goes wrong, you roll back by running the previous image.

## Declarative APIs and desired state

In an **imperative** style you give commands: start three copies, now start one more. In a **declarative** style you describe the result you want, and the platform works out the steps. Kubernetes works this way. You store a desired state, and **controllers** keep comparing it with the actual state and fix any difference.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: catalog
spec:
  replicas: 3
  selector:
    matchLabels:
      app: catalog
  template:
    metadata:
      labels:
        app: catalog
    spec:
      containers:
      - name: catalog
        image: nginx:1.29
        env:
        - name: APP_MODE
          value: production
```

This file says "three copies of this container should exist". If one copy crashes, a controller notices that only two are running and starts a new one. Nobody has to type a command.

## The twelve-factor app in brief

The **twelve-factor app** is an older set of guidelines for building software as a service. Several of its factors are now everyday cloud native practice:

- **Config in the environment**: settings such as database addresses come from environment variables, not from the code, so one image runs in every environment.
- **Stateless processes**: a process keeps no data it needs later; state lives in a database or cache.
- **Disposability**: processes start fast and shut down cleanly, so they can be replaced at any time.
- **Dev/prod parity**: development, staging and production stay as similar as possible.
- **Logs as event streams**: an application writes logs to standard output and lets the platform collect them.
- **Backing services as attached resources**: a database or queue is reached by an address in config, so you can swap it without changing code.

## Resilience and observability as design goals

In a system with many parts, something is always failing somewhere. Cloud native systems **design for failure**: they expect a call to fail and retry, time out or degrade gracefully. **Health checks** tell the platform whether a container is alive and ready, and **self-healing** means the platform restarts or replaces what fails. **Observability**, through metrics, logs and traces, lets you understand what the system is doing from the outside.

## Try it

You need Docker or Podman. The same image runs with two different configurations, with no change to the image.

1. Run a container with one setting: `docker run --rm -e APP_MODE=staging busybox sh -c 'echo "Running in $APP_MODE mode"'` (or the same command with `podman`). It prints `Running in staging mode`.
2. Run it again with `APP_MODE=production` and see the output change.
3. Think about which twelve-factor guideline you just followed: config in the environment.
4. Clean up: remove the image with `docker image rm busybox`.

## Exam tips

- Exam questions often quote parts of the CNCF definition: remember its examples (containers, service meshes, microservices, immutable infrastructure, declarative APIs) and its goals (resilient, manageable, observable, automated).
- "Cloud native" is not the same as "hosted in the cloud". An application moved unchanged onto cloud virtual machines is not cloud native.
- Immutable means replace, never patch in place.
- Declarative means you state the desired result and controllers reconcile towards it.
- Know the trade-off: microservices bring independent deploys and scaling, at the price of network calls and more moving parts.

## Key terms

- **Cloud native**: building and running applications to take full advantage of dynamic, automated environments.
- **Microservice**: a small, independently deployable service that does one job.
- **Immutable infrastructure**: replacing components instead of changing them in place.
- **Declarative API**: an API where you describe the desired state, not the steps.
- **Controller**: a loop that makes the actual state match the desired state.
- **Twelve-factor app**: guidelines for portable, scalable software-as-a-service applications.
