# Secure remote access: Identity-Aware Proxy, Chrome Enterprise Premium and context-aware access

A support engineer works from home and needs an internal dashboard. An administrator needs SSH access to a database VM at night. A build pipeline on another platform needs to deploy to Google Cloud. The old answer to all three was a VPN, public IP addresses or a downloaded service account key. Each of those trusts the network or a long-lived secret. The **zero-trust** answer is different: check **who** is asking and **in what context** on every request, and never hand out a key that can leak.

## Identity-Aware Proxy for web apps

**Identity-Aware Proxy (IAP)** sits in front of an application and lets a request through only if the user is signed in and IAM allows them. You turn it on for:

- backends behind an **Application Load Balancer** (Compute Engine, GKE and others);
- **Cloud Run** services;
- **App Engine** apps.

Users need the **IAP-secured Web App User** role on the app. The app itself needs no login code, and there is no VPN: the user opens a normal HTTPS URL.

## IAP TCP forwarding for SSH and RDP

For administrators, **IAP TCP forwarding** tunnels SSH, RDP and other TCP traffic to VMs that have **no public IP address**. The VM's firewall allows the port only from IAP's documented address range, `35.235.240.0/20`. The admin needs the **IAP-secured Tunnel User** role and runs:

```bash
gcloud compute ssh db-admin-vm --zone=europe-west1-b --tunnel-through-iap
```

Every connection is authorised by IAM and recorded in audit logs.

## Context-aware access

IAM answers "who". **Access Context Manager** adds "in what context" through **access levels**: conditions on the caller's IP range, geographic region and device (for example, a company-managed device with disk encryption and a screen lock). You attach an access level to an IAP role binding as an IAM condition, so a user gets in only from an approved device or place. Device conditions need device information, which comes from endpoint verification and Chrome Enterprise Premium.

## Chrome Enterprise Premium

**Chrome Enterprise Premium** (formerly BeyondCorp Enterprise) is Google's zero-trust access product. It builds on IAP and context-aware access and adds threat and data protection in the Chrome browser, such as malware scanning, URL filtering and rules that stop sensitive data being copied, uploaded or printed. Choose it when the requirement covers the user's browser and device, not only the application.

## Machine access without keys

| Who needs access | Use | Instead of |
|---|---|---|
| An admin or a pipeline acting as a service account | **Service account impersonation**: short-lived tokens, granted by the Service Account Token Creator role | Downloading a key |
| Code on another cloud or a CI system (AWS, Azure, GitHub Actions, GitLab) | **Workload Identity Federation**: exchange the platform's own token for a short-lived Google credential | Storing a key as a CI secret |
| Pods in GKE | **Workload Identity Federation for GKE**: Kubernetes service accounts as IAM principals | Node service account or a key in a Secret |

Impersonation from the command line is a flag on most commands, for example `gcloud storage ls --impersonate-service-account=deployer@PROJECT_ID.iam.gserviceaccount.com`.

## People from Active Directory

Two options let staff sign in with their existing corporate accounts:

- **Cloud Identity with federation**: sync users and groups with Google Cloud Directory Sync, and sign in through the corporate identity provider (for example AD FS or Microsoft Entra ID) with single sign-on.
- **Workforce Identity Federation**: let users from an external identity provider use Google Cloud directly, with no synchronised Google accounts. Not every product supports it, so check the supported products list.

## Worked example: two paths in

A remote worker opens `https://dashboard.example.com`. The load balancer sends the request to IAP. IAP checks her identity, her IAP role and an access level that requires a managed, encrypted device. Her laptop passes, so the request reaches the app. From a personal tablet, the same request is refused.

At night an administrator connects to a VM that has no public IP. His `gcloud compute ssh ... --tunnel-through-iap` command opens a tunnel through IAP, which checks his Tunnel User role. The firewall allows port 22 only from IAP's range. No VPN, no bastion host, no public IP.

## Try it

1. In a test project, create a small VM with no external IP: `gcloud compute instances create iap-test --zone=us-central1-a --machine-type=e2-micro --no-address`. Check the current pricing and free tier pages.
2. Allow SSH from IAP only: `gcloud compute firewall-rules create allow-iap-ssh --network=default --direction=INGRESS --allow=tcp:22 --source-ranges=35.235.240.0/20`.
3. Connect: `gcloud compute ssh iap-test --zone=us-central1-a --tunnel-through-iap`. As the project owner you already have the permissions.
4. Optional, with an organization: open **Security > Access Context Manager** and look at how an access level is defined.
5. Clean up: `gcloud compute instances delete iap-test --zone=us-central1-a` and `gcloud compute firewall-rules delete allow-iap-ssh`.

## Exam tips

- "No public IP and no VPN for admin SSH" points to IAP TCP forwarding.
- "Only from company-managed devices" points to access levels in Access Context Manager, applied through IAP or Chrome Enterprise Premium.
- Avoid service account keys: use impersonation for people, Workload Identity Federation for external workloads and GKE.
- Active Directory users: federation with Cloud Identity, or Workforce Identity Federation where the products support it.

## Key terms

- **Zero trust:** access decided per request by identity and context, not by network location.
- **Access level:** a named set of conditions (IP, region, device) in Access Context Manager.
- **IAP TCP forwarding:** tunnelling SSH or RDP through IAP to private VMs.
- **Impersonation:** acting as a service account with short-lived tokens.
