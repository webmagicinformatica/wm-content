# Cloud models: public, private and hybrid cloud, and when to use each

Three organisations want to use the cloud. A start-up has no datacenter at all. A bank has a regulator that says some customer data must stay in its own building. A retailer has a solid on-premises system but needs ten times the capacity every December. Each one needs a different **cloud model**. The exam expects you to define **public**, **private** and **hybrid** cloud, and **multicloud**, and to pick the right one for a scenario.

## Public cloud

A **public cloud** is **built, controlled and maintained by a third-party provider**, such as Microsoft Azure. Anyone can buy services from it.

- **No capital expense**: you don't buy hardware.
- **Fast to scale** up and down.
- **Pay for what you use**.
- **Less control** over the hardware and its location than in your own datacenter; you choose a region, but the provider runs the building.

## Private cloud

A **private cloud** is a cloud environment **used by a single organisation**. It can run in the organisation's **own datacenter** or in a **dedicated** facility hosted by someone else.

- **Most control** over hardware, security and location.
- The organisation **buys and maintains the hardware**, so it carries the **capital expense** and the work.
- It offers cloud-style self-service to the organisation's own teams, but it can't grow beyond the hardware it owns.

## Hybrid cloud

A **hybrid cloud** **connects a public cloud and a private cloud (or on-premises datacenter)**, so workloads and data can **move between them**.

- Keep **sensitive**, **regulated** or **legacy** systems on-premises.
- Use the public cloud for **new apps** or to handle **peaks** ("cloud bursting").
- The organisation decides **where each workload runs**.

In Azure, hybrid connections often use **VPN Gateway** or **ExpressRoute**, and **Azure Arc** helps manage on-premises servers with Azure tools.

## Multicloud

**Multicloud** means using **more than one public cloud provider**, for example Azure and another provider, perhaps because different teams prefer different services or to avoid relying on one provider. It adds the challenge of managing several environments. **Azure Arc** can help manage resources across clouds and on-premises from one place.

## Common misunderstandings

- **"Private cloud" doesn't mean "more secure"** by default. Public cloud providers invest heavily in security, and many regulated organisations use the public cloud. Private cloud gives more **control**, not automatic safety.
- **Hybrid isn't a halfway step** you must leave. Many organisations run hybrid for years, by choice.
- **Public cloud resources aren't shared openly**: other customers run on the same physical hardware, but your resources are isolated from theirs.

## Comparing the models

| | Public | Private | Hybrid |
|---|---|---|---|
| Who owns the hardware | Provider | The organisation (or a dedicated host) | Both |
| Upfront cost | None | High | Some |
| Control | Less | Most | Choose per workload |
| Scaling | Fast, almost unlimited | Limited to owned hardware | Burst to public cloud |
| Typical use | Start-ups, new apps | Strict regulation, full control | Mix of old and new, peaks |

## Choosing for a scenario

1. **The start-up** has no datacenter and wants to move fast with no upfront investment: **public cloud**.
2. **The bank** must keep certain data in its own datacenter: **private cloud**, or **hybrid** if other workloads can move to the public cloud.
3. **The retailer** keeps its everyday system on-premises and adds public-cloud capacity every December: **hybrid cloud**.

## Exam tips

- **"No upfront investment"** or **"no datacenter"**: **public cloud**.
- **"Must stay in our own datacenter"** and full control: **private cloud**.
- **"Extend on-premises"**, **"burst to the cloud"**, **"keep some data on-premises"**: **hybrid cloud**.
- **"More than one cloud provider"**: **multicloud**.

## Key terms

- **Capital expense (CapEx)**: upfront spending on physical assets.
- **Cloud bursting**: sending extra demand to the public cloud when on-premises capacity runs out.
- **Multicloud**: using several public cloud providers.
