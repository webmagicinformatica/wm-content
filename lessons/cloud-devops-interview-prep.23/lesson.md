# Scenario: the website is down or returns 502

"It's 9 pm. Customers say the shop shows **502 Bad Gateway**. Walk me through what you'd do." This is one of the most common troubleshooting questions in cloud and DevOps interviews, because it touches DNS, certificates, load balancers, servers and deployments in a single story. You can answer it well with the clarify, isolate, fix, prevent method and a handful of commands.

## What a 502 actually tells you

Most websites sit behind a **load balancer** or a **reverse proxy** (such as nginx). The browser talks to the proxy, and the proxy forwards the request to a **backend**: the app servers, also called targets.

A **502 Bad Gateway** means the proxy was reached and answered, but it got a bad answer, or no usable answer, from the backend. So a 502 already clears part of the path: DNS worked, the network reached the proxy, and the proxy is running. The problem is behind it.

| What users see | Where to look first |
|---|---|
| The browser can't find the site, or the connection times out | DNS, network, firewall |
| A certificate warning | the TLS certificate (expired or wrong name) |
| **502 Bad Gateway** | the backend: crashed app, wrong port, failing health checks |
| **503 Service Unavailable** | the backend is overloaded, in maintenance or has no healthy targets (the exact meaning depends on the product) |
| **504 Gateway Timeout** | the backend answered too slowly |

Exact codes vary between load balancer products, so check your product's documentation, but the idea stays the same: a 5xx error from a proxy points behind the proxy.

## Clarify first

Ask before you check anything:

- **Everyone or some users?** Some users only can point to one bad server out of several, one region or a DNS change still spreading.
- **All pages or one?** One failing page points to one route or one service behind it.
- **Since a deployment or not?** A failure that starts minutes after a release is the first suspect.

## Isolate: walk the request path

**1. DNS.** Check that the name resolves to the address you expect:

```bash
dig +short www.example.com
```

**2. TLS and HTTP.** `curl -v` shows each stage: the address it connected to, the TLS handshake, the certificate details (including its expiry date) and the HTTP status code:

```bash
curl -sv https://www.example.com/ -o /dev/null
```

If the handshake and certificate are fine and the response is `HTTP/2 502` or `HTTP/1.1 502`, you have confirmed that the proxy is up and the backend is the problem.

**3. The load balancer's targets.** Open the target health view in your load balancer (every cloud provider has one). Look for:

- targets marked **unhealthy**, and the reason given;
- the **health-check path and port**: does `/healthz` on port 8000 still exist after the last deployment?

**4. The server itself.** Log in to one unhealthy target and check three things:

```bash
systemctl status shop-app              # is the process running?
sudo ss -tlnp                           # which process listens on which port?
journalctl -u shop-app --since "1 hour ago"   # what did it log?
curl -s http://localhost:8000/healthz   # does it answer locally?
```

- `systemctl status` shows `active (running)` or `failed`, with the last few log lines.
- `ss -tlnp` lists listening TCP sockets (`-t` TCP, `-l` listening, `-n` numeric ports, `-p` process). You need `sudo` to see process names owned by other users.
- `journalctl -u` shows the service's logs, where a stack trace or "address already in use" usually explains a crash.
- A local `curl` tells you whether the app works when the network is out of the way.

## Common causes

- **The app crashed after a deployment**: a bug, a missing environment variable or a missing dependency.
- **Wrong port**: the app now listens on 8080 but the load balancer still sends traffic to 8000.
- **Health-check path changed**: the new version removed `/healthz`, so every target is marked unhealthy.
- **Security group or firewall blocking**: the load balancer can no longer reach the targets on the app port.
- **The app is too slow or out of resources**, so the proxy gives up (often a 504 instead).

## Fix: mitigate, then find the root cause

If the failure started with a deployment, **roll back** to the previous version first and watch the error rate and target health recover. Only then compare the two versions, read the logs and reproduce the problem in a test environment. If there was no deployment, mitigation can mean restarting a crashed service, replacing an unhealthy server or scaling out while you investigate.

## Worked example

A team deploys a new version at 8:50 pm. At 9:00 pm users get 502s.

1. `dig` returns the usual address, and `curl -v` shows a valid certificate and `HTTP/1.1 502`. The proxy is fine.
2. The load balancer shows both targets as unhealthy: "health check failed, connection refused".
3. On a target, `systemctl status shop-app` shows `active (running)`, but `sudo ss -tlnp` shows gunicorn listening on `0.0.0.0:8080`, not 8000.
4. The deployment changed the port setting. The load balancer and its health check still use 8000.
5. **Mitigate:** roll back to the previous release, and the targets turn healthy. **Root cause:** a configuration change that nobody matched on the load balancer. **Prevent:** keep the port in one shared setting, and add a post-deployment check that fails the release when the targets are unhealthy.

## Try it

1. In any Linux terminal (a GitHub Codespace works), run `dig +short example.com` and note the address (if `dig` is missing, run `sudo apt-get update && sudo apt-get install -y dnsutils`, or use `nslookup example.com`).
2. Run `curl -sv https://example.com/ -o /dev/null` and find the connected address, the certificate's expiry date and the status code in the output.
3. Start a small web server: `python3 -m http.server 8080 &`.
4. Run `ss -tlnp` and find the line for port 8080 and its process.
5. Run `curl -sI http://localhost:8080/` and check the `200 OK` status.
6. Clean up: run `kill %1` to stop the web server.

## Common mistakes

- Treating a 502 like a DNS problem. If you got a 502 back, DNS and the proxy already worked.
- Restarting every server before asking whether a deployment happened.
- Forgetting the health check: the app can be running while the load balancer still marks it unhealthy.
- Checking only the process, not the port it listens on.
- Debugging the new release in production instead of rolling back first.

## Key terms

- **Reverse proxy:** a server that receives client requests and forwards them to backend servers.
- **Backend (target):** a server behind the load balancer that does the real work.
- **Health check:** a regular request from the load balancer, such as `GET /healthz`, that decides whether a target gets traffic.
- **502 Bad Gateway:** the proxy got an invalid or no response from the backend.
- **Rollback:** returning to the previous working version.
