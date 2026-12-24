# Load balancers: layer 4 and layer 7, algorithms, health checks and TLS termination

You deploy a new version of your app, the servers are running, and you can reach them yourself. Yet the load balancer marks every one of them unhealthy and returns 503 to every visitor. This is one of the most common problems in cloud networking, and it is almost always one of three causes. First you need to know what a load balancer does and which kind you have.

A layer 4 balancer is like a car-park attendant who waves cars to free rows. A layer 7 balancer reads each driver's ticket and sends deliveries, staff and visitors to different gates.

## Layer 4 and layer 7

| Layer 4 | Layer 7 |
|---|---|
| Forwards TCP and UDP connections | Understands HTTP requests |
| Sees addresses and ports | Sees host, path, headers and cookies |
| Fast and protocol-agnostic | Routes `/api` and `/images` to different servers |
| Can keep the client's source address | Backend sees the balancer's address; the client's goes in `X-Forwarded-For` |

Use layer 4 for non-HTTP protocols, very high connection rates or when the backend must see the client's address. Use layer 7 for web apps and APIs, when you want routing by host or path, TLS termination, or a web application firewall.

## Algorithms

- **Round robin**: each new request or connection goes to the next server in turn.
- **Least connections**: the server with the fewest open connections gets the next one, which suits requests of uneven length.
- **Hashing**: a hash of, for example, the client address always picks the same server, which gives a kind of stickiness.

**Session affinity** (sticky sessions) uses a cookie to send a user back to the same server. You need it only when the server keeps session state in memory. **Stateless** apps, which keep sessions in a database or cache, don't need it, and they spread load more evenly.

## Health checks

The balancer sends a check to every backend on a schedule. You set:

- the **protocol** (TCP, HTTP or HTTPS), the **port** and, for HTTP, the **path**;
- the **interval** between checks;
- the **unhealthy threshold** (how many failures take a backend out) and the **healthy threshold** (how many passes bring it back).

For example, with a 10-second interval and an unhealthy threshold of 3, a dead server stops getting traffic after about 30 seconds. Check a real **readiness** endpoint such as `/healthz` that confirms the app can serve, not just that a port is open.

## Why health checks fail

1. **The firewall doesn't allow the load balancer.** The security group or firewall rule on the backend must allow the balancer's addresses or ranges on the health check port. Each provider documents its ranges.
2. **The path doesn't return success.** A redirect (301, 302) to a login page or HTTPS, or a 401 because the path needs a login, counts as a failure in most balancers. Health check paths should return 200 without authentication.
3. **The app listens on `127.0.0.1`**, the loopback address. It only accepts connections from the server itself, so the check from outside is refused.

## Worked example: find the cause

```bash
sudo ss -tlnp | grep 8080
# LISTEN 0 4096 127.0.0.1:8080 0.0.0.0:*  users:(("app",pid=812,fd=7))

curl -i http://10.0.2.10:8080/healthz
# curl: (7) Failed to connect to 10.0.2.10 port 8080 after 0 ms: Couldn't connect to server

# after changing the app to listen on 0.0.0.0:8080
curl -i http://10.0.2.10:8080/healthz
# HTTP/1.1 200 OK
```

`ss` shows the app bound to `127.0.0.1`, so a check from another machine is refused. After the app listens on all addresses, the same check returns 200 and the balancer marks the server healthy after the healthy threshold is met. If the curl had worked from a machine in the same subnet but the balancer still failed, the next suspect would be the firewall rule.

## Deployment options

- **Public** load balancers have an internet-facing address; **internal** ones have only private addresses, for traffic between tiers.
- **Cross-zone balancing** spreads traffic across servers in all zones, not just the zone where the request arrived.
- **Connection draining** (called **deregistration delay** on AWS) lets in-flight requests finish before a server is removed, so deploys don't cut users off.

## Where TLS ends

- **Terminated** at the balancer: it holds the certificate and can read HTTP. Needed for layer 7 routing.
- **Passed through**: a layer 4 balancer forwards the encrypted connection and the backend ends TLS.
- **Re-encrypted**: the balancer ends TLS and opens a new TLS connection to the backend.

For several regions, **global load balancers** and **DNS-based traffic managers** send users to the nearest healthy region.

## Try it

1. On a Linux machine, run `python3 -m http.server 8080 --bind 127.0.0.1` in one terminal.
2. In another, run `ss -tlnp | grep 8080` and note the address. From another machine, `curl` the server's address on port 8080 and see it fail.
3. Stop the server and run `python3 -m http.server 8080 --bind 0.0.0.0`, then repeat both checks.
4. Stop the server with Ctrl+C when you're done.

## Common mistakes

- Not allowing the load balancer's ranges on the backend's health check port.
- Using `/` as the health check path when it redirects to a login page.
- Turning on sticky sessions to hide state that should live in a shared store.
- Deploying without connection draining, so users see errors during every release.

## Key terms

- **Layer 4 load balancer**: balances connections by address and port.
- **Layer 7 load balancer**: balances HTTP requests by host, path and headers.
- **Health check**: a regular probe that decides if a backend gets traffic.
- **Session affinity**: sending a user back to the same backend.
- **Connection draining**: letting requests finish before removing a backend.
