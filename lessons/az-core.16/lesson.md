# Microsoft Entra ID and Microsoft Entra Domain Services

A company has 500 employees. They sign in to Microsoft 365, the Azure portal, a payroll SaaS app and a custom web app. The company also still runs an old inventory application that joins a Windows domain and uses Kerberos. One identity service handles the modern sign-ins; another keeps the old app working without the company running its own domain controllers in Azure. They are **Microsoft Entra ID** and **Microsoft Entra Domain Services**.

## Microsoft Entra ID

**Microsoft Entra ID** (formerly **Azure Active Directory**, or Azure AD) is Microsoft's **cloud-based identity and access management** service. It lets people and applications **sign in** and **get access** to resources:

- **Microsoft cloud services:** Azure, Microsoft 365 and others.
- **Thousands of SaaS applications**, such as payroll, CRM and collaboration tools.
- **Your own applications**, in the cloud or on-premises.

Who uses it:

- **IT administrators** control who can access which apps and resources.
- **App developers** add sign-in to their apps with standard protocols.
- **Users** manage their identities, for example resetting their own password.

Main features:

| Feature | What it does |
|---|---|
| **Authentication** | Verifies identity: passwords, MFA, passwordless, self-service password reset, smart lockout |
| **Single sign-on (SSO)** | One identity and one sign-in for many apps |
| **Application management** | Manage cloud and on-premises apps, with My Apps for users |
| **Device management** | Register devices and require compliant devices in access policies |

### Tenants

A **tenant** is a dedicated instance of Microsoft Entra ID for one organisation, holding its users, groups and app registrations. Every Azure subscription **trusts exactly one tenant** for sign-in; one tenant can be trusted by many subscriptions.

### Hybrid identity

Many organisations still run **Active Directory Domain Services (AD DS)** on-premises. **Microsoft Entra Connect** (with its lighter version, **Microsoft Entra Connect cloud sync**) **synchronises** users, groups and password hashes from on-premises AD to Microsoft Entra ID, so people use **one identity** for both.

### Entra ID is not Active Directory in the cloud

On-premises AD uses **LDAP**, **Kerberos** and **NTLM**, domain join and **Group Policy**. Microsoft Entra ID uses web protocols: **OAuth 2.0**, **OpenID Connect** and **SAML**. You can't join a server to Entra ID with traditional domain join or apply Group Policy from it. That gap is what Domain Services fills.

## Microsoft Entra Domain Services

**Microsoft Entra Domain Services** provides **managed domain services**: **domain join**, **Group Policy**, **LDAP**, and **Kerberos and NTLM authentication**, without you deploying, patching or managing domain controllers.

- Microsoft runs two domain controllers for the managed domain, in your chosen region and virtual network.
- Users and groups come from **Microsoft Entra ID** (one-way sync), so people use the same credentials.
- It suits **legacy applications** moved to Azure that need traditional domain services.

## A worked example

1. The company's 500 users live in Microsoft Entra ID, synchronised from on-premises AD with Microsoft Entra Connect.
2. They sign in once and reach Microsoft 365, the Azure portal, the payroll SaaS app and the custom web app with **single sign-on**.
3. The old inventory app runs on Azure VMs **joined to a Microsoft Entra Domain Services managed domain**; it authenticates users with Kerberos, using the same accounts.

## Exam tips

- **Microsoft Entra ID** = cloud identity and access management (formerly Azure AD): authentication, SSO, app and device management.
- A subscription trusts **one tenant**.
- **Microsoft Entra Connect** syncs on-premises AD to Entra ID (hybrid identity).
- **Microsoft Entra Domain Services** = managed domain join, Group Policy, LDAP, Kerberos/NTLM for legacy apps, with no domain controllers to manage.

## Key terms

- **Identity**: a user, group, app or device that can be authenticated.
- **Tenant**: an organisation's instance of Microsoft Entra ID.
- **Hybrid identity**: one identity across on-premises AD and Microsoft Entra ID.
- **Managed domain**: a domain whose controllers Microsoft runs for you.
