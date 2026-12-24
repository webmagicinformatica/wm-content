# Lab: A reverse proxy and load balancer with health checks

**Goal:** put nginx in front of three small backends, watch it spread requests, see passive health checks remove a stopped backend, produce and explain a 504 and a 502, and route two host names to different backends.

**Where and cost:** your `network-lab` Codespace from the lab "Set up your network lab and look at a real network". About 30 minutes. Free within your monthly Codespaces allowance.

**Before you start:** continue in your Codespace from "TLS with your own certificate authority" (or open it and run `scripts/reset.sh`). Work from the repository root.

## Start three backends and a proxy

1. Create the backend program. It answers with its own name, logs the `X-Forwarded-For` header, and changes behaviour when a control file exists:

```bash
mkdir -p lb/conf.d lb/ctl
cat > lb/backend.py <<'EOF'
"""A tiny web backend for the load-balancing lab.

It answers every GET with its own name. Two files change how it behaves:
  ctl/<name>.slow  -> wait 5 seconds before answering
  ctl/<name>.fail  -> close the connection without any answer
Each request is logged with the client address and the X-Forwarded-For header.
"""
import http.server
import os
import socket
import time

NAME = os.environ.get("NAME", socket.gethostname())


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if os.path.exists(f"/ctl/{NAME}.fail"):
            self.log_message("closing without an answer (fail mode)")
            self.close_connection = True
            self.connection.shutdown(socket.SHUT_RDWR)
            return
        if os.path.exists(f"/ctl/{NAME}.slow"):
            time.sleep(5)
        body = f"{NAME}\n".encode()
        try:
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass  # the proxy gave up waiting and closed the connection

    def log_message(self, fmt, *args):
        xff = self.headers.get("X-Forwarded-For", "-") if self.headers else "-"
        print(f"{NAME} from={self.client_address[0]} xff={xff} {fmt % args}", flush=True)


http.server.ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
EOF
```

2. Create the Compose file: three backends `b1`, `b2`, `b3` and an nginx proxy published on port 8080:

```bash
cat > lb/compose.yaml <<'EOF'
name: lb-lab
x-backend: &backend
  image: python:3-alpine
  command: ["python", "-u", "/app/backend.py"]
  labels:
    netlab: "1"
  volumes:
    - ./backend.py:/app/backend.py:ro
    - ./ctl:/ctl:ro

services:
  b1:
    <<: *backend
    environment:
      NAME: b1
  b2:
    <<: *backend
    environment:
      NAME: b2
  b3:
    <<: *backend
    environment:
      NAME: b3
  proxy:
    image: nginx:alpine
    labels:
      netlab: "1"
    ports:
      - "8080:80"
    volumes:
      - ./conf.d:/etc/nginx/conf.d:ro
    depends_on:
      - b1
      - b2
      - b3

networks:
  default:
    labels:
      netlab: "1"
EOF
```

3. Create the first proxy configuration. `zone` keeps the upstream state in shared memory, so all nginx worker processes take turns together:

```bash
cat > lb/conf.d/default.conf <<'EOF'
upstream app {
    zone app 64k;
    server b1:8080;
    server b2:8080;
    server b3:8080;
}

server {
    listen 80 default_server;

    location / {
        proxy_pass http://app;
    }
}
EOF
cd lb && docker compose up -d && sleep 3
```

4. Send twenty requests and count the answers:

```bash
for i in $(seq 1 20); do curl -s http://localhost:8080/; done | sort | uniq -c
```

You see `7 b1`, `7 b2` and `6 b3` (the order may differ): **round robin**, one backend after the other.

## Least connections and X-Forwarded-For

1. Replace the configuration: least connections, the client address in `X-Forwarded-For`, a short connect timeout, and passive health-check settings:

```bash
cat > conf.d/default.conf <<'EOF'
upstream app {
    zone app 64k;
    least_conn;
    server b1:8080 max_fails=2 fail_timeout=20s;
    server b2:8080 max_fails=2 fail_timeout=20s;
    server b3:8080 max_fails=2 fail_timeout=20s;
}

server {
    listen 80 default_server;

    location / {
        proxy_pass http://app;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_connect_timeout 2s;
    }
}
EOF
docker compose exec proxy nginx -s reload && sleep 1
for i in $(seq 1 6); do curl -s http://localhost:8080/; done
curl -s -H 'X-Forwarded-For: 203.0.113.50' http://localhost:8080/
docker compose logs --tail 3 b1 b2 b3
```

With one request at a time every backend has zero open connections, so least connections still takes turns. It only differs from round robin when some requests are slow. In the logs, `from=` is the proxy's address (every request reaches the backend from nginx), while `xff=` is the real client: the Codespace's address on the Docker network. The request you sent with your own header shows `xff=203.0.113.50, <codespace address>`: nginx appended the address it saw. Trust only the entries added by your own proxies.

## Passive health checks

1. Stop `b2` and send nine requests, timing them:

```bash
docker compose stop b2
time (for i in $(seq 1 9); do curl -s -o /dev/null -w '%{http_code} ' http://localhost:8080/; done); echo
for i in $(seq 1 9); do curl -s http://localhost:8080/; done | sort | uniq -c
docker compose logs proxy | grep -E 'timed out|disabled' | tail -3
```

Every request returns `200`, but the first loop takes about four seconds: two attempts to reach `b2` each waited 2 seconds, then nginx retried another backend. The second loop shows only `b1` and `b3`. The proxy log shows `upstream timed out (110: Operation timed out) while connecting to upstream` and `upstream server temporarily disabled`: after `max_fails=2` failures, `b2` is out for `fail_timeout=20s`. These are **passive** checks: nginx learns from real requests. (Active checks, which probe a health URL on a timer, are what cloud load balancers use.)

2. Bring `b2` back, wait for the 20 seconds to pass, and check:

```bash
docker compose start b2
sleep 21
for i in $(seq 1 9); do curl -s http://localhost:8080/; done | sort | uniq -c
```

All three names appear again. If `b2` doesn't return, its address changed: nginx resolves names when it loads its configuration, so run `docker compose exec proxy nginx -s reload`.

## Produce a 504 and a 502

1. Add a read timeout, make `b2` slow, and send six requests:

```bash
sed -i 's/        proxy_connect_timeout 2s;/        proxy_connect_timeout 2s;\n        proxy_read_timeout 2s;/' conf.d/default.conf
docker compose exec proxy nginx -s reload && sleep 1
touch ctl/b2.slow
for i in $(seq 1 6); do curl -s -o /dev/null -w '%{http_code} %{time_total}s\n' http://localhost:8080/; done
```

All six are `200`, but the ones that went to `b2` take about 2 seconds: nginx gave up on `b2` after `proxy_read_timeout` and quietly retried another backend (`proxy_next_upstream` retries on errors and timeouts by default). Retries hide failures from users, which is good, but they can also hide a broken backend from you.

2. Turn retries off, wait for `b2` to be retried, and try again:

```bash
sed -i 's/        proxy_read_timeout 2s;/        proxy_read_timeout 2s;\n        proxy_next_upstream off;/' conf.d/default.conf
docker compose exec proxy nginx -s reload && sleep 21
for i in $(seq 1 9); do curl -s -o /dev/null -w '%{http_code} %{time_total}s\n' http://localhost:8080/; done
docker compose logs proxy | grep 'timed out' | tail -1
```

Now two requests return `504` after about 2 seconds, then `b2` is marked failed and the rest are `200`. The log says `upstream timed out ... while reading response header from upstream`. A **504 Gateway Timeout** means the proxy reached the backend, but the backend didn't answer in time.

3. Make `b2` fail instead of being slow:

```bash
rm ctl/b2.slow && touch ctl/b2.fail
sleep 25
for i in $(seq 1 6); do curl -s -o /dev/null -w '%{http_code} ' http://localhost:8080/; done; echo
docker compose logs proxy | grep 'prematurely' | tail -1
docker compose logs b2 | tail -1
rm ctl/b2.fail
```

One or two requests return `502`. The proxy log says `upstream prematurely closed connection while reading response header from upstream`, and the `b2` log shows `closing without an answer`. A **502 Bad Gateway** means the proxy got no valid answer from the backend: refused, reset or garbage. Write both explanations in your notes. A plain `500` would be different again: that one comes from the application itself, and nginx passes it through.

## Route by host name

1. Send `api.lab.internal` to `b3` and `www.lab.internal` to `b1` and `b2`:

```bash
cat > conf.d/default.conf <<'EOF'
upstream app {
    zone app 64k;
    least_conn;
    server b1:8080 max_fails=2 fail_timeout=20s;
    server b2:8080 max_fails=2 fail_timeout=20s;
}

upstream api {
    zone api 64k;
    server b3:8080;
}

proxy_set_header Host $host;
proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
proxy_connect_timeout 2s;
proxy_read_timeout 2s;
proxy_next_upstream off;

server {
    listen 80 default_server;
    server_name www.lab.internal;

    location / {
        proxy_pass http://app;
    }
}

server {
    listen 80;
    server_name api.lab.internal;

    location / {
        proxy_pass http://api;
    }
}
EOF
docker compose exec proxy nginx -t && docker compose exec proxy nginx -s reload && sleep 1
for h in www api www api; do printf "%s -> " $h; curl -s -H "Host: $h.lab.internal" http://localhost:8080/; done
curl -s -H 'Host: other.example.com' http://localhost:8080/
```

`www` answers `b1` and `b2` in turn, and `api` always answers `b3`. nginx picks the `server` block by the `Host` header; a name that matches none, such as `other.example.com`, goes to the `default_server`, the `www` block.

## Check your work

- Requests are spread across the healthy backends.
- A stopped backend gets no traffic once nginx has marked it failed.
- You produced a 504 (slow backend) and a 502 (backend closed the connection) and can explain each.
- `api.lab.internal` and `www.lab.internal` reach different backends.

## Clean up

1. In `lb/`, run `docker compose down`. It removes the four containers and the network.
2. Go back to the repository root with `cd ..`. Keep the `lb/` files for reference. Stop the Codespace when you take a break; `scripts/reset.sh` removes every namespace and container the labs made.
