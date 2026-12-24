# HTTP for engineers: methods, status codes, headers, HTTP/2 and HTTP/3

A user reports that the site shows "502 Bad Gateway". Is the application broken, is the load balancer wrong, or is the network in between dropping traffic? HTTP tells you a lot about where a problem is, if you can read it. You don't need to know every header and code, just the ones that point at a hop.

Think of handing a form over a counter. The method is the kind of form, the headers are the boxes you tick, and the status code is the stamp you get back.

## Requests and responses

A **request** is a method, a path, headers and an optional body. A **response** is a status code, headers and a body.

```
GET /api/orders/42 HTTP/1.1
Host: shop.example.com
Accept: application/json

HTTP/1.1 200 OK
Content-Type: application/json
Cache-Control: no-store

{"id": 42, "status": "shipped"}
```

The first block is the request: the method `GET`, the path, the protocol version and the headers. The second is the response: the status line, the headers, a blank line and the body.

## Methods: safe and idempotent

| Method | Use | Safe | Idempotent |
|---|---|---|---|
| GET | Read a resource | Yes | Yes |
| HEAD | Like GET, headers only | Yes | Yes |
| POST | Create or trigger something | No | No |
| PUT | Replace a resource | No | Yes |
| PATCH | Change part of a resource | No | Not guaranteed |
| DELETE | Remove a resource | No | Yes |

A **safe** method doesn't change anything on the server. An **idempotent** method has the same effect whether you send it once or five times. This matters for **retries**. Clients, proxies and load balancers retry requests when a connection fails, and that is only safe for idempotent methods. Retry a `PUT` and you set the same value twice. Retry a `POST` and you may create two orders.

## Status codes by family

- **1xx** informational, **2xx** success, **3xx** redirection, **4xx** a problem with the request, **5xx** a problem on the server side.

The codes that point at the network path:

- **301 and 308** are permanent redirects, **302 and 307** temporary ones; 307 and 308 keep the method and body. The `Location` header says where to go. A redirect loop often means the app thinks every request is plain HTTP because a proxy in front ended TLS.
- **401** means not authenticated: no credentials, or bad ones. **403** means authenticated (or not needed) but not allowed, which can also be a web application firewall or a policy saying no.
- **404** means no such resource, or that the request reached the wrong site because of the `Host` header or a routing rule.
- **429** means too many requests: a rate limit.
- **502 Bad Gateway**: a proxy or load balancer got a bad answer from the backend, or none at all (connection refused or reset).
- **503 Service Unavailable**: there is no healthy backend, or the service is overloaded.
- **504 Gateway Timeout**: the proxy gave up waiting for the backend.

The 502, 503 and 504 responses are usually produced by the proxy or load balancer, not by your app. The response body and the `Server` header often tell you which hop wrote them.

## Headers that matter in operations

| Header | What it tells you |
|---|---|
| `Host` | Which site the client wants; proxies route on it |
| `Content-Type` | The format of the body |
| `Cache-Control` | Who may cache the response, and for how long |
| `Location` | Where a redirect points |
| `Set-Cookie` | A cookie the client should store |
| `Authorization` | The client's credentials |
| `X-Forwarded-For`, `Forwarded` | The original client address, added by proxies |
| `Strict-Transport-Security` | Tells browsers to use HTTPS only for this site |

## HTTP/1.1, HTTP/2 and HTTP/3

- **HTTP/1.1** sends one request at a time on a connection. **Keep-alive** reuses the connection for the next request instead of opening a new one.
- **HTTP/2** **multiplexes** many requests as parallel streams over one connection, in practice one TLS connection. **gRPC** runs on HTTP/2, so every proxy on its path must support HTTP/2.
- **HTTP/3** runs over **QUIC**, which uses UDP. If a firewall blocks UDP port 443, clients fall back to HTTP/2 over TCP.

## Worked example: curl

```bash
curl -v https://shop.example.com/health

curl -I https://shop.example.com/

curl --resolve shop.example.com:443:203.0.113.10 https://shop.example.com/
```

- `curl -v` shows the connection, the TLS handshake, the request headers (lines starting with `>`) and the response headers (lines starting with `<`).
- `curl -I` sends a HEAD request and prints only the status and headers.
- `curl --resolve` makes curl use the address you give for that name. You can test a new server before DNS points at it, with the right `Host` header and certificate name.

Now place the error codes on a chain: client, then load balancer, then app. If the app process crashed and resets connections, the load balancer returns **502**. If every app server fails its health check, it returns **503**. If the app is alive but slower than the load balancer's timeout, it returns **504**. Each code points at a different hop and a different fix.

## Try it

1. Run `curl -I https://example.com` and read the status line and the headers.
2. Run `curl -v https://example.com -o /dev/null` and find the HTTP version the connection used, the `>` request lines and the `<` response lines.
3. Find the address with `dig +short example.com`, then run `curl -I --resolve example.com:443:<address> https://example.com` with that address.

Nothing is created, so there is nothing to clean up.

## Common mistakes

- Blaming the application for a 502, 503 or 504 without checking which hop produced it.
- Treating 401 and 403 as the same: one is about who you are, the other about what you may do.
- Letting a proxy or client retry POST requests and getting duplicates.
- Testing a new server by editing DNS first instead of using `curl --resolve`.
- Running gRPC through a proxy that only speaks HTTP/1.1 to the backend.

## Key terms

- **Method**: the kind of request, such as GET or POST.
- **Idempotent**: repeating the request has the same effect as sending it once.
- **Status code**: the three-digit result of a request.
- **Multiplexing**: many requests sharing one connection at the same time.
- **QUIC**: the UDP-based transport under HTTP/3.
