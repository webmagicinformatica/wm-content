# Lab: Cache at the edge: Cache-Control, cache keys, invalidation and stale content

**Goal:** put a caching proxy (nginx, standing in for a CDN edge) in front of an origin, and learn what a CDN caches by watching it. You see a `MISS` turn into a `HIT`, `no-store` and `private` responses that are never cached, and a content expiry. You fix a cache key that tracking parameters split into many copies, change content with a versioned URL, and keep serving stale content while the origin is down.

**Where and cost:** your `network-lab` Codespace from the lab "Set up your network lab and look at a real network". About 25 minutes. Free within your monthly Codespaces allowance.

**Before you start:** continue in your Codespace from "A reverse proxy and load balancer with health checks" (or open it and run `scripts/reset.sh`). Work from the repository root. Watch the lesson "CDNs and caching at the edge: cache keys, cache headers, origins and invalidation" first.

## Start an origin and an edge

1. Create the origin. Each response says what was asked for and the time the origin made it, so you can tell a cached copy from a fresh one. Each path sends a different `Cache-Control` header:

```bash
mkdir -p edge/conf.d
cat > edge/origin.py <<'EOF'
"""The origin for the edge-caching lab: every response says when the origin made it."""
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

RULES = {  # path -> Cache-Control header the origin sends
    "/static/logo.txt": "public, max-age=30",
    "/page": "public, max-age=30",
    "/api/time": "no-store",
    "/account": "private, max-age=30",
}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlsplit(self.path).path
        if path not in RULES:
            self.send_error(404)
            return
        body = f"{self.path} made by the origin at {time.strftime('%H:%M:%S')}\n".encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Cache-Control", RULES[path])
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        print(f"origin hit: {self.path}", flush=True)


ThreadingHTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
EOF
```

2. Create the Compose file and the edge's first configuration. `proxy_cache_path` sets up a cache on disk with 10 MB of keys in memory. `proxy_cache_key` is what the edge uses to decide whether two requests are "the same". `X-Cache-Status` tells you what the cache did:

```bash
cat > edge/compose.yaml <<'EOF'
name: edge-lab
services:
  origin:
    image: python:3.12-alpine
    command: ["python", "-u", "/app/origin.py"]
    labels:
      netlab: "1"
    volumes:
      - ./origin.py:/app/origin.py:ro
  edge:
    image: nginx:alpine
    labels:
      netlab: "1"
    ports:
      - "8081:80"
    volumes:
      - ./conf.d:/etc/nginx/conf.d:ro
    depends_on:
      - origin

networks:
  default:
    labels:
      netlab: "1"
EOF
cat > edge/conf.d/default.conf <<'EOF'
proxy_cache_path /var/cache/nginx/edge levels=1:2 keys_zone=edge:10m max_size=100m inactive=10m use_temp_path=off;

server {
    listen 80;

    location / {
        proxy_pass http://origin:8000;
        proxy_cache edge;
        proxy_cache_key $scheme$host$request_uri;
        add_header X-Cache-Status $upstream_cache_status always;
    }
}
EOF
cd edge
docker compose up -d
```

3. Make a small helper that prints the cache status, the `Cache-Control` header and the body on one line:

```bash
c() { curl -s -D - -o /tmp/body "http://localhost:8081$1" | grep -i -E '^(x-cache-status|cache-control):' | tr -d '\r' | tr '\n' ' '; cat /tmp/body; }
```

## Watch what gets cached

4. Ask for the static file twice:

```bash
c /static/logo.txt
c /static/logo.txt
```

The first line shows `X-Cache-Status: MISS`: the edge had no copy, fetched it from the origin and stored it. The second shows `HIT` with the **same** time in the body: the origin wasn't asked. The origin allowed this with `public, max-age=30`.

5. Now the API and the account page:

```bash
c /api/time; c /api/time
c /account; c /account
```

All four are `MISS`, and the body time changes. `no-store` tells every cache never to keep the response. `private` means only the user's own browser may keep it, never a shared cache such as a CDN. Getting this header wrong is how one user's account page ends up served to another user.

6. Check what reached the origin:

```bash
docker compose logs origin | grep 'origin hit'
```

`/static/logo.txt` appears once, `/api/time` and `/account` twice each.

## Fix a split cache key

7. The page varies by language. Ask for it the way real traffic does, with marketing parameters on the end:

```bash
c "/page?lang=en"
c "/page?lang=en"
c "/page?lang=en&utm_source=mail"
c "/page?lang=en&utm_source=ad"
```

The second line is a `HIT`, but the last two are `MISS`: the key includes the whole query string, so every new `utm_source` value is a new cache entry with the same content. On a CDN this lowers your hit ratio and sends more traffic to the origin.

8. Give `/page` its own key, built from the path and only the parameter that changes the content. Add a `location` for it and reload:

```bash
cat > conf.d/default.conf <<'EOF'
proxy_cache_path /var/cache/nginx/edge levels=1:2 keys_zone=edge:10m max_size=100m inactive=10m use_temp_path=off;

server {
    listen 80;

    location / {
        proxy_pass http://origin:8000;
        proxy_cache edge;
        proxy_cache_key $scheme$host$request_uri;
        add_header X-Cache-Status $upstream_cache_status always;
    }

    location /page {
        proxy_pass http://origin:8000;
        proxy_cache edge;
        proxy_cache_key $scheme$host$uri?lang=$arg_lang;
        add_header X-Cache-Status $upstream_cache_status always;
    }
}
EOF
docker compose exec edge nginx -s reload && sleep 1
c "/page?lang=en&utm_source=social"
c "/page?lang=en&utm_source=print"
c "/page?lang=fr&utm_source=print"
```

The first two show `HIT` (or a `MISS` then a `HIT` if the copy from step 7 already expired), and both have the same body time: `utm_source` no longer changes the key. `lang=fr` is a separate entry, which is right, because its content differs. CDNs call this the cache key policy: include only what changes the response.

## Expiry and invalidation

9. Wait for the 30 seconds of `max-age` to pass, then ask again:

```bash
sleep 31
c /static/logo.txt
c /static/logo.txt
```

The first is `EXPIRED`: the copy was too old, so the edge fetched a new one (look at the new time). The second is a `HIT` on the new copy.

10. You changed the logo and can't wait for the old copies to expire everywhere. CDNs offer a purge API, but the reliable habit is a **versioned URL**: the new content gets a new address, so no cache has it yet:

```bash
c "/static/logo.txt?v=2"
c "/static/logo.txt?v=2"
```

`MISS`, then `HIT`. Build tools do this with a hash in the file name, for example `app.3f9a1c.js`. The page that links to it uses a short `max-age`, and the versioned assets can then be cached for a year.

## Serve stale content when the origin is down

11. Let the static files survive an origin outage. Rewrite the configuration with a third location, `/static/`, that has `proxy_cache_use_stale`, reload, and fill the cache:

```bash
cat > conf.d/default.conf <<'EOF'
proxy_cache_path /var/cache/nginx/edge levels=1:2 keys_zone=edge:10m max_size=100m inactive=10m use_temp_path=off;

server {
    listen 80;

    location / {
        proxy_pass http://origin:8000;
        proxy_cache edge;
        proxy_cache_key $scheme$host$request_uri;
        add_header X-Cache-Status $upstream_cache_status always;
    }

    location /page {
        proxy_pass http://origin:8000;
        proxy_cache edge;
        proxy_cache_key $scheme$host$uri?lang=$arg_lang;
        add_header X-Cache-Status $upstream_cache_status always;
    }

    location /static/ {
        proxy_pass http://origin:8000;
        proxy_cache edge;
        proxy_cache_key $scheme$host$request_uri;
        proxy_cache_use_stale error timeout http_502 http_503 http_504;
        add_header X-Cache-Status $upstream_cache_status always;
    }
}
EOF
docker compose exec edge nginx -t && docker compose exec edge nginx -s reload && sleep 1
c /static/logo.txt
```

`nginx -t` says the configuration `test is successful`, and the request shows `HIT` or `MISS`.

12. Wait until the copies are out of date, then stop the origin and ask for both kinds of content:

```bash
sleep 31
docker compose stop origin
c /static/logo.txt
c "/page?lang=en"
```

`/static/logo.txt` comes back as `STALE` with the old time: the origin couldn't be reached, so the edge served its expired copy rather than an error. `/page` has no stale rule and returns a `502 Bad Gateway` page. Each request can take a few seconds while nginx tries to reach the origin. `docker compose logs edge | grep error` shows `connect() failed ... while connecting to upstream`.

13. Start the origin again:

```bash
docker compose start origin && sleep 2
c /static/logo.txt
```

The status is `EXPIRED` with a new time: the edge refreshed its copy.

## Check your work

- You saw `MISS`, `HIT`, `EXPIRED` and `STALE`, and you can say which header or setting caused each.
- `no-store` and `private` responses were never served from the edge.
- After the cache key change, two different `utm_source` values gave a `HIT` on the same copy.
- With the origin stopped, `/static/logo.txt` was served `STALE` and `/page` returned 502.

## Clean up

1. In `edge/`, run `docker compose down`. It removes both containers and the network, and with them the cache.
2. Go back to the repository root with `cd ..`. Keep the `edge/` files for reference. Stop the Codespace when you take a break.

## Troubleshooting

- **`curl: (7) Failed to connect to localhost port 8081`.** The edge isn't running: `docker compose ps` in `edge/`, then `docker compose logs edge`. Another process may already use 8081; change `"8081:80"` and the port in the `c` function.
- **Every request is a `MISS`.** Check the `Cache-Control` the origin sent (it's in the `c` output). nginx doesn't cache responses with `no-store`, `private`, `no-cache` or a `Set-Cookie` header.
- **`nginx -s reload` fails.** Run `docker compose exec edge nginx -t` to see the line with the error, fix the file in `conf.d/` and reload again.
- **Still `STALE` after starting the origin.** The origin's address changed, and nginx resolved `origin` when it last loaded its configuration. Run `docker compose exec edge nginx -s reload` and ask again.
- **`c: command not found`.** The function lives only in the terminal where you defined it. Run step 3 again.
