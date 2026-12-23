# Zero Trust and defense in depth

For years, company security worked like a castle: a strong wall around the corporate network, and anyone inside was trusted. Then people started working from home, apps moved to the cloud, and attackers learned to get inside the wall with one stolen password. Two security ideas answer this: **Zero Trust** and **defense in depth**. Both appear on the exam, often as scenario questions.

## Zero Trust

**Zero Trust** assumes a breach has already happened. It treats every request as if it came from an open, untrusted network, even a request from inside the office. The short form is **"never trust, always verify"**.

Zero Trust has three guiding principles:

| Principle | What it means |
|---|---|
| **Verify explicitly** | Authenticate and authorise every request using all available signals: identity, location, device health, the app, the data and any anomalies |
| **Use least-privilege access** | Give **just-in-time** and **just-enough** access, and only for as long as needed |
| **Assume breach** | Limit the damage: segment the network, encrypt end to end, and use monitoring and analytics to detect threats |

### Zero Trust versus the old perimeter

The **perimeter model** trusts anything on the corporate network. Zero Trust removes that implicit trust, and **identity becomes the main control**. Microsoft Entra Conditional Access and multifactor authentication are typical Zero Trust tools: they check who, where and which device before granting access.

## Defense in depth

**Defense in depth** uses **several layers of protection** around your data, so that if one layer fails, the next one still stands. Each layer slows an attacker down and gives you time to detect and respond.

The seven layers, from the outside in:

| Layer | Protects with |
|---|---|
| **Physical security** | Locked, guarded datacenters (Microsoft's job in Azure) |
| **Identity and access** | Single sign-on, MFA, Conditional Access, auditing sign-ins |
| **Perimeter** | **Azure DDoS Protection**, firewalls at the network edge |
| **Network** | **Network security groups**, segmentation, deny by default |
| **Compute** | Patching, endpoint protection, secure access to virtual machines |
| **Application** | Secure code, storing secrets in **Azure Key Vault** |
| **Data** | Encryption at rest and in transit, access control |

**Data** sits in the centre, because data is what attackers are usually after.

## How they fit together

Defense in depth describes **where** you put protection: many layers. Zero Trust describes **how** each layer decides: verify every request, grant the least access and assume a breach. A good design uses both.

## Who looks after each layer

The **shared responsibility model** decides who handles each layer. Microsoft always owns **physical security** of its datacenters. In IaaS you still patch the operating system (compute) and secure your apps and data. In PaaS and SaaS, Microsoft takes on more of the compute and application layers. But you **always** keep responsibility for your **data**, your **identities and accounts**, and the **devices** people use to sign in. That's why the identity and data layers matter so much in every Azure design, whatever service type you choose.

## Common Zero Trust signals

Conditional Access can weigh signals such as the user or group, the sign-in location or IP range, whether the device is compliant or managed, the app being opened, and a **sign-in risk** score from Microsoft Entra ID Protection. Depending on those signals, it can allow access, require MFA, or block the request.

## A worked example

A finance app stores invoices in Azure Storage.

1. Staff sign in with **MFA**, and **Conditional Access** blocks unmanaged devices (identity layer, verify explicitly).
2. **DDoS Protection** guards the public endpoint (perimeter).
3. An **NSG** allows only the web tier to reach the database (network).
4. VMs are **patched** automatically (compute).
5. The app reads its keys from **Key Vault**, not from code (application).
6. Invoices are **encrypted** at rest (data).
7. Admins get **just-in-time** access only when needed (least privilege).

## Exam tips

- **"Never trust, always verify"** or **"assume breach"** means **Zero Trust**.
- **"Layers of protection around data"** means **defense in depth**.
- Know the three Zero Trust principles and the seven defense-in-depth layers, especially **DDoS at the perimeter** and **NSGs at the network** layer.

## Key terms

- **Zero Trust**: a model that verifies every request and assumes breach.
- **Defense in depth**: layered security so one failure doesn't expose data.
- **Just-in-time access**: elevated access granted only for a limited time.
