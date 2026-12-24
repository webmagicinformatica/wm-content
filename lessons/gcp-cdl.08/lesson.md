# IaaS, PaaS and SaaS: what you manage and what you hand over

Three teams in the same company all "move to the cloud". The first rents virtual machines and installs its old
application on them. The second hands its code to a platform that runs it automatically. The third stops running its
email servers and signs up for an email service instead. All three use the cloud, but they manage very different
amounts themselves. The three **cloud service models** describe that difference: **IaaS**, **PaaS** and **SaaS**.

## The stack

Every application sits on a stack of layers: the physical data centre and hardware, the network and storage,
virtualisation, the operating system, the runtime (such as a language or framework), the application, and the data.
The question for each service model is: **which layers do you manage, and which does the provider manage?**

## Infrastructure as a Service (IaaS)

With **IaaS**, you rent the basic building blocks: virtual machines, storage and networks. The provider runs the data
centre, hardware and virtualisation. **You manage the operating system and everything above it**: patches, runtime,
application and data.

- **Google Cloud example:** **Compute Engine** virtual machines.
- **Benefits:** the most control and flexibility; good for moving existing applications as they are; any software can
  run.
- **Trade-offs:** the most work for your team, such as patching, scaling and securing the operating system.

## Platform as a Service (PaaS)

With **PaaS**, you bring your code or container, and the provider runs the platform underneath: servers, operating
system, runtime and scaling. **You manage the application and its data.** Serverless services belong at this end of
the spectrum: you don't see servers at all, and you pay only while code runs.

- **Google Cloud examples:** **Cloud Run** and **App Engine**.
- **Benefits:** developers focus on code; faster delivery; automatic scaling; less operations work.
- **Trade-offs:** less control over the environment; you work within the platform's choices.

## Software as a Service (SaaS)

With **SaaS**, you use a complete application over the internet, usually in a browser, and pay by subscription. The
provider runs everything, including the application itself. **You manage your data, your users and their settings.**

- **Google examples:** **Google Workspace** (Gmail, Docs, Meet) and **Gemini Enterprise**.
- **Benefits:** ready to use at once; no infrastructure or software to run; always up to date.
- **Trade-offs:** the least control and customisation; you depend on the provider's features and roadmap.

## Comparing the three

| | IaaS | PaaS | SaaS |
|---|---|---|---|
| You manage | OS, runtime, app, data | App and data | Data, users, settings |
| Provider manages | Hardware, virtualisation | Plus OS, runtime, scaling | Everything else |
| Control | Most | Some | Least |
| Effort for your team | Most | Some | Least |
| Example | Compute Engine | Cloud Run | Google Workspace |

## Shared responsibility moves, but never disappears

As you move from IaaS to SaaS, the provider takes on more of the work and more of the security responsibility. But
some things always stay with you: **your data, who can access it, and how you configure the service**. A SaaS
document shared with "anyone with the link" by mistake is the customer's problem, not the provider's.

## A worked example

| Team | Need | Model |
|---|---|---|
| Finance | Move an old reporting app that needs a specific operating system, quickly | IaaS (Compute Engine) |
| Digital | Launch a new customer web app fast, with scaling handled for them | PaaS (Cloud Run) |
| Everyone | Email, documents and video meetings | SaaS (Google Workspace) |

## Try it

1. List five software tools you use at work or school.
2. For each one, write IaaS, PaaS or SaaS, and who you think patches it.
3. Pick one and write what *you* are still responsible for (data, access, settings).

## Exam tips

- **More control = more responsibility.** IaaS gives the most of both; SaaS the least.
- "Developers want to focus on code, not servers" points to **PaaS** or serverless.
- "Move an existing app as it is, with full control of the OS" points to **IaaS**.
- In every model, the **customer owns its data and access control**.

## Key terms

- **IaaS**: rented infrastructure; you manage the OS and above.
- **PaaS**: a managed platform; you manage the app and data.
- **SaaS**: a complete application; you manage data, users and settings.
- **Serverless**: running code without managing servers, paying only while it runs.
