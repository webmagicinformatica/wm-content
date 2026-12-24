# Start here: the networking a cloud and DevOps engineer needs

A deployment finishes, the pipeline is green, and the app still doesn't load. Over the next hour you discover the cause: a DNS record pointing at the old load balancer. Last week it was a security group rule; the week before, an expired certificate. Most "the app is broken" tickets in cloud and DevOps work turn out to be network questions. The engineers who fix them in minutes aren't luckier; they know where to look.

Networking is the road system under every app. You can build a great shop, but if the roads, signs and gates are wrong, no customer arrives.

## What you will be able to do

By the end of the path you will be able to:

- read and plan IP address space without overlaps, in IPv4 and IPv6;
- follow a packet through route tables, NAT and firewalls, in both directions;
- read DNS, HTTP and TLS exchanges and fix name, status-code and certificate problems;
- choose reverse proxies, load balancers and CDNs, and set health checks that tell the truth;
- secure networks with stateful firewalls, VPNs and access that needs no public admin ports;
- map one design onto Amazon VPC, Azure Virtual Network, Google Cloud VPC and Kubernetes;
- troubleshoot any connection with a method, packet captures, flow logs and each cloud's path analyser.

## The path

1. **How data moves**: packets, layers and the local network.
2. **Addressing**: IPv4, CIDR and subnetting, IPv6, and planning address space.
3. **Routing and NAT**: route tables and how private addresses reach the internet.
4. **Transport**: TCP and UDP, ports, handshakes, timeouts and QUIC.
5. **DNS**: resolution, records, delegation and private DNS.
6. **HTTP, TLS and the edge**: status codes, certificates, proxies, load balancers and CDNs.
7. **Security and private access**: firewalls, VPNs, bastions and identity-aware access.
8. **Cloud networks**: one model across three clouds, then AWS, Azure and Google Cloud in turn.
9. **Kubernetes networking**: Pods, Services, DNS, Gateway API and NetworkPolicies.
10. **Troubleshooting**: a method, packet captures and the clouds' own tools.

The order matters: each topic uses the ones before it. Vendor-neutral ideas come first, because the same ideas carry across all three clouds; then each cloud shows how it names and implements them.

## How the labs work

Most labs run in a **GitHub Codespace**, a Linux machine in your browser. There you use **Linux network namespaces**: lightweight isolated network stacks that act like separate computers and routers. You wire them together with virtual cables, give them addresses and routes, add NAT and firewall rules, run DNS, TLS and a load balancer, and watch the packets with `tcpdump`. Nothing you break there can affect anything else, and you can rebuild it in seconds. Later labs add a private DNS zone, your own certificate authority, an nginx load balancer, a WireGuard tunnel and a small Kubernetes cluster, and the path ends with a troubleshooting drill with hidden faults and a capstone network you design yourself.

Three optional labs use **AWS CloudShell**, **Azure Cloud Shell** and **Google Cloud Shell** in your own accounts. They create only free resources (networks, subnets, route tables and firewall rules) and include clean-up steps.

## What you need

- Comfort with the Linux command line: moving between folders, editing a file, running commands with `sudo`.
- A free GitHub account. Personal accounts include a monthly free allowance of Codespaces usage; check GitHub's current billing page, and stop the Codespace when you take a break.
- For the optional cloud labs: your own AWS, Azure or Google Cloud account.

No networking knowledge is assumed. The first lessons start from packets and addresses.

## How to study

- **Watch** each short video, then **read** the notes, which add tables and commands.
- **Do the lab** while the idea is fresh. Type the commands rather than pasting them all at once, and read every output.
- **Take the quiz** at the end of each section; the explanations matter as much as the score.
- **Break things on purpose.** Remove a route, block a port, delete a DNS record, then find the fault from the symptoms. That is exactly the skill you use at work.

## Try it

1. Create or sign in to your GitHub account and open github.com/codespaces to check you can create a Codespace.
2. On any Linux or macOS terminal, run `ping -c 3 example.com` and `curl -I https://example.com`, and note what each prints.

Nothing is created yet, so there is nothing to clean up.

## Common mistakes

- Skipping the addressing lessons because they look like arithmetic; every later topic uses them.
- Copying lab commands without reading the output, and missing what the network is telling you.
- Leaving a Codespace running for days and using up the free allowance.

## Key terms

- **Network namespace**: an isolated copy of the Linux network stack, with its own interfaces, addresses, routes and firewall rules.
- **Codespace**: a cloud development machine from GitHub that you use in the browser.
- **Vendor-neutral**: an idea that works the same way regardless of which cloud provider you use.
