# Cloud migration terms: workloads, discovery and the six Rs

A retailer runs two hundred applications in its own data centre. The lease ends in eighteen months, and the board
asks a simple question: "What do we move to the cloud, and how?" Nobody can answer yet, because nobody has a complete
list of what runs where. Every migration starts with the same steps: know what you have, then decide, one workload at a
time, how much to change it on the way.

## Workloads

A **workload** is an application or service together with everything it needs to run: its servers, databases,
storage, network connections, licences and the data it uses. A payroll system is a workload. So is the website, the
reporting database and the nightly batch job. Migration plans are made per workload, because each one has different
dependencies, risks and value.

## Discovery and assessment

**Discovery** builds an inventory of what you run: servers, applications, databases, how much they are used, what
they cost and which systems depend on each other. **Assessment** uses that inventory to decide what to move, in which
order and with which approach.

Google Cloud's **Migration Center** helps with both. It collects data about your existing environment, groups servers
into applications, estimates what they would cost on Google Cloud and helps you plan the migration in waves.

Discovery often finds surprises: servers nobody uses, two systems doing the same job, or a forgotten dependency that
would have broken a move.

## The six Rs

After assessment, each workload gets one of six approaches.

| Approach | Also called | What happens | Example |
|---|---|---|---|
| **Retire** | | Switch it off | An old reporting tool nobody opens |
| **Retain** | | Keep it where it is for now | A system with a contract or regulation that ties it to its site |
| **Rehost** | Lift and shift | Move it as it is | Copy a VM to Compute Engine with Migrate to Virtual Machines |
| **Replatform** | Move and improve | Small changes to use managed services | Move the database to Cloud SQL, or package the app in containers |
| **Refactor** | | Change the code to use cloud services | Split a monolith into services that scale on their own |
| **Reimagine** | | Rebuild or replace it in a cloud-native way | Replace a custom CRM with a SaaS product, or redesign the process |

### Retire and retain

**Retire** is the cheapest migration: the workload simply stops. **Retain** means "not now". The workload stays where
it is, perhaps because it is about to be replaced or because a contract or regulation requires it. Retained workloads
are reviewed again later.

### Rehost: lift and shift

**Rehost** moves a workload as it is, usually from a server in your data centre to a virtual machine on Compute Engine.
**Migrate to Virtual Machines** copies and moves the VMs for you. Rehosting is fast and low risk, and it frees you from
the data centre quickly. But the application works as before: you get few of the cloud's deeper benefits.

### Replatform: move and improve

**Replatform** makes small changes during the move. You might move the database to a managed service such as Cloud SQL,
so Google handles backups and patching, or package the application in containers. The code itself changes little.

### Refactor

**Refactor** changes the application's code and architecture to use cloud services properly: for example, splitting it
into smaller services that scale independently. It takes more time and skill, and gives more benefit.

### Reimagine

**Reimagine** rebuilds the workload in a cloud-native way, or replaces it, sometimes with a software-as-a-service (SaaS)
product. It is the most effort and the most change, and it can transform how the business works.

## The trade-off

The six Rs sit on a line. Toward rehost, you get speed and low risk. Toward refactor and reimagine, you get more benefit
(scalability, lower running costs, faster releases) and need more effort, time and skill. Most organisations use a mix:
rehost many workloads to leave the data centre on time, then modernise the most valuable ones later.

## A worked example

The retailer's discovery finds 200 applications.

- 30 old tools nobody uses: **retire**.
- 10 systems tied to in-store hardware: **retain** for now.
- 120 ordinary business applications: **rehost** to Compute Engine to meet the lease deadline.
- 25 applications with self-managed databases: **replatform** onto managed databases.
- The online shop, which must scale for sales events: **refactor** into containerised services.
- The in-house HR system: **reimagine** by replacing it with a SaaS product.

## Try it

1. List five applications you know, at work or as a customer.
2. For each, write one sentence on what it depends on.
3. Choose one of the six Rs for each and write why.

## Exam tips

- **Rehost** is lift and shift; **replatform** is move and improve. Don't confuse either with **refactor**, which changes the code.
- A scenario with a **hard deadline** and little change usually points to **rehost**.
- A scenario about **inventorying servers and dependencies** points to **discovery and assessment** with Migration Center.
- Replacing a custom system with a **SaaS** product is **reimagine**.

## Key terms

- **Workload**: an application or service and everything it needs to run.
- **Discovery and assessment**: inventorying what you run, then deciding what to move and how.
- **Retire / retain**: switch off / keep in place for now.
- **Rehost (lift and shift)**: move as it is.
- **Replatform (move and improve)**: small changes, such as a managed database.
- **Refactor**: change the code to use cloud services.
- **Reimagine**: rebuild or replace in a cloud-native way.
