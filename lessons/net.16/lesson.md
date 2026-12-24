# Proxies, reverse proxies and API gateways

Your app's logs show every visitor coming from the same address, `10.0.1.5`. Rate limiting blocks everyone at once, and your audit trail is useless. The cause is not an attack: there is a proxy in front of the app, and the app is reading the proxy's address instead of the client's. Proxies sit in almost every path you will work with, so it pays to know what each kind adds and what it changes.

A forward proxy is like a company's travel desk that books trips for staff. A reverse proxy is like a hotel reception that decides which member of staff handles your request.

## Forward and reverse proxies

A **proxy** receives a request, makes its own request onward, and passes the answer back. The difference is who it works for.

| Forward proxy | Reverse proxy |
|---|---|
| Acts for **clients** | Acts for **servers** |
| Sits at the edge of an office or private network | Sits in front of your applications |
| Controls and logs outbound web access | Spreads, protects and routes inbound traffic |
| Clients must be configured to use it | Clients don't know it's there |

Programs find a forward proxy through environment variables:

```bash
export HTTPS_PROXY=http://proxy.example.com:3128
export NO_PROXY=localhost,127.0.0.1,.internal.example.com
```

`NO_PROXY` lists destinations that should be reached directly, such as internal names. For HTTPS, the client asks the proxy to open a tunnel with the `CONNECT` method, so the proxy sees the hostname but not the content.

Reverse proxies include **nginx**, **Envoy** and **HAProxy**, and the cloud load balancers are reverse proxies too.

## What a reverse proxy adds

- **TLS termination**: certificates live on the proxy, not on every server.
- **Routing** by host and path: `api.example.com` to one group of servers, `/images` to another.
- **Compression** and **caching** of responses.
- **Rate limits** to protect the backend.
- **Retries** and **timeouts** when a backend fails or is slow.

## What a reverse proxy changes

The backend now sees a connection from the proxy, not from the client. The proxy passes the client's address in a header:

- `X-Forwarded-For`: a list of addresses, with each proxy appending the address it received the request from.
- `Forwarded`: the standard header that carries the same information in one format.
- At layer 4, where there are no HTTP headers, the **PROXY protocol** adds a short header with the client's address at the start of the TCP connection.

**Trust only headers set by your own proxy.** A client can send its own `X-Forwarded-For` with any address in it. Configure your app or framework to trust the address added by your known proxies, and ignore anything a client wrote.

## API gateways

An **API gateway** is a reverse proxy with API concerns added:

- **Authentication** of callers, for example by tokens or **API keys**.
- **Quotas** and rate limits per caller.
- **Request validation** against a schema before the backend sees it.
- **Versioning** and routing between API versions.

Examples are **Amazon API Gateway**, **Azure API Management** and **Apigee** on Google Cloud.

## Timeouts stack

Every hop has a timeout: the client, the proxy and the app. They must fit together. If the app may take 60 seconds but the proxy gives up after 30, the client gets a **504** while the app is still working. Make the app give up first, then the proxy, then the client, so each layer gets a clean answer from the one behind it.

## Service meshes

A **service mesh** puts a proxy beside every service, or on every node. The proxies handle **mutual TLS** between services, retries, timeouts and traffic splitting, without changing the application code.

## Worked example: nginx in front of two app servers

```nginx
upstream app_servers {
    server 10.0.2.10:8080;
    server 10.0.2.11:8080;
}

server {
    listen 80;
    server_name shop.example.com;
    location / {
        proxy_pass http://app_servers;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_read_timeout 30s;
    }
}
```

- The `upstream` block names two backends; nginx spreads requests across them.
- `proxy_set_header Host $host` passes the original hostname.
- `$proxy_add_x_forwarded_for` appends the client's address to any `X-Forwarded-For` header it received.
- `proxy_read_timeout 30s` is this hop's timeout; the app must answer within it.

## Try it

1. On a Linux machine with Docker, run `docker run --rm -d --name rp -p 8080:80 nginx`.
2. Run `curl -v http://localhost:8080/ -H "X-Forwarded-For: 198.51.100.7"` and read the response headers. The `Server: nginx` header shows which software answered; behind a real reverse proxy, that is often the proxy, not your app.
3. Run `docker logs rp`. The line starts with the connection address nginx saw, and ends with the `X-Forwarded-For` value you sent: anyone can write that header, which is why you trust only your own proxy's.
4. Clean up with `docker stop rp`.

## Common mistakes

- Logging or rate limiting on the proxy's address instead of the client's.
- Trusting any `X-Forwarded-For` value, so clients can claim to be anyone.
- Forgetting `NO_PROXY`, so internal traffic goes out through the company proxy and fails.
- Setting the proxy timeout shorter than the app's normal response time, and getting 504s.

## Key terms

- **Forward proxy**: acts for clients on their way out.
- **Reverse proxy**: acts for servers and receives their inbound traffic.
- **X-Forwarded-For**: the header that carries the original client address.
- **PROXY protocol**: passes the client address at layer 4.
- **API gateway**: a reverse proxy with authentication, quotas and validation.
