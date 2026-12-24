# Microsoft Entra Private Access: Global Secure Access, Quick Access and per-app access

A contractor needs one internal web app. Your VPN gives them an IP address on the corporate network, and from there they can scan file servers, reach domain controllers and try every admin port. If their laptop is compromised, so is a large part of your network. **Microsoft Entra Private Access** gives users access to specific private apps instead of the whole network, and checks identity and device on every connection.

A VPN hands a visitor a key to the whole building. Private Access escorts them to one room.

## Global Secure Access

**Global Secure Access** is the umbrella name for Microsoft's **security service edge (SSE)**, managed in the Microsoft Entra admin center. It has two main products:

- **Microsoft Entra Internet Access**: a secure web gateway for internet and SaaS traffic.
- **Microsoft Entra Private Access**: **zero trust network access (ZTNA)** to private apps in data centres and clouds.

Private Access follows zero trust principles: users reach named apps (FQDNs, IP addresses and ports), not networks, and the private network needs **no inbound ports** open, because connectors make outbound connections to the service.

## Components

- **Global Secure Access client**: installed on Windows, macOS, iOS and Android devices. It captures the traffic that matches the enabled profiles and sends it to the service.
- **Traffic forwarding profiles**: choose which traffic the client acquires: the **Private Access** profile, the **Internet Access** profile and the **Microsoft traffic** profile. Enable the Private Access profile and assign it to users.
- **Microsoft Entra private network connector** (formerly the application proxy connector): a lightweight agent on Windows Server near the apps. It connects **outbound** to the service and forwards traffic to the app.
- **Connector groups**: sets of connectors, usually one per site or network, for high availability. Each app is assigned to a connector group that can reach it.

## Quick Access or per-app access

Both create an enterprise application in Microsoft Entra ID that you can assign to users and target with Conditional Access.

| | Quick Access | Per-app access (Global Secure Access app) |
|---|---|---|
| Purpose | Fast VPN replacement | Fine-grained access to a subset of resources |
| Contents | **App segments**: broad FQDNs, IP ranges and ports | Specific FQDNs, IP addresses and ports for one app |
| Policies | One set of Conditional Access policies for everything | Different policies per app |
| Typical use | First step off the VPN | Sensitive apps, specific user groups, time-limited access |

A common path: start with Quick Access covering what the VPN covered, use **app discovery** to see which apps people actually use, then move those apps into per-app applications with their own policies and shrink Quick Access.

## Conditional Access on private apps

Because every private app is an enterprise application, Conditional Access applies to it:

- **Require MFA**, or an **authentication strength** such as phishing-resistant MFA, for sensitive apps.
- **Require a compliant device** (Intune) or a hybrid joined device.
- Use **sign-in risk** and **user risk** from Microsoft Entra ID Protection where licensed.
- Policies are evaluated when the user connects and re-evaluated as tokens refresh, so revoking a user ends access.

### Private DNS and domain controllers

- **Private DNS**: add your internal DNS suffixes (for example `corp.contoso.com`) to Quick Access so that the client resolves internal names through the connectors.
- **Private Access for domain controllers**: protects Kerberos access to on-premises apps. You install the **Private Access Sensor** on each domain controller and publish the domain controllers as an app; Conditional Access and MFA then apply to Kerberos service tickets for apps you choose. Sensors start in audit mode until you switch them to enforce.

## Licensing

- Private Access is included in the **Microsoft Entra Suite** or available as a **standalone** Private Access licence.
- Users also need **Microsoft Entra ID P1** (or P2), which Conditional Access requires anyway.
- Check the current licensing pages for details.

## Worked example

Contoso retires its VPN for 2,000 staff and 50 contractors.

1. Two **connector groups**, `cg-london` and `cg-azure-weu`, each with two private network connectors.
2. **Quick Access** with app segments for `*.corp.contoso.com` on ports 80 and 443, the `10.20.0.0/16` file server range on TCP 445, and the private DNS suffix `corp.contoso.com`. A Conditional Access policy requires MFA and a compliant device for staff.
3. A per-app application `GSA-Finance-ERP` for `erp.corp.contoso.com:443`, assigned only to the finance group, with **phishing-resistant MFA** required.
4. Contractors are assigned only the `GSA-Timesheets` app, nothing else.

A contractor's compromised laptop can now reach the timesheets app and nothing more. The rest of the network stays dark to it.

## Try it

1. In the Microsoft Entra admin center, go to **Global Secure Access > Connect > Traffic forwarding** and enable the **Private Access profile** for a test user.
2. Under **Global Secure Access > Connect > Connectors**, install a private network connector on a test Windows Server that can reach an internal web app.
3. Under **Applications > Enterprise applications** for Global Secure Access, create a per-app application for that web app's FQDN and port, and assign your test user.
4. Install the Global Secure Access client on a test device, sign in, and open the app; then try another internal address and see it fail.
5. Clean up: delete the test application, unassign the profile, and uninstall the connector and client.

## Exam tips

- **Global Secure Access** = Microsoft Entra Internet Access + Microsoft Entra Private Access, Microsoft's SSE.
- The **private network connector** makes outbound connections only; no inbound ports.
- **Quick Access** is the broad VPN replacement; **per-app access** gives different Conditional Access policies per app.
- Licensing: Microsoft Entra Suite or standalone Private Access, plus Entra ID P1 for Conditional Access.

## Key terms

- **ZTNA**: zero trust network access, connecting users to apps rather than networks.
- **Traffic forwarding profile**: the set of traffic the client sends to Global Secure Access.
- **App segment**: an FQDN or IP range with ports inside a Private Access app.
- **Connector group**: connectors that serve the same apps, for availability.
