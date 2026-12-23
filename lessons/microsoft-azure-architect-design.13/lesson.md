# Authorizing access to on-premises resources: Microsoft Entra Private Access, application proxy and Kerberos

The company's expense app still runs on a server in the datacentre. Staff working from home need it, and today that means a full VPN that drops them onto the whole internal network. The security team wants something narrower: access to that one app, for the right people, from healthy devices, with multifactor authentication. Microsoft Entra can authorize access to on-premises resources without opening the network.

## Start with hybrid identity

Every option here assumes users exist in **Microsoft Entra ID**, synchronised from Active Directory with Cloud Sync or Connect Sync. The on-premises app still trusts Active Directory; Microsoft Entra ID becomes the front door that decides who may reach it.

## Microsoft Entra application proxy

**Application proxy** publishes on-premises **web applications** to remote users:

- a lightweight **private network connector** runs inside your network and makes only **outbound** connections to Microsoft Entra, so you open no inbound firewall ports;
- users go to an external URL, **sign in with Microsoft Entra ID** (pre-authentication) and are checked by **Conditional Access** (MFA, compliant device);
- the connector forwards the request to the internal app.

For apps that use **Integrated Windows Authentication**, the connector uses **Kerberos constrained delegation (KCD)** to sign the user into the app, so they get single sign-on. Header-based and other SSO methods are also supported.

## Microsoft Entra Private Access

**Microsoft Entra Private Access** is part of **Global Secure Access**, Microsoft's security service edge. It provides **zero trust network access (ZTNA)** to private resources on **any port and protocol**: file shares (SMB), RDP, SSH, databases and non-web apps, not just websites.

- Users run the **Global Secure Access client** on their devices.
- Admins define **apps** by FQDN or IP and port, and assign users and groups to each one.
- **Conditional Access** applies per app, and the same private network connectors carry the traffic.
- It is designed to **replace broad VPN access**: users reach only the apps assigned to them.

## Azure Arc for servers

**Azure Arc-enabled servers** bring on-premises (and other-cloud) servers under Azure management. Each server gets an **Azure resource identity** in Azure Resource Manager, so you can:

- apply **Azure RBAC** and **Azure Policy** to on-premises servers,
- let admins **sign in with Microsoft Entra ID** to supported Windows and Linux servers,
- use managed identity on the server to reach Azure resources without secrets.

## Choosing the option

| Requirement | Recommend |
|---|---|
| Remote users reach an internal **web** app, no VPN, MFA required | Application proxy |
| Single sign-on to an IIS app with Windows authentication | Application proxy with KCD |
| Access to **any TCP/UDP** app or file share, per app, replacing VPN | Microsoft Entra Private Access |
| Manage on-premises servers with Azure RBAC and Policy | Azure Arc-enabled servers |
| Legacy apps moved to Azure need Kerberos or LDAP | Microsoft Entra Domain Services |

## Worked example

The expense app (IIS, Windows authentication) is published with **application proxy**: external URL, Entra pre-authentication, a Conditional Access policy requiring MFA and a compliant device, and **KCD** for single sign-on. Finance also needs an on-premises file share and an old desktop app on a custom TCP port, so they get **Microsoft Entra Private Access** apps for exactly those two targets. The full VPN is retired. The servers themselves are onboarded to **Azure Arc** so the operations team manages them with Azure Policy and Entra sign-in.

## Try it

1. In the Microsoft Entra admin center, open **Global Secure Access** and read the **Private Access** overview.
2. Open **Entra ID > Enterprise apps > New application > Add an on-premises application** to see the application proxy settings (internal URL, external URL, pre-authentication).
3. Note what a connector would need: a Windows server with outbound access to Microsoft Entra.
Nothing to clean up if you only looked. Global Secure Access features need the right licences; check the current documentation.

## Exam tips

- "No inbound ports" and "publish an internal web app" point to application proxy.
- "Windows authentication single sign-on" adds Kerberos constrained delegation.
- "Any protocol, per-app access, replace the VPN" points to Microsoft Entra Private Access.
- "Govern on-premises servers from Azure" points to Azure Arc.

## Key terms

- **Application proxy:** publishes on-premises web apps through outbound-only connectors with Entra pre-authentication.
- **Private network connector:** the on-premises agent used by application proxy and Private Access.
- **Kerberos constrained delegation:** lets the connector sign users into Windows-authentication apps.
- **Zero trust network access:** per-app access decided by identity and device, instead of network location.
- **Azure Arc-enabled server:** a non-Azure server represented and managed as an Azure resource.
