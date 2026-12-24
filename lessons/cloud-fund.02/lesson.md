# How a cloud provider works: data centres, virtualisation and APIs

You click a button in a web console, and a minute later a new server is running somewhere in the world. Nobody plugged in a cable for you. This page explains what sits behind that button: buildings full of hardware, software that slices the hardware into many machines, and APIs that let you ask for resources yourself.

## Data centres and regions

A **data centre** is a building full of racks. Each rack holds servers, storage devices and network switches. Around them the building provides what the hardware needs to run safely all day, every day:

- **Power**, with backup supplies and generators.
- **Cooling**, because thousands of servers produce a lot of heat.
- **Physical security**: fences, guards, cameras and controlled entry.
- **Fast network links** to other data centres and to the internet.

Providers group data centres into **regions**, which are geographic areas such as a region in Mumbai or in Frankfurt. You choose a region when you create most resources. How regions and zones are laid out is a topic of its own.

## Virtualisation: many machines on one server

A modern physical server is far more powerful than most single applications need. **Virtualisation** solves this. A piece of software called a **hypervisor** runs on the physical server (the **host**) and creates several **virtual machines** (VMs, the **guests**). Each VM has its own operating system, its own share of processor, memory and disk, and it is isolated from the others. One customer's VM cannot see into another's.

Think of a block of flats: one building, many separate homes, each with its own lock.

Common hypervisors include:

| Hypervisor | Where you meet it |
|---|---|
| KVM | Built into Linux; widely used by cloud providers |
| Xen | An open-source hypervisor used in early public clouds |
| Hyper-V | Microsoft's hypervisor, which Azure is built on |
| AWS Nitro System | A custom design by AWS that moves much of the virtualisation work onto dedicated hardware |

You never manage the hypervisor in a public cloud. The provider does, and it is part of what the provider secures for you.

## Beyond virtual machines

The same pooling idea applies to more than servers:

- **Storage**: your data is spread across many disks and machines. A virtual disk you attach to a VM is really a slice of a large storage system, often with several copies.
- **Networks**: a **software-defined network** is laid over the physical cables and switches. Your private network in the cloud exists in software, kept separate from other customers' networks that share the same hardware.

## Control plane and data plane

Cloud services are usually split into two parts:

- The **control plane** takes your requests to create, change or delete resources. It checks who you are, records what you asked for and tells the hardware what to do.
- The **data plane** is where your workload actually runs: the VM serving web pages, the disk storing your files, the network carrying your traffic.

The split matters because each part can fail or be limited separately. If the control plane has a problem, you may be unable to create new servers for a while, yet your existing servers keep running.

## Everything is an API

An **API** (application programming interface) is a defined way for software to ask another piece of software to do something. Every cloud action, whether from the web console, the command line or your own code, ends up as the same kind of API request to the control plane.

This is what makes **self-service** and **automation** possible. Because a request is just a message, a script can create a hundred servers as easily as you can create one by hand, and a tool can rebuild an environment exactly the same way every time.

## Economies of scale

Providers buy hardware, land and power in enormous volumes, and they spread the cost across a very large number of customers. The result is that each customer usually pays less for a server than it would cost to buy, house and run one of their own, especially for small or changing workloads.

## A worked example

Ravi wants a small Linux server for a test website.

1. He picks a region and a size in the console and clicks **Create**.
2. The console sends an API request to the provider's control plane in that region.
3. The control plane checks his identity and permissions, then finds a physical host with free capacity.
4. The hypervisor on that host starts a new VM from a Linux image. A virtual disk is carved from the storage system, and the VM joins Ravi's software-defined network.
5. The data plane now runs his server. If Ravi's colleague had sent the same request from a script, the result would be identical.

## Try it

1. Open the public documentation for virtual machines on AWS, Azure or Google Cloud.
2. Find the page that describes the service's API or its command-line reference.
3. Pick one action, such as creating or stopping a virtual machine, and note that the console button and the command do the same thing.
4. Nothing was created, so there is nothing to clean up.

## Common mistakes

- Thinking a VM is a physical server set aside for you. It is a slice of a shared host, unless you pay for a dedicated option.
- Assuming that a control plane problem stops running workloads. Usually it only stops changes.
- Treating the console as different from the API. The console is just one client of the API.
- Believing cloud is always cheaper. Economies of scale lower the price per unit, but you still pay for everything you leave running.

## Key terms

- **Data centre**: a building with racks of servers, storage and network gear, plus power, cooling and security.
- **Region**: a geographic area where a provider groups its data centres.
- **Hypervisor**: software that runs several isolated virtual machines on one physical server.
- **Virtual machine (VM)**: a software computer with its own operating system, running on a shared host.
- **Software-defined network**: a network built in software on top of physical hardware.
- **Control plane**: the part of a service that handles create, change and delete requests.
- **Data plane**: the part that runs your workload and carries your data.
- **API**: a defined way for software to request actions from other software.
