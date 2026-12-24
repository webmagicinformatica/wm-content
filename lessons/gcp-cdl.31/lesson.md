# Cloud security vs on-premises security: shared responsibility and the CIA triad

A finance director asks a simple question after a move to the cloud: "Is security now Google's problem?" The honest
answer is "partly". Some jobs move to the provider, some stay with you, and some become more important than before.
Understanding that split, and the goals behind every security decision, is the foundation of cloud security.

## On premises: you secure everything

In your own data centre, the organisation is responsible for every layer: the building and its locks, power and
cooling, servers and network equipment, the operating systems, the applications, the data and who can access it.
Security is often built as a **perimeter**: a strong wall around the network, with trust inside it.

## In the cloud: shared responsibility

In the cloud, responsibility is **shared** between the provider and the customer.

- The **provider** secures the infrastructure: data centres, hardware, the global network and the virtualisation layer.
- The **customer** always secures its **data**, its **identities and access** (who can do what) and its
  **configuration** (how services are set up).

Where the line falls depends on the service model:

| Layer | IaaS (for example VMs) | PaaS (for example a managed database) | SaaS (for example email) |
|---|---|---|---|
| Physical infrastructure | Provider | Provider | Provider |
| Operating system | Customer | Provider | Provider |
| Application | Customer | Shared | Provider |
| Data, access and configuration | Customer | Customer | Customer |

The more managed the service, the more the provider takes on, but the last row never moves.

## Shared fate

Google describes its approach as **shared fate**: it doesn't just draw a line and leave the rest to you. It provides
**secure defaults**, security **blueprints** and guidance, and tools that help customers get their part right, because a
customer's breach hurts everyone's trust in the cloud.

## The CIA triad

Every security control serves one or more of three goals, known as the **CIA triad**:

- **Confidentiality**: only the right people can see the data. Encryption and access control protect it.
- **Integrity**: data is correct and hasn't been changed without permission. Checks, logs and controlled access
  protect it.
- **Availability**: systems and data are there when people need them. Redundancy, backups and DDoS protection protect it.

## Control and compliance

Two more ideas complete the cloud security model:

- **Control**: the customer decides who can access what, and where data is stored and processed.
- **Compliance**: meeting the laws, regulations and industry standards that apply to the organisation, such as data
  protection laws or payment card rules. Providers help with certified infrastructure and reports, but the customer
  remains accountable for how it uses the service.

## From perimeter to identities

On premises, security often meant guarding the perimeter. In the cloud, users, services and data are everywhere, so
security shifts to protecting **identities, data and configuration** wherever they are. Each request is checked on who
is asking and what they are allowed to do, not on where it comes from.

## A worked example

A clinic moves its booking system to the cloud. Google secures the data centres, hardware and network. The clinic uses a
managed database, so Google also patches the database software. The clinic still decides which staff can read patient
records (confidentiality), keeps audit logs so changes can be traced (integrity), runs the database in more than one zone
(availability), keeps data in its own country (control), and documents all of this for its health regulator
(compliance).

## Try it

1. Pick a cloud service you use, such as email or file storage.
2. Write which tasks the provider handles and which you still handle.
3. For one piece of data in it, note how confidentiality, integrity and availability apply.

## Exam tips

- In every model, the **customer** is responsible for its **data, access and configuration**.
- The provider takes on more as you move from **IaaS to PaaS to SaaS**.
- **Confidentiality, integrity, availability**: know a control that serves each.
- Cloud security shifts from a **perimeter** to **identities and data**.

## Key terms

- **Shared responsibility model**: the split of security tasks between provider and customer.
- **Shared fate**: Google's approach of actively helping customers secure their part.
- **Confidentiality / integrity / availability**: the CIA triad of security goals.
- **Control**: the customer's power over access and data location.
- **Compliance**: meeting applicable laws, regulations and standards.
