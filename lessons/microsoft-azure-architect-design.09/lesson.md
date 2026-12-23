# Hybrid identity: Microsoft Entra Connect Sync, Cloud Sync and sign-in options

A manufacturer has 8,000 users in Active Directory Domain Services and is moving applications to Azure and Microsoft 365. Nobody wants a second username and password. The design question is how identities get from Active Directory into Microsoft Entra ID, and how users prove who they are when they sign in.

## Why synchronise

**Hybrid identity** means one identity per person, used both on-premises and in the cloud. Users, groups and some attributes are **synchronised** from Active Directory to Microsoft Entra ID. Active Directory stays the source of authority for those objects; changes made there flow to the cloud.

## Two synchronisation tools

| | Microsoft Entra Cloud Sync | Microsoft Entra Connect Sync |
|---|---|---|
| Where the engine runs | In the cloud; lightweight **provisioning agents** on-premises | On an on-premises server (sync engine and database) |
| Configuration | In the Microsoft Entra admin center | On the server |
| High availability | Several active agents | One active server plus a **staging** server |
| Disconnected forests | Supported | Needs network connectivity to every forest |
| Feature coverage | Growing; some advanced scenarios not yet covered | The broadest, including scenarios Cloud Sync lacks |

Microsoft's 2026 guidance is to **evaluate Cloud Sync first** for new deployments and to use Connect Sync where you need a feature Cloud Sync doesn't support yet. Check Microsoft's current comparison of supported scenarios before you decide, because Cloud Sync gains features over time.

## Sign-in methods

Once users exist in Microsoft Entra ID, there are three ways to check their passwords:

- **Password hash synchronization (PHS):** a hash of the password hash is synchronised to Microsoft Entra ID, which checks sign-ins in the cloud. It is the simplest and most resilient option: sign-in keeps working if the on-premises network is down, and **leaked credential detection** in Microsoft Entra ID Protection can use it.
- **Pass-through authentication (PTA):** lightweight agents on-premises validate passwords against Active Directory in real time. Use it when policy says passwords (even as hashes) must not be stored in the cloud, or when on-premises account states such as logon hours must apply at sign-in. You need several agents for availability.
- **Federation** with Active Directory Federation Services (AD FS) or another federation provider: sign-in is redirected to your own infrastructure. Use it only for requirements the other methods can't meet, because it adds servers to run, patch and keep available.

**Seamless single sign-on** signs users on domain-joined devices inside the corporate network into cloud apps without typing a password, with PHS or PTA. Devices joined to Microsoft Entra ID (or hybrid joined) get SSO through the Primary Refresh Token.

## Microsoft Entra Domain Services

Some applications moved to Azure still need **LDAP, Kerberos or NTLM** and domain join. **Microsoft Entra Domain Services** provides a managed domain in an Azure virtual network, synchronised from Microsoft Entra ID, with no domain controllers for you to run. It is a good fit for lift-and-shift of legacy apps; it is not a full replacement for Active Directory (for example, there are no schema extensions, and forest trusts need the Enterprise SKU or higher). If you need full Active Directory features in Azure, run domain controllers as Azure virtual machines.

## Worked example

The manufacturer's requirements: one identity for users; the least on-premises infrastructure; sign-in must keep working if the datacentre's internet link fails; detect leaked passwords; two legacy apps in Azure need Kerberos. The design: **Cloud Sync** with two agents (no advanced Connect Sync features required); **password hash synchronization** as the sign-in method, with seamless SSO; **Microsoft Entra Domain Services** in the application virtual network for the two legacy apps.

## Try it

1. Open Microsoft Learn's decision guide for choosing between Connect Sync and Cloud Sync.
2. List three requirements of an organisation you know and decide which tool fits.
3. In the Microsoft Entra admin center, open **Entra ID > Entra Connect** to see the Cloud Sync and Connect Sync status pages (they show nothing if you don't sync).
Nothing to clean up.

## Exam tips

- "Least infrastructure" and "highly available sync with several agents" point to Cloud Sync.
- "Sign-in must work when on-premises is unavailable" and "detect leaked credentials" point to password hash sync.
- "Passwords must be validated on-premises" points to pass-through authentication.
- "Legacy app needs Kerberos or LDAP in Azure, no domain controllers to manage" points to Microsoft Entra Domain Services.

## Key terms

- **Hybrid identity:** one identity used on-premises and in the cloud.
- **Provisioning agent:** the lightweight on-premises component of Cloud Sync.
- **Password hash synchronization:** cloud sign-in using a synchronised hash of the password hash.
- **Pass-through authentication:** cloud sign-in validated by on-premises agents.
- **Managed domain:** a domain provided as a service by Microsoft Entra Domain Services.
