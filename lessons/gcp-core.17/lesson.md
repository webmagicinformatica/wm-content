# Firewall rules and Cloud NGFW policies: targets, network tags, secure tags and service accounts

A developer opens SSH to `0.0.0.0/0` "just for today", using a network tag anyone with instance admin rights can add to any VM. Six months later a security scan finds it on forty machines. Google Cloud's firewall gives you better tools: deny by default, narrow targets, and policies that projects can't override.

## How the firewall works

**Cloud Next Generation Firewall (Cloud NGFW)** is Google Cloud's distributed firewall. It isn't a box in the path: rules are enforced at each VM's network interface, so they apply even between two VMs in the same subnet.

- Rules are **stateful**: if a connection is allowed in, the reply traffic is allowed out automatically.
- Every VPC network has two **implied rules** you can't delete: **deny all ingress** and **allow all egress**, both at the lowest priority.
- So by default nothing can reach your VMs until you allow it.

## Parts of a rule

Each rule has:

- **Direction**: ingress (into the VM) or egress (out of it).
- **Action**: allow or deny.
- **Priority**: 0 to 65535; the **lowest number wins**. The default is 1000.
- **Source or destination**: IP ranges, or for ingress, source tags or service accounts.
- **Protocols and ports**, such as `tcp:22` or `tcp:80,443`.
- **Targets**: which VMs the rule applies to.
- **Logging**, optional, to record when the rule matched.

## Choosing targets

- **All instances in the network**: broad; use rarely.
- **Network tags**: plain strings such as `web` on a VM. Simple, but anyone who can edit an instance can add a tag, so tags aren't a security boundary.
- **Service accounts**: the rule applies to VMs running as a given service account. Changing a VM's service account needs more permission, so this is stronger than tags.
- **Secure tags** (Resource Manager tags with the firewall purpose): key-value tags such as `role=web`, governed by IAM. Only people allowed to use the tag value can bind it to a VM. They work with **network firewall policies** and are the modern, recommended way to target VMs.

## Firewall policies

Beyond **VPC firewall rules** (per network), Cloud NGFW has **firewall policies**:

- **Hierarchical firewall policies** attach to the **organization** or a **folder**. They're evaluated first, and can **allow**, **deny** or **goto_next** (pass the decision down). A platform team uses them for guardrails, such as "deny RDP from the internet everywhere", that project owners can't override.
- **Global and regional network firewall policies** attach to a VPC network, group many rules, support **secure tags**, **address groups** and **FQDN** and **geolocation** objects, and are the recommended replacement for individual VPC firewall rules.

Evaluation order, in short: organization policy, then folder policies, then the network's VPC firewall rules and network firewall policies, then the implied rules.

Cloud NGFW comes in tiers. **Essentials** covers the basics above. **Standard** adds FQDN, geolocation and threat intelligence objects. **Enterprise** adds intrusion prevention, with TLS inspection, through firewall endpoints.

## Worked example: SSH only through IAP, web from anywhere

```bash
gcloud compute firewall-rules create allow-ssh-iap --network=shop-vpc \
  --direction=INGRESS --action=ALLOW --rules=tcp:22 \
  --source-ranges=35.235.240.0/20 --target-service-accounts=app-sa@PROJECT.iam.gserviceaccount.com

gcloud compute firewall-rules create allow-web --network=shop-vpc \
  --direction=INGRESS --action=ALLOW --rules=tcp:80,tcp:443 \
  --source-ranges=0.0.0.0/0 --target-tags=web --enable-logging
```

`35.235.240.0/20` is the range **Identity-Aware Proxy (IAP)** TCP forwarding uses, so SSH works through IAP without opening port 22 to the internet. To see why traffic was blocked, use **Connectivity Tests** in Network Intelligence Center, or check **Firewall Insights** for shadowed and unused rules.

## Try it

1. In a test network, create a VM with the tag `web` and no external IP.
2. Add an ingress rule for `tcp:22` from `35.235.240.0/20` and connect with `gcloud compute ssh VM --tunnel-through-iap`.
3. Delete the rule and confirm SSH now fails.
4. Clean up: delete the VM and the rule.

## Exam tips

- Implied rules: deny all ingress, allow all egress. Lower priority number wins.
- Prefer service accounts or secure tags over network tags to target VMs; network tags aren't access-controlled.
- Hierarchical policies at the organization or folder set guardrails that projects can't override; `goto_next` passes the decision down.
- Use the IAP range `35.235.240.0/20` for SSH instead of opening port 22 to the internet.

## Key terms

- **Cloud NGFW**: Google Cloud's distributed, stateful firewall.
- **Implied rules**: the built-in deny-ingress and allow-egress rules.
- **Network tag**: a plain string on a VM used to target rules.
- **Secure tag**: an IAM-governed tag used by network firewall policies.
- **Hierarchical firewall policy**: rules attached to an organization or folder.
- **Network firewall policy**: a set of rules attached to a VPC network.
