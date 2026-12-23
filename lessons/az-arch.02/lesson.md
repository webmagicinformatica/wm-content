# Cloud Adoption Framework for Azure: strategy, plan, ready, adopt, govern, secure and manage

A company decides to "move to the cloud". Six months later it has forty subscriptions nobody owns, three different network designs and a bill no one can explain. The technology worked; the adoption didn't. The Cloud Adoption Framework for Azure exists to prevent exactly that.

## What the framework is

The **Cloud Adoption Framework for Azure** (CAF) is Microsoft's guidance for the whole journey of adopting the cloud, from the business reasons to running workloads day to day. Where the Well-Architected Framework helps you design one workload well, CAF helps an organisation adopt the cloud well: many workloads, many teams, over years.

## The methodologies

| Methodology | Main question | Typical output |
|---|---|---|
| **Strategy** | Why are we adopting the cloud? | Motivations, business outcomes, a business case |
| **Plan** | What will we move or build, and who will do it? | Digital estate inventory, skills plan, adoption plan |
| **Ready** | Is the environment ready for workloads? | Azure landing zones |
| **Adopt** | How do we migrate, modernize and innovate? | Migrated and new workloads |
| **Govern** | How do we control risk and cost? | Policies, cost and security baselines |
| **Secure** | How do we protect the estate? | Security posture, Zero Trust practices |
| **Manage** | How do we run it day to day? | Operations baseline, monitoring, recovery |

Strategy, Plan, Ready and Adopt happen roughly in order for each wave of workloads. Govern, Secure and Manage run continuously around them.

## Plan: the digital estate and rationalisation

The **digital estate** is the inventory of everything the organisation runs: servers, applications, databases and their owners. **Rationalisation** decides what happens to each workload:

- **Retire:** switch it off; nobody needs it.
- **Retain:** keep it where it is for now.
- **Rehost:** move it as it is (lift and shift), for example to Azure virtual machines.
- **Replatform:** move it with small changes, for example to a managed database.
- **Refactor:** change the code to use cloud services better.
- **Rearchitect:** change the architecture, for example into microservices.
- **Rebuild:** write it again cloud-native.
- **Replace:** buy a SaaS product instead.

## Ready: landing zones

**Ready** prepares the environment before workloads arrive. In CAF that means **Azure landing zones**: subscriptions already set up with identity, networking, policy, security and management, so each new workload lands somewhere safe and consistent.

## Govern, Secure and Manage

- **Govern** identifies cloud risks, documents policies to manage them (cost, security, compliance, resource consistency) and enforces and monitors them, mostly with Azure Policy and Microsoft Cost Management.
- **Secure** applies a security methodology across the estate, built on Zero Trust.
- **Manage** defines the operations baseline: monitoring, patching, backup, recovery and support.

## Tools

- **Strategy and plan templates** to write motivations, outcomes and the adoption plan.
- **Azure Migrate business case** to compare on-premises cost with Azure.
- **Governance benchmark** and assessments on Microsoft Learn.
- **Azure landing zone accelerators** to deploy landing zones from the portal, Bicep or Terraform.

## Worked example

A bank wants to close one datacentre within 18 months. **Strategy:** the outcome is lower datacentre cost and faster product releases. **Plan:** the digital estate has 400 servers; rationalisation retires 60, rehosts 250, replatforms 70 databases to managed services and replaces the email system with SaaS. **Ready:** platform landing zones for identity, connectivity and management, and application landing zones for the workloads. **Adopt:** migrations in waves, low-risk systems first. **Govern, Secure, Manage:** policies for allowed regions and tags, Defender for Cloud, backup and monitoring baselines.

## Try it

1. List five applications you know, real or imaginary.
2. For each one, choose a rationalisation option and write a one-line reason.
3. Decide which CAF methodology each of these belongs to: "set up the hub network", "choose allowed regions", "write the business case".

## Exam tips

- "Prepare subscriptions, networking and policy before migrating" is the **Ready** methodology: landing zones.
- Rehost means no code changes; replatform means small changes; refactor and rearchitect mean code or design changes.
- Govern and Manage are continuous, not one-off steps.

## Key terms

- **Digital estate:** the inventory of workloads and assets an organisation runs.
- **Rationalisation:** deciding what to do with each workload.
- **Landing zone:** a prepared environment, with policies and shared services, that workloads are deployed into.
- **Adoption plan:** the backlog of workloads and the order in which they move.
