# The shared responsibility model on AWS, Azure and Google Cloud

A company moves its customer database to the cloud. A few months later, the data turns up on the internet. Was the provider hacked? In most real cases, no. A storage bucket was left public, or an access key was pasted into a public code repository. The **shared responsibility model** explains why: the provider secures the cloud itself, and you secure what you put in it.

## The idea

Security in the cloud is split between two parties.

- **The provider** secures the cloud: the buildings, the hardware, the global network and the virtualisation layer that keeps customers apart.
- **The customer** secures what they put in the cloud: their data, their users, their applications and the way they configure each service.

Think of renting a flat. The landlord fixes the roof and the wiring. Locking your door, and deciding who gets a key, is up to you.

## One model, three names

All three big providers use the same idea, with different wording:

| Provider | How it describes the model |
|---|---|
| AWS | "Security **of** the cloud" (AWS) versus "security **in** the cloud" (the customer) |
| Microsoft Azure | The **shared responsibility model**, with a chart showing how duties shift by service type |
| Google Cloud | **Shared fate**, which builds on shared responsibility: Google adds secure defaults, blueprints and guidance to help customers get their part right |

The wording differs; the division of work is essentially the same. Google's word "fate" is a reminder that a breach hurts both sides, so the provider has a reason to help you get your part right.

## How the line moves

Picture a stack of layers, from the bottom up: physical facilities, hardware, virtualisation, operating system, application, identities, data. The question is where the line falls between the provider's layers and yours.

| Layer | On-premises | IaaS | PaaS | SaaS |
|---|---|---|---|---|
| Facilities, hardware, virtualisation | You | Provider | Provider | Provider |
| Operating system and patching | You | **You** | Provider | Provider |
| Network controls (firewall rules) | You | You | Shared | Provider |
| Application code and its settings | You | You | **You** | Provider |
| Identities, access and data | You | You | You | **You** |

- With **IaaS**, such as a virtual machine, you patch the guest operating system, configure its firewall rules and secure everything you install.
- With **PaaS**, such as a managed database or an app platform, the provider patches the platform. You secure your code, its settings and who can connect.
- With **SaaS**, such as an email or CRM service, you mostly manage users, access and your data.

## Always yours, in every model

Some duties never move to the provider, whatever the service type:

- **Your data** and who can see it.
- **Identities and access**: user accounts, permissions and keys.
- **Devices and accounts**: the laptops and phones your users sign in from, and protecting the accounts themselves.
- **Configuration choices**: every setting you change, such as making something public.

## Where things really go wrong

Most cloud security failures happen on the customer's side of the line. Common examples:

- A storage bucket set to public by mistake.
- A database port open to the whole internet.
- Access keys leaked in code, logs or chat messages.
- Administrator accounts without multi-factor authentication (MFA).

None of these is a flaw in the provider's platform. Each one is a configuration choice.

## A worked example

The same customer database, three ways:

1. **On a virtual machine (IaaS)**: you install the database software, patch the operating system and the database, set the firewall rules, manage database users, encrypt the data and take backups. The provider secures the host and the data centre.
2. **On a managed database service (PaaS)**: the provider patches the operating system and the database engine and runs the backups you configure. You decide who can connect, from which networks, with which users, and whether data is encrypted with your own keys.
3. **Inside a SaaS CRM**: the provider runs the whole application. You decide which staff have accounts, what each can see, whether MFA is required, and what customer data you put in.

In all three, if an employee shares a password or a record is exported to the wrong person, that is your responsibility.

## Try it

1. Search for the shared responsibility page of AWS, Microsoft Azure and Google Cloud's shared fate page.
2. Find the chart or table on each page.
3. For a virtual machine, note who patches the operating system on each provider. The answer should be the same: you.
4. Nothing was created, so there is nothing to clean up.

## Common mistakes

- Assuming "it's in the cloud, so the provider secures it". The provider secures the platform, not your settings.
- Thinking SaaS needs no security work. Users, access and data are still yours.
- Forgetting that a managed service still has settings you must check, such as public network access.
- Leaving MFA off for administrator accounts.

## Key terms

- **Shared responsibility model**: the split of security duties between provider and customer.
- **Security of the cloud**: the provider's part, covering facilities, hardware, network and virtualisation.
- **Security in the cloud**: the customer's part, covering data, identities, applications and configuration.
- **Shared fate**: Google Cloud's name for its approach, adding secure defaults and guidance on top of shared responsibility.
- **Guest operating system**: the operating system inside your virtual machine, which you patch on IaaS.
- **MFA**: multi-factor authentication, a second proof of identity beyond a password.
