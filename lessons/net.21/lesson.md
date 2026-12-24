# Reaching private servers safely: bastions, session managers and identity-aware proxies

A colleague needs to look at a log file on a server, so someone adds a firewall rule allowing SSH on port 22 from `0.0.0.0/0`, "just for today". Within minutes, the server's log fills with login attempts from addresses all over the world. Automated scanners sweep the whole internet for open SSH and RDP ports all the time. Private servers should have **no inbound admin ports from the internet** at all, and you can still reach them.

Instead of leaving the back door unlocked for staff, everyone enters through a staffed reception that checks their ID, signs them in and escorts them.

## The risk

- SSH (port 22) and RDP (port 3389) open to `0.0.0.0/0` are found and attacked within minutes.
- A leaked key or a weak password is then enough to get in.
- Every server with a public admin port is one more thing to patch and watch.

## Bastions (jump hosts)

A **bastion**, or **jump host**, is one hardened server in a public subnet. Engineers connect to it, and from there to private servers. Only the bastion accepts SSH from outside, ideally only from known address ranges.

```bash
ssh -J admin@bastion.example.com admin@10.0.2.15
```

`-J` (ProxyJump) connects through the bastion without copying keys onto it. You can make it permanent in `~/.ssh/config`:

```
Host app-private
    HostName 10.0.2.15
    User admin
    ProxyJump admin@bastion.example.com
```

A bastion is better than many open servers, but it is still a server: you must **patch** it, manage **keys**, and keep **logs** of who connected.

## Managed alternatives

The clouds offer services that give access with **identity** and an **audit trail**, and with **no public addresses** on your servers:

- **AWS Systems Manager Session Manager**: an agent on the instance connects outbound to the service, and you open a shell or a port forward through it. No inbound ports at all. Access is controlled with IAM and sessions can be logged.
- **EC2 Instance Connect Endpoint**: SSH or RDP to instances in private subnets through an endpoint in your VPC, without a public address.
- **Azure Bastion**: a managed service in your virtual network that gives SSH and RDP to VMs, in the browser or from a native client, without public IPs on the VMs.
- **Google Cloud IAP TCP forwarding**: Identity-Aware Proxy tunnels SSH or any TCP port to a VM after checking your identity. The VM's firewall must allow ingress from IAP's range, `35.235.240.0/20`. **OS Login** ties Linux accounts on the VMs to Google identities and IAM, so access follows people, not copied keys.

## Zero trust access

**Zero trust** means every request is checked against **identity** and **device**, not trusted because it comes from "inside" the network. An **identity-aware proxy** applies this to web apps: an internal dashboard sits behind a proxy that checks who you are, and perhaps whether your device is managed, before every request. The app needs no VPN and no public exposure of its own.

## Worked example: reach a private database

You need `psql` against a database at `db.internal.example.com` that only private servers can reach.

```bash
aws ssm start-session --target i-0123456789abcdef0 \
  --document-name AWS-StartPortForwardingSessionToRemoteHost \
  --parameters '{"host":["db.internal.example.com"],"portNumber":["5432"],"localPortNumber":["15432"]}'

psql -h localhost -p 15432 -U app_reader appdb
```

Session Manager forwards local port 15432 through the instance to the database. Nothing listens on the internet, your IAM identity decides who may start the session, and the session is logged. On Google Cloud the same idea is:

```bash
gcloud compute start-iap-tunnel db-proxy-vm 5432 \
  --local-host-port=localhost:15432 --zone=europe-west1-b
```

Use **short-lived credentials** for the database where you can, so a forwarded port is not a permanent back door.

## The checklist

- No inbound 22 or 3389 from the internet, anywhere.
- **MFA** for everyone who can start a session.
- **Least privilege**: who may reach which servers, and for how long.
- **Recorded sessions** and logs of every connection.

## Try it

1. In a test AWS account, launch a small Amazon Linux instance in a subnet with **no public IP**, and attach an instance profile with the `AmazonSSMManagedInstanceCore` policy. Its subnet needs outbound access to Systems Manager, through a NAT gateway or VPC endpoints.
2. Give its security group **no inbound rules**.
3. In the console, open **Systems Manager > Session Manager > Start session**, pick the instance and open a shell.
4. Clean up: terminate the instance (and delete any NAT gateway you created for the test, because it is charged by the hour).

## Common mistakes

- Opening port 22 "temporarily" and never closing it.
- Treating a bastion as finished once built, with no patching or logs.
- Forgetting the IAP range in the Google Cloud firewall rule, so IAP tunnels fail.
- Sharing one SSH key among a whole team, so nobody knows who did what.

## Key terms

- **Bastion (jump host)**: one hardened entry point to private servers.
- **Session manager**: a managed service that opens shells and port forwards without inbound ports.
- **Identity-aware proxy**: checks identity before passing each request or tunnel.
- **Zero trust**: trust no request because of its network location.
- **Port forwarding**: carrying a local port to a remote host through a tunnel.
