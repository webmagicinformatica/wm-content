# Network security at scale: hierarchical firewall policies, intrusion prevention and Secure Web Proxy

An organisation with two hundred projects can't rely on every app team writing perfect firewall rules. The security team needs a few rules that apply everywhere ("never allow SSH from the internet", "always allow our scanners"), app teams need freedom inside their own projects, and auditors need evidence. Cloud NGFW gives you layers of policy to do exactly that, plus intrusion prevention and controlled egress for the traffic that matters most.

## Layers of policy and the order they run in

1. **Hierarchical firewall policies** attach to the organisation and to folders. The organisation's policy is checked first, then each folder's down the tree.
2. **VPC firewall rules** and **network firewall policies** (global and regional) apply to one VPC network. The order between VPC rules and network policies can be configured.
3. The **implied rules** come last: deny all ingress, allow all egress.

A rule can **allow**, **deny** or **goto_next**. Allow and deny stop evaluation for that packet. **goto_next** passes the decision down to the next level, which is how a security team says "we don't decide this one, let the project decide".

**Separation of duties:** the security team owns the organisation and folder policies (IAM on the organisation or folder), and app teams own the rules in their projects. A deny at the top can't be overridden lower down.

## Targeting rules: secure tags or network tags

- **Network tags** are simple strings on a VM. Anyone who can edit the VM can add one, so they're weak for security.
- **Secure tags** (Resource Manager tags) are controlled with IAM: only people with the right role can attach them. Network firewall policies can target and filter by secure tags, so use them for rules that matter.
- **Service accounts** can also be targets, since only authorised users can attach one to a VM.

## Cloud NGFW tiers

| Tier | Adds |
|---|---|
| **Essentials** | Stateful rules on IP ranges, ports and protocols, tags and service accounts |
| **Standard** | Objects for **FQDNs**, **geolocation** and **threat intelligence** lists (for example, known malicious IPs) |
| **Enterprise** | **Intrusion prevention** (IPS) through zonal **firewall endpoints**, with optional **TLS inspection** |

## Detection or prevention

- **Cloud IDS** is a managed intrusion **detection** service. It inspects a copy of traffic from **Packet Mirroring** and raises alerts, but doesn't block.
- **Cloud NGFW Enterprise** **prevents**: it sits in the traffic path and can block threats it finds.

If a requirement says "block known exploits", choose NGFW Enterprise. If it says "detect and alert without changing the traffic path", Cloud IDS fits.

## Controlling egress

- **Cloud NAT** lets private VMs reach the internet without external IPs. It doesn't filter by destination.
- **Secure Web Proxy** is a managed proxy for outbound web traffic with policies by host or URL, optional TLS inspection and logs: "workloads may only call our payment provider and package mirrors".
- **Private Google Access** lets VMs without external IPs reach Google APIs.

## Evidence

- **Firewall Rules Logging** records connections that rules allowed or denied.
- **VPC Flow Logs** sample network flows for analysis and forensics.
- Firewall Insights flags shadowed and unused rules.

## Worked example: a health records provider

- Organisation policy: deny SSH and RDP from `0.0.0.0/0`, allow the scanner range, `goto_next` for everything else.
- Folder policy for production: deny traffic from high-risk geographies using geolocation objects (Standard).
- NGFW Enterprise endpoints in the zones that hold patient-data workloads.
- Secure Web Proxy for outbound calls to insurance partners, with logs kept for audits.

## Try it

1. `gcloud compute firewall-policies create --organization=ORG_ID --short-name=demo-org-policy` (needs organisation-level rights; otherwise read along).
2. `gcloud compute firewall-policies rules create 1000 --firewall-policy=demo-org-policy --organization=ORG_ID --direction=INGRESS --action=deny --src-ip-ranges=0.0.0.0/0 --layer4-configs=tcp:22`
3. Clean up: `gcloud compute firewall-policies delete demo-org-policy --organization=ORG_ID`

## Exam tips

- Rules that must apply to every project: hierarchical firewall policy at the organisation or folder.
- Let projects decide: `goto_next`.
- Tags that only authorised people can attach: secure tags.
- Block threats inline: NGFW Enterprise. Detect only: Cloud IDS.
- Allow-list outbound URLs: Secure Web Proxy.

## Key terms

- **Hierarchical firewall policy:** firewall rules attached to the organisation or a folder.
- **goto_next:** an action that hands the decision to the next policy level.
- **Firewall endpoint:** the zonal resource that inspects traffic for NGFW Enterprise.
- **Egress:** traffic leaving your network.
