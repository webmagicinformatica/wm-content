# Connecting to VMs: SSH, OS Login, IAP TCP forwarding, metadata and startup scripts

A security review finds forty VMs with public IP addresses and port 22 open to the whole internet, and SSH keys in project metadata for people who left last year. Yet engineers still need to log in, and new VMs still need software installed at boot. Google Cloud gives you safer ways to do both.

## SSH the simple way

`gcloud compute ssh VM_NAME --zone=ZONE` does the work for you: it creates an SSH key pair on your machine if you don't have one, makes the public key available to the VM, and connects. The **SSH** button in the console does the same inside your browser. Neither needs you to copy keys around by hand.

## OS Login: SSH access controlled by IAM

By default, SSH public keys are stored in project or instance **metadata**, and anyone whose key is there can log in. That's hard to audit and easy to forget. **OS Login** replaces this: Linux accounts and SSH access come from IAM.

- Turn it on with the metadata key `enable-oslogin=TRUE` on the project or the VM, or enforce it for everyone with an organization policy.
- Grant **Compute OS Login** (`roles/compute.osLogin`) for normal access, or **Compute OS Admin Login** (`roles/compute.osAdminLogin`) for `sudo`.
- Removing a person's IAM role removes their access everywhere at once, and every login is tied to their identity in the logs.
- OS Login can also require two-step verification (`enable-oslogin-2fa=TRUE`).

## IAP TCP forwarding: no public IP needed

A VM that only does internal work shouldn't have an external IP at all. **Identity-Aware Proxy (IAP) TCP forwarding** lets you still reach it. Your `gcloud` connection goes to IAP over HTTPS; IAP checks your identity and IAM role, then forwards the traffic to the VM's internal IP.

You need three things:

1. A firewall rule that allows ingress on TCP 22 (or 3389 for RDP) from IAP's address range `35.235.240.0/20`.
2. The **IAP-secured Tunnel User** role (`roles/iap.tunnelResourceAccessor`) for the people who connect.
3. The flag `--tunnel-through-iap`.

```bash
gcloud compute firewall-rules create allow-iap-ssh \
  --network=default --direction=INGRESS --action=ALLOW \
  --rules=tcp:22 --source-ranges=35.235.240.0/20 --target-tags=iap-ssh

gcloud compute ssh web-1 --zone=us-central1-a --tunnel-through-iap
```

## Windows VMs

For Windows Server, create a local account and password with `gcloud compute reset-windows-password VM_NAME --zone=ZONE`, then connect with a Remote Desktop (RDP) client. Through IAP, open a local tunnel first: `gcloud compute start-iap-tunnel VM_NAME 3389 --local-host-port=localhost:3389 --zone=ZONE`, and point the RDP client at `localhost:3389`.

## The metadata server

Every VM can reach a **metadata server** at `http://metadata.google.internal/computeMetadata/v1/`. Requests must include the header `Metadata-Flavor: Google`. It tells the VM about itself (name, zone, custom metadata you set) and gives short-lived access tokens for its attached service account.

```bash
curl -s -H "Metadata-Flavor: Google" \
  http://metadata.google.internal/computeMetadata/v1/instance/name
```

## Startup scripts

A **startup script** runs as root every time the VM boots. You pass it as metadata, either inline with the key `startup-script` or from Cloud Storage with `startup-script-url`. It is the simplest way to install and configure software on new VMs, for example in managed instance groups.

```bash
cat > startup.sh <<'EOF'
# startup.sh: runs as root at every boot
apt-get update
apt-get install -y nginx
echo "Hello from $(hostname)" > /var/www/html/index.html
EOF

gcloud compute instances create web-2 --zone=us-central1-a --machine-type=e2-micro \
  --tags=iap-ssh --no-address --metadata-from-file=startup-script=startup.sh
```

The script's output goes to the serial console and Cloud Logging. On the VM, read it with `sudo journalctl -u google-startup-scripts.service`. Write scripts so that running them twice does no harm, because they run on every boot.

Note that `--no-address` gives the VM no external IP. To let it download packages it also needs outbound internet access, for example through Cloud NAT.

## When SSH won't work: the serial console

If a VM won't boot or its network is broken, read its boot messages with `gcloud compute instances get-serial-port-output VM_NAME --zone=ZONE`, or connect interactively to the serial console after enabling it with the metadata `serial-port-enable=TRUE`.

## Try it

1. Create the `allow-iap-ssh` firewall rule above for your practice network.
2. Create an `e2-micro` VM with `--no-address`, the tag `iap-ssh` and a small startup script that writes a file to `/tmp`.
3. Connect with `gcloud compute ssh --tunnel-through-iap` and check the file and `journalctl` output.
4. Query the metadata server for the VM's name and zone.
5. Clean up: delete the VM and the firewall rule.

## Exam tips

- Reach VMs without external IPs: IAP TCP forwarding with a firewall rule for `35.235.240.0/20` and the IAP-secured Tunnel User role.
- Control SSH with IAM and remove keys from metadata: OS Login with `roles/compute.osLogin` or `osAdminLogin`.
- Install software at boot: a startup script in metadata (`startup-script` or `startup-script-url`).
- Requests to the metadata server need the `Metadata-Flavor: Google` header.

## Key terms

- **OS Login**: SSH access and Linux accounts managed by IAM.
- **Identity-Aware Proxy (IAP) TCP forwarding**: tunnelling to VMs' internal IPs after an identity check.
- **Metadata server**: the VM's local endpoint for its own information and service account tokens.
- **Startup script**: a script in metadata that runs as root at every boot.
- **Serial console**: a VM's text console for troubleshooting boot and network problems.
