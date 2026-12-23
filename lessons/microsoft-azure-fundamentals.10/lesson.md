# IaaS, PaaS and SaaS: what each gives you and when to use it

A company has three jobs. It must move an old accounting application to the cloud without changing it. Its developers are building a new web app and don't want to look after servers. And its staff need email and document sharing by next week. Each job fits a different **cloud service type**: **IaaS**, **PaaS** or **SaaS**. The exam expects you to describe each one and pick the right one for a scenario.

## A food analogy

- **IaaS** is like **renting a kitchen**: the room, oven and fridge are provided, but you buy the ingredients, cook and clean.
- **PaaS** is like **ordering a meal kit**: the ingredients and recipe arrive ready; you just do the cooking.
- **SaaS** is like **eating at a restaurant**: you choose from the menu and enjoy the meal.

## Infrastructure as a service (IaaS)

**IaaS** is the **most flexible** service type. You **rent** servers, storage and networking from the provider. The provider runs the physical hardware; **you manage the operating system, middleware, runtime, applications and data**.

- **Azure example**: **Azure Virtual Machines**.
- **Use cases**:
  - **Lift-and-shift migration**: move existing servers to the cloud as they are.
  - **Test and development**: build and tear down environments quickly.
  - Workloads that need **full control** of the operating system or special software.

## Platform as a service (PaaS)

**PaaS** gives you a **managed platform** for building and running applications. The provider manages the **hardware, operating system, runtime and middleware**; **you manage your application and data**.

- **Azure examples**: **Azure App Service**, **Azure SQL Database**, **Azure Functions**.
- **Use cases**:
  - **Development frameworks**: build apps faster on ready-made building blocks.
  - **Analytics and business intelligence**: analyse data without running database servers.
  - Teams who want to **focus on code**, not servers.

## Software as a service (SaaS)

**SaaS** is a **complete application** that you use over the internet, usually through a browser or app, on a **subscription**. The provider runs **everything**; **you manage your data, your users and their devices**.

- **Examples**: **Microsoft 365** (email, documents, Teams), customer relationship management (CRM) apps.
- **Use cases**:
  - **Email and messaging**.
  - **Business productivity** apps.
  - **Finance and expense** tracking.

## Comparing the three

| | IaaS | PaaS | SaaS |
|---|---|---|---|
| You get | Virtual hardware | A platform to run your code | A finished application |
| You manage | OS, runtime, apps, data | Apps and data | Data, users, devices |
| Provider manages | Physical hardware | Hardware, OS, runtime | Everything else |
| Control | **Most** | Medium | **Least** |
| Effort | **Most** | Medium | **Least** |
| Azure example | Virtual Machines | App Service, SQL Database | Microsoft 365 |

As you move from IaaS to PaaS to SaaS, you give up **control** in exchange for **less management work**.

## Choosing for each job

1. The **old accounting app** must move unchanged, with its own OS settings: **IaaS** (lift and shift to Azure VMs).
2. The **new web app** should be built without managing servers: **PaaS** (Azure App Service and Azure SQL Database).
3. **Email and documents next week**: **SaaS** (Microsoft 365).

## Exam tips

- **"Full control of the OS"**, **"lift and shift"**: **IaaS**.
- **"Just deploy the code"**, **"no servers to manage"**: **PaaS**.
- **"Ready-to-use application"**, **"subscription software"**: **SaaS**.
- In **every** type, you're responsible for your **data** and **access**.

## Key terms

- **Middleware**: software between the OS and the application, such as a web server or runtime.
- **Lift and shift**: moving an application to the cloud without changing it.
