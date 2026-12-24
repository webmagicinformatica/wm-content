# Compute terms: VMs, containers, microservices, serverless and Kubernetes

An online ticket seller has a quiet week, then a famous band announces a tour and traffic jumps a hundredfold in
an hour. Whether the site survives depends on how its applications are packaged and run. The words people use for
that (virtual machines, containers, microservices, Kubernetes, serverless, autoscaling) describe different ways to
answer one question: how much of the running do you want to do yourself?

## Virtual machines

A **virtual machine (VM)** is a software computer. It has its own operating system, memory, disk and network
connection, but it shares a physical server with other VMs. Software called a hypervisor keeps them apart. You can
create a VM in minutes, choose its size and delete it when you're done. You still look after its operating system:
patches, updates and the software installed on it.

## Containers

A **container** packages an application with everything it needs (libraries, settings, runtime) so it runs the same
on a laptop, in a data centre or in the cloud. Unlike VMs, containers on the same machine share the host's operating
system kernel. That makes them small, quick to start (usually seconds or less) and efficient: one VM can run many
containers.

## Microservices

A **monolith** is one large application where every feature is built and deployed together. **Microservices** split an
application into small, independent services, such as search, basket, payment and notifications. Each service has its
own team and can be changed, deployed and scaled on its own. Microservices are often packaged as containers.

## Kubernetes

Running a few containers by hand is easy. Running thousands across many machines is not. **Kubernetes** is open-source
software that runs and manages containers across a cluster of machines. It places containers on machines, restarts
them when they fail, scales them and rolls out new versions. Kubernetes started at Google, which gave it to the
open-source community.

## Serverless

**Serverless** computing lets you run code or containers without managing any servers. The provider handles capacity,
scaling and patching. Serverless services scale up with demand, often down to zero when nothing is happening, and you
pay for what you use rather than for idle machines.

## Spot VMs

**Spot VMs** use a cloud provider's spare capacity at a large discount compared with standard VMs. The catch: the
provider can stop them at short notice when it needs the capacity back. They suit fault-tolerant work that can pause
and resume, such as batch processing, rendering or some testing. They don't suit a checkout page. Check the current
pricing page for the discount.

## Autoscaling, load balancing and managed services

- **Autoscaling** adds capacity when demand rises and removes it when demand falls.
- **Load balancing** spreads incoming traffic across healthy instances, so no single machine is overwhelmed and a failed
  one stops receiving requests.
- **Managed services** are services where the provider runs the platform (servers, patching, backups, scaling), so your
  team spends its time on the application instead.

| Term | What you manage | Good for |
|---|---|---|
| VM | Operating system and everything above it | Full control, existing software |
| Container | The application and its packaging | Portability, fast starts |
| Kubernetes | Containers and cluster settings | Many containers at scale |
| Serverless | Only your code or container | Least operations, spiky traffic |

## A worked example

The ticket seller splits its site into microservices: search, seat map, basket and payment. Each runs in containers on
a Kubernetes cluster. A load balancer spreads visitors across healthy containers. When the tour is announced,
autoscaling adds containers for the seat map and basket. Image processing for the band's photos runs on Spot VMs
overnight, because it can be restarted if interrupted. The confirmation emails run on a serverless service that costs
nothing when no one is buying.

## Try it

1. Think of an app you use every day and list four features it has.
2. Decide which features could be separate microservices.
3. For each one, say whether it needs to run all the time or only when something happens.

## Exam tips

- Containers **share the host kernel**; VMs each have **their own operating system**.
- **Spot VMs** suit fault-tolerant, interruptible work, not critical always-on services.
- **Autoscaling** changes capacity; **load balancing** spreads traffic. Scenarios often need both.
- **Serverless** means no servers to manage and paying for use.

## Key terms

- **Virtual machine (VM)**: a software computer with its own operating system on shared hardware.
- **Container**: an application packaged with its dependencies, sharing the host kernel.
- **Microservices**: an application split into small services deployed independently.
- **Kubernetes**: open-source software that runs and manages containers across machines.
- **Serverless**: running code without managing servers, paying for use.
- **Spot VM**: discounted spare capacity that can be stopped at short notice.
- **Autoscaling / load balancing**: adjusting capacity / spreading traffic across instances.
- **Managed service**: a service where the provider runs the platform.
