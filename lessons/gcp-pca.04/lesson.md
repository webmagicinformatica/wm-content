# High availability and failover design: zonal, regional and multi-region architectures

An online shop runs on two virtual machines and one database, all in the same zone. One afternoon that zone has a problem. Both VMs and the database become unreachable, and the shop is down until the zone recovers. Nothing in the design was broken; it simply had nowhere else to go. High availability design is about giving every part of the system somewhere else to go.

## Availability targets and what they allow

Availability is the share of time a service works for its users. Each extra "nine" cuts the downtime you're allowed:

| Target | Downtime allowed in a 30-day month (approximately) |
|---|---|
| 99% | about 7 hours |
| 99.9% | about 43 minutes |
| 99.95% | about 22 minutes |
| 99.99% | about 4 minutes |

Higher targets cost more: more copies of everything, more automation, more testing. The target comes from the business requirement, not from what is technically possible.

## Failure domains

Google Cloud resources live in one of three scopes:

- **Zonal:** a VM, a zonal persistent disk, a zonal GKE cluster. A zone failure takes them down.
- **Regional:** a regional managed instance group, a regional GKE cluster, a Cloud SQL instance with high availability, a regional Cloud Storage bucket, Cloud Run services. They survive the loss of one zone.
- **Multi-regional or global:** multi-region or dual-region Cloud Storage buckets, Spanner multi-region configurations, the global external Application Load Balancer, Cloud DNS. They survive the loss of a region. BigQuery multi-region datasets don't survive the loss of a region on their own: use cross-region dataset replication or managed disaster recovery.

## Patterns

- **Across zones in one region:** a regional managed instance group or regional GKE cluster spread over three zones; Cloud SQL with high availability (a standby in another zone and automatic failover); regional persistent disks for stateful VMs. This is the usual answer for 99.9% to 99.95%.
- **Across regions:** the same stack in two regions behind a global external Application Load Balancer. Health checks find unhealthy backends and the load balancer sends users to healthy ones automatically.
  - **Active-active:** both regions serve traffic all the time. Fast failover, higher cost, needs data that works in both places (for example Spanner multi-region).
  - **Active-passive:** one region serves, the other waits with replicated data (for example a Cloud SQL cross-region read replica that you promote). Cheaper, slower to fail over.

## Remove single points of failure

Look for anything there is only one of:

- **Databases:** turn on Cloud SQL high availability or use a regional or multi-region service.
- **Connectivity:** HA VPN uses two interfaces and needs two tunnels to a redundant peer for its 99.99% SLA; Cloud Interconnect needs connections in more than one edge availability domain.
- **NAT and egress:** Cloud NAT is a managed, regional service, but plan IP addresses and ports for scale.
- **DNS and certificates:** use managed services such as Cloud DNS and Certificate Manager.
- **People and process:** a failover that only one person knows how to run is also a single point of failure.

## Composite availability

When a request passes through several components in a chain, multiply their availabilities. Three components at 99.9% each give about 99.7% together, which is lower than any one of them. Redundant components in parallel raise availability. This is why a design for a 99.9% target usually needs each layer to be better than 99.9%, or to have redundancy.

## Flexibility of cloud resources

High availability also means replacing failed parts automatically: instance templates and managed instance groups recreate VMs, GKE reschedules Pods, Cloud Run starts new instances. Treat servers as replaceable, not as pets to be nursed back to health.

## Worked example: a 99.9% customer-facing site

Requirement: 99.9% availability for customer-facing web apps that run in containers.

1. Run the apps on a **regional GKE cluster** (or Cloud Run, which is regional).
2. Put a **global external Application Load Balancer** in front, with health checks.
3. Use **Cloud SQL with high availability** for the relational database.
4. Store files in a **regional or dual-region Cloud Storage bucket**.
5. Add a second region only if the business needs to survive a regional outage, and accept the extra cost.

## Try it

1. Pick a system you know and list every component in the request path.
2. Mark each one zonal, regional or global.
3. Circle every single point of failure and write the Google Cloud option that removes it.
4. Multiply the availabilities of the chain to see why redundancy matters.
5. Nothing to clean up: this is a design exercise.

## Exam tips

- "Survive a zone failure" points to regional resources; "survive a region failure" points to multi-region designs and global load balancing.
- A single VM or a zonal database never meets a high-availability requirement on its own.
- Active-passive with replicated data is the cheaper answer when some failover time is acceptable.
- HA VPN needs two tunnels to a redundant peer for its 99.99% SLA.

## Key terms

- **Failure domain:** the scope a failure takes down: zone, region or global.
- **Failover:** moving traffic or a role to a healthy copy.
- **Active-active / active-passive:** both copies serve, or one waits on standby.
- **Composite availability:** the combined availability of components in a chain.
