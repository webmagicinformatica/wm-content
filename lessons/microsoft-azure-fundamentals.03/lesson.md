# The shared responsibility model: who manages what on-premises, in IaaS, PaaS and SaaS

A company moves its customer database to Azure. A month later, someone's password is stolen and customer records leak. Whose fault is it, Microsoft's or the company's? The **shared responsibility model** answers that kind of question before it happens: it spells out which security and management jobs belong to the **cloud provider** and which belong to the **customer**.

## On-premises: you do everything

In your own datacenter, **you are responsible for everything**: the building, power and cooling, the physical servers and network, the operating systems, the applications, the identities and the data. Moving to the cloud hands some of those jobs to the provider.

## Always the provider's job

Whatever service you use, **Microsoft is always responsible** for:

- **Physical datacenters** (buildings, power, cooling, guards).
- **Physical network** (cables and switches between datacenters).
- **Physical hosts** (the servers your resources run on).

## Always the customer's job

Whatever service you use, **you are always responsible** for:

- **Information and data**: what you store and how it's classified and protected.
- **Devices**: the mobile phones and PCs people use to connect.
- **Accounts and identities**: who has access, with what rights, and how they sign in.

This is the big exam point: **in every model, you own your data and who can access it.**

## It varies by service type

Between those two fixed ends, responsibility **shifts** depending on the service type:

| Responsibility | On-premises | IaaS | PaaS | SaaS |
|---|---|---|---|---|
| Information and data | Customer | Customer | Customer | Customer |
| Devices | Customer | Customer | Customer | Customer |
| Accounts and identities | Customer | Customer | Customer | Customer |
| Identity and directory infrastructure | Customer | Customer | **Shared** | **Shared** |
| Applications | Customer | Customer | **Shared** | Provider |
| Network controls | Customer | Customer | **Shared** | Provider |
| Operating system | Customer | Customer | Provider | Provider |
| Physical hosts, network, datacenter | Customer | Provider | Provider | Provider |

### IaaS

With **infrastructure as a service**, such as **Azure Virtual Machines**, Microsoft runs the hardware. You manage the **guest operating system** (including **patching** it), the network controls such as firewall rules, the applications and the data. IaaS gives you the **most control**, and the **most responsibility**, of the cloud models.

### PaaS

With **platform as a service**, such as **Azure App Service** or **Azure SQL Database**, Microsoft also manages the **operating system** and the **runtime**. You manage your application code, its configuration and your data, and you share some responsibilities, such as network controls and identity infrastructure.

### SaaS

With **software as a service**, such as **Microsoft 365**, Microsoft runs the whole **application**. You manage your **data**, your **users' access** and the **devices** they use.

## A worked example

1. The company runs its database on an **Azure VM** (IaaS). It must patch the OS and configure the firewall.
2. Later, it moves to **Azure SQL Database** (PaaS). Microsoft now patches the OS and database engine.
3. In both cases, the stolen password is the **company's** responsibility: accounts and identities always stay with the customer. Enforcing **multifactor authentication** would have helped.

## Exam tips

- **Provider always**: physical datacenter, network and hosts.
- **Customer always**: data, devices, accounts and identities.
- **IaaS**: you patch the OS. **PaaS**: the provider patches the OS. **SaaS**: the provider runs the app.
- Moving from IaaS to PaaS to SaaS, **the provider takes on more**.

## Key terms

- **Shared responsibility model**: the split of security and management duties between provider and customer.
- **Guest operating system**: the OS running inside a virtual machine.
