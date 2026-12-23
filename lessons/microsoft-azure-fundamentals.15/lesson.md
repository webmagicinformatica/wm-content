# AZ-900 final review: the services and ideas the exam mixes up

Many AZ-900 questions aren't hard because the topic is hard. They're hard because **two answers look almost the same**. Availability zones or region pairs? Azure Policy or RBAC? Advisor or Service Health? This review puts the most common look-alikes side by side, with the **one difference** that decides each question.

## Architecture

| Look-alikes | The deciding difference |
|---|---|
| **Availability zones** vs **region pairs** | Zones are separate datacenters **within one region**; region pairs are **two regions** in the same geography, for disaster recovery |
| **Zonal** vs **zone-redundant** | Zonal pins a resource to **one** zone; zone-redundant **spreads copies across** zones automatically |
| **Scale up** vs **scale out** | Up = a **bigger** resource; out = **more** instances |
| **High availability** vs **scalability** vs **elasticity** | Stays up when things fail; grows to meet demand; grows **automatically** |
| **IaaS** vs **PaaS** vs **SaaS** | IaaS: **you patch the OS**; PaaS: provider runs the OS, you bring the **code**; SaaS: a **finished app** |

## Networking

| Look-alikes | The deciding difference |
|---|---|
| **VPN Gateway** vs **ExpressRoute** | VPN is **encrypted over the public internet**; ExpressRoute is a **private connection** that **doesn't go over the internet** |
| **Virtual network peering** vs **VPN** | Peering connects **Azure VNets** over Microsoft's backbone; VPN connects **on-premises** (or VNets) through a gateway |
| **Public endpoint** vs **private endpoint** | Public = reachable on a **public IP**; private = a **private IP in your VNet** |

## Storage

| Look-alikes | The deciding difference |
|---|---|
| **LRS** vs **ZRS** | LRS: 3 copies in **one datacenter**; ZRS: copies across **3 zones** in one region |
| **GRS** vs **GZRS** | Both copy to a **secondary region**; GZRS also uses **zones** in the primary region |
| **RA-GRS / RA-GZRS** | **Read access** to the secondary region at any time |
| **Hot**, **cool**, **cold**, **archive** | From most-accessed and highest storage cost to rarely accessed and cheapest; **archive is offline** and must be **rehydrated** before reading |

## Identity and security

| Look-alikes | The deciding difference |
|---|---|
| **Authentication** vs **authorisation** | Authentication proves **who you are**; authorisation decides **what you can do** |
| **Microsoft Entra ID** vs **Microsoft Entra Domain Services** | Entra ID is cloud identity; Domain Services adds **managed domain features** (domain join, Kerberos, LDAP) for older apps |
| **MFA** vs **Conditional Access** | MFA asks for a **second factor**; Conditional Access decides **when** to allow, require MFA or block, based on signals |
| **Zero Trust** vs **defense in depth** | "Never trust, always verify" vs **layers** of protection around data |

## Governance and management

| Look-alikes | The deciding difference |
|---|---|
| **Azure Policy** vs **RBAC** vs **resource locks** | Policy: **what** is allowed; RBAC: **who** can act; locks: stop **accidental** deletion or change, for everyone |
| **Tags** vs **management groups** | Tags **label** resources (name-value); management groups **organise subscriptions** in a hierarchy |
| **Pricing calculator** vs **Cost Management** | Estimate **before**; track actual spend **after** |
| **Defender for Cloud** vs **Microsoft Purview** | Defender: **security posture and threats**; Purview: **data governance** and compliance |

## Monitoring

| Look-alikes | The deciding difference |
|---|---|
| **Azure Advisor** | **Recommendations** to improve your resources |
| **Azure Service Health** | **Azure's own** issues, maintenance and advisories affecting you |
| **Azure Monitor** | **Your** metrics, logs and alerts; **Application Insights** for web apps |

## How to use this review

1. Read each pair and say the deciding difference out loud.
2. For any pair you can't explain, rewatch that lesson.
3. In the exam, find the **clue word** in the question, then match it to the difference.

## Key terms

- **Look-alike**: two services or ideas that are easy to confuse.
- **Clue word**: the word in a question that points to one answer.
