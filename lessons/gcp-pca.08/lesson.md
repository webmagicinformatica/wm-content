# GKE architecture for production: multi-cluster, fleets and container networking

A company runs its containerised apps on a few Kubernetes clusters in its own data centre. Each cluster was set up by a different team, monitoring is inconsistent, and an outage last month came from a cluster nobody had upgraded in a year. Moving to Google Kubernetes Engine (GKE) is the chance to design a platform: the right cluster mode and topology, networking that scales, and one way to manage many clusters, including the ones that stay on-premises.

## Cluster mode: Autopilot by default

- **Autopilot:** Google manages nodes, scaling, security settings and upgrades; you pay for the resources your Pods request. It's the recommended default for most workloads.
- **Standard:** you manage node pools yourself. Choose it when you need node-level control, such as specific machine types, custom node images or settings Autopilot doesn't allow.

## Topology and access

- **Regional clusters** run the control plane and nodes across several zones, so a zone failure doesn't take the cluster down. Zonal clusters are cheaper but are a single point of failure.
- **Private nodes** have only internal IP addresses. Control-plane access is limited with authorised networks or through the **DNS-based endpoint**, which uses IAM rather than IP allowlists.
- **Release channels** (Rapid, Regular, Stable, Extended) keep clusters upgraded automatically; **maintenance windows and exclusions** control when upgrades happen; **surge upgrades** and blue-green node upgrades limit disruption.

## Container networking

- **VPC-native clusters** give Pods and Services IP addresses from **alias IP ranges** (secondary ranges) in the VPC, so Pods are routable in the VPC and to connected networks. They're the default and needed by many features.
- **Plan IP ranges early.** Pod ranges are large; overlapping ranges with on-premises networks block hybrid connectivity later.
- **GKE Dataplane V2** (based on eBPF) provides network policy enforcement and logging.
- **Network policies** control which Pods can talk to each other.

## Exposing services

- **Services** give stable addresses inside the cluster.
- **Ingress** and the **Gateway API** (recommended for new designs) create Google Cloud load balancers.
- **Container-native load balancing** sends traffic straight to Pods through network endpoint groups, skipping an extra hop through nodes.

## Many clusters: fleets

A **fleet** groups clusters (in one project or across projects, on Google Cloud, on-premises and on other clouds) so you manage them as one. Fleet features include:

- **Multi-cluster Gateway** and **multi-cluster Services:** one entry point that sends users to the nearest healthy cluster, and services that span clusters. Useful for regional failover.
- **Config Sync:** apply the same configuration from Git to every cluster.
- **Policy Controller:** enforce policies (for example "no privileged containers") across the fleet.
- **Cloud Service Mesh:** traffic management, mutual TLS and observability between services.

Many of these used to be sold as GKE Enterprise; Google has been folding them into GKE editions, so check the current pricing page for which features need what.

## Hybrid and multicloud

**GKE on-premises** (on VMware or bare metal) and **attached clusters** on other clouds join the same fleet. You get one place to see clusters, one way to apply configuration and policy, and consistent logging and monitoring, which is exactly what a company with "multiple container-based environments" needs.

## Worked example: one platform for many environments

Requirements: consistent management of container apps across cloud and on-premises; 99.9% availability; automatic scaling.

1. Two **regional Autopilot clusters** in two regions for customer-facing apps.
2. **GKE on-premises** clusters for workloads that must stay in the data centre, registered to the same **fleet**.
3. **Config Sync** and **Policy Controller** across the fleet, so every cluster has the same baseline.
4. A **multi-cluster Gateway** in front of the cloud clusters for failover between regions.
5. VPC-native networking with Pod ranges planned not to overlap with on-premises ranges.

## Try it

1. In Cloud Shell, create a small Autopilot cluster: `gcloud container clusters create-auto demo-ap --location=us-central1`
2. Read its networking: `gcloud container clusters describe demo-ap --location=us-central1 --format="value(ipAllocationPolicy.clusterIpv4CidrBlock,releaseChannel.channel)"`
3. Note the Pod range and the release channel.
4. Clean up: `gcloud container clusters delete demo-ap --location=us-central1 --quiet` (Autopilot charges for running Pods and a cluster management fee, so delete it when done).

## Exam tips

- "Consistent management of container environments across cloud and on-premises" points to GKE fleets with Config Sync and Policy Controller.
- A regional cluster survives a zone failure; a multi-cluster Gateway or global load balancer across regional clusters survives a region failure.
- Overlapping Pod IP ranges with on-premises networks is a classic design mistake.
- Prefer Autopilot unless the question needs node-level control.

## Key terms

- **Autopilot / Standard:** Google manages nodes, or you do.
- **VPC-native cluster:** Pods get routable IP addresses from alias ranges.
- **Fleet:** a group of clusters managed together.
- **Multi-cluster Gateway:** one load-balanced entry point across clusters.
- **Config Sync / Policy Controller:** consistent configuration and policy across a fleet.
