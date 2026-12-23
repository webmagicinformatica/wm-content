# Lab: Set up your Kubernetes lab in a Codespace and run your first container

**Goal:** create your own private repository `k8s-lab`, open it in a GitHub Codespace, create the Tasklist app (a small Python API, an nginx web front end and, later, Redis and Postgres), run the API as a plain container, then create a three-node Kubernetes cluster with kind and load the app's images into it. Every later lab continues from here.

**Where and cost:** a 4-core GitHub Codespace in your browser. Docker runs inside the Codespace, and kind runs each Kubernetes node as a Docker container, so you need no cloud account and no card. Personal GitHub accounts get a monthly free Codespaces allowance; check the current GitHub Codespaces billing page, and stop the Codespace when you take a break. About 25 minutes.

## Before you start

- A GitHub account, signed in at github.com, and a desktop browser.
- Basic command-line skills: `cd`, `ls`, running a script.

## 1. Create the repository and the Codespace

1. On github.com, select **+** in the top bar, then **New repository**.
2. Fill in the form:
   - **Owner:** your personal account
   - **Repository name:** `k8s-lab`
   - **Visibility:** **Private**
   - Turn on **Add README** (on some versions of the page, the check box **Add a README file**).
3. Select **Create repository**.
4. On the repository page, select the green **Code** button and open the **Codespaces** tab. Select **...** (Codespace repository configuration) and then **New with options**.
5. Set **Machine type** to **4-core** and keep the other defaults: the default image already includes Docker. Select **Create codespace**. VS Code opens in the browser after a minute or two.
6. If no terminal is open, open one with **Terminal > New Terminal** from the menu (the three-line icon at the top left). Check where you are and that Docker works:

   ```bash
   pwd
   docker version --format '{{.Server.Version}}'
   ```

   The first command prints `/workspaces/k8s-lab`. The second prints a Docker Engine version number. Run every command in these labs from `/workspaces/k8s-lab`.

## 2. Create the app and install the tools

7. Copy the whole block below and paste it into the terminal. It writes the setup script to `setup.sh`. If the browser asks for permission to paste, allow it.

```bash
cat > setup.sh <<'SETUP_EOF'
#!/usr/bin/env bash
# Creates the Tasklist app and the cluster config for the Kubernetes labs, and installs kind, kubectl and Helm.
# Run once from the repository root: bash setup.sh
set -euo pipefail
KIND_VERSION=v0.33.0
KUBECTL_VERSION=v1.38.0
HELM_VERSION=v4.3.3

mkdir -p app/api app/web kind k8s scripts

cat > app/api/requirements.txt <<'EOF'
flask==3.1.3
gunicorn==27.0.1
redis==8.2.1
psycopg[binary]==3.3.11
EOF

cat > app/api/app.py <<'EOF'
"""Tasklist API: a tiny task service for the Kubernetes labs."""
import json, os, socket, time
from flask import Flask, jsonify, request

app = Flask(__name__)
VERSION = os.environ.get("APP_VERSION", "v1")
LOG_FILE = os.environ.get("LOG_FILE", "")
state = {"ready": True, "live": True}
hog = []


class MemoryStore:
    def __init__(self):
        self.items, self.next_id = [], 1
    def ping(self):
        return True
    def list(self):
        return self.items
    def add(self, title):
        item = {"id": self.next_id, "title": title, "done": False}
        self.next_id += 1
        self.items.append(item)
        return item
    def mark_done(self, task_id):
        for i in self.items:
            if i["id"] == task_id:
                i["done"] = True
                return True
        return False
    def clear_done(self):
        before = len(self.items)
        self.items = [i for i in self.items if not i["done"]]
        return before - len(self.items)


class RedisStore:
    def __init__(self, host, password):
        import redis
        self.r = redis.Redis(host=host, port=6379, password=password or None, socket_timeout=2, decode_responses=True)
    def ping(self):
        return self.r.ping()
    def list(self):
        return [json.loads(v) for v in self.r.lrange("tasks", 0, -1)]
    def add(self, title):
        item = {"id": self.r.incr("task:id"), "title": title, "done": False}
        self.r.rpush("tasks", json.dumps(item))
        return item
    def mark_done(self, task_id):
        for idx, i in enumerate(self.list()):
            if i["id"] == task_id:
                i["done"] = True
                self.r.lset("tasks", idx, json.dumps(i))
                return True
        return False
    def clear_done(self):
        keep = [i for i in self.list() if not i["done"]]
        removed = self.r.llen("tasks") - len(keep)
        pipe = self.r.pipeline()
        pipe.delete("tasks")
        for i in keep:
            pipe.rpush("tasks", json.dumps(i))
        pipe.execute()
        return removed


class PostgresStore:
    def __init__(self, url):
        import psycopg
        self.url = url
        self.connect = lambda: psycopg.connect(self.url, connect_timeout=2)
        with self.connect() as c:
            c.execute("CREATE TABLE IF NOT EXISTS tasks (id SERIAL PRIMARY KEY, title TEXT NOT NULL, done BOOLEAN NOT NULL DEFAULT false)")
    def ping(self):
        with self.connect() as c:
            c.execute("SELECT 1")
        return True
    def list(self):
        with self.connect() as c:
            rows = c.execute("SELECT id, title, done FROM tasks ORDER BY id").fetchall()
        return [{"id": r[0], "title": r[1], "done": r[2]} for r in rows]
    def add(self, title):
        with self.connect() as c:
            r = c.execute("INSERT INTO tasks (title) VALUES (%s) RETURNING id", (title,)).fetchone()
        return {"id": r[0], "title": title, "done": False}
    def mark_done(self, task_id):
        with self.connect() as c:
            return c.execute("UPDATE tasks SET done = true WHERE id = %s", (task_id,)).rowcount > 0
    def clear_done(self):
        with self.connect() as c:
            return c.execute("DELETE FROM tasks WHERE done").rowcount


_store = None
def store():
    """Created on first use, so the app starts even when its database is not up yet."""
    global _store
    if _store is None:
        if os.environ.get("DATABASE_URL"):
            _store = PostgresStore(os.environ["DATABASE_URL"])
        elif os.environ.get("REDIS_HOST"):
            _store = RedisStore(os.environ["REDIS_HOST"], os.environ.get("REDIS_PASSWORD", ""))
        else:
            _store = MemoryStore()
    return _store


@app.after_request
def log_request(resp):
    if LOG_FILE and request.path.startswith("/api"):
        with open(LOG_FILE, "a") as f:
            f.write(f"{time.strftime('%H:%M:%S')} {request.method} {request.path} {resp.status_code}\n")
    return resp


@app.get("/healthz")
def healthz():
    return ("ok", 200) if state["live"] else ("not live", 500)


@app.get("/readyz")
def readyz():
    if not state["ready"]:
        return "not ready", 503
    try:
        store().ping()
    except Exception as e:
        return f"storage not reachable: {e.__class__.__name__}", 503
    return "ready", 200


@app.get("/api/info")
def info():
    return jsonify(version=VERSION, pod=socket.gethostname(), storage=store().__class__.__name__)


@app.get("/api/tasks")
def list_tasks():
    return jsonify(store().list())


@app.post("/api/tasks")
def add_task():
    title = (request.get_json(silent=True) or {}).get("title", "").strip()
    if not title:
        return jsonify(error="title is required"), 400
    return jsonify(store().add(title)), 201


@app.post("/api/tasks/<int:task_id>/done")
def mark_done(task_id):
    if not store().mark_done(task_id):
        return jsonify(error="no such task"), 404
    return jsonify(id=task_id, done=True)


@app.post("/api/tasks/clear-done")
def clear_done():
    return jsonify(removed=store().clear_done())


@app.get("/api/work")
def work():
    """Burns CPU for about `ms` milliseconds: used to drive the autoscaler."""
    end = time.time() + min(int(request.args.get("ms", "100")), 2000) / 1000
    n = 0
    while time.time() < end:
        n += 1
    return jsonify(loops=n, pod=socket.gethostname())


@app.post("/admin/ready/<flag>")
def set_ready(flag):
    state["ready"] = flag == "on"
    return jsonify(state)


@app.post("/admin/live/<flag>")
def set_live(flag):
    state["live"] = flag == "on"
    return jsonify(state)


@app.post("/admin/hog")
def memory_hog():
    """Allocates `mb` more megabytes and keeps them, to show memory limits."""
    mb = int(request.args.get("mb", "100"))
    hog.append(bytearray(mb * 1024 * 1024))
    return jsonify(held_mb=sum(len(b) for b in hog) // (1024 * 1024))
EOF

cat > app/api/Dockerfile <<'EOF'
FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
ARG VERSION=v1
ENV APP_VERSION=$VERSION
USER 10001
EXPOSE 8080
ENV PYTHONUNBUFFERED=1
CMD ["gunicorn", "--bind", "0.0.0.0:8080", "--workers", "1", "--threads", "4", "--access-logfile", "-", "--no-control-socket", "app:app"]
EOF

cat > app/web/index.html <<'EOF'
<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Tasklist</title>
<style>body{font-family:system-ui,sans-serif;max-width:40rem;margin:2rem auto;padding:0 1rem}li{margin:.3rem 0}small{color:#666}</style></head>
<body>
<h1>Tasklist</h1>
<form id="f"><input id="t" placeholder="New task" required> <button>Add</button></form>
<ul id="list"></ul>
<small id="info"></small>
<script>
async function load() {
  const tasks = await (await fetch('/api/tasks')).json();
  document.getElementById('list').innerHTML = tasks.map(t => '<li>' + t.title.replace(/</g, '&lt;') + '</li>').join('');
  const i = await (await fetch('/api/info')).json();
  document.getElementById('info').textContent = 'API ' + i.version + ' on ' + i.pod + ' (' + i.storage + ')';
}
document.getElementById('f').onsubmit = async e => {
  e.preventDefault();
  await fetch('/api/tasks', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({title: document.getElementById('t').value})});
  document.getElementById('t').value = '';
  load();
};
load();
</script>
</body>
</html>
EOF

cat > app/web/default.conf <<'EOF'
server {
    listen 8080;
    location /api/ {
        proxy_pass http://api:8080;
    }
    location /healthz {
        return 200 "ok\n";
    }
    location / {
        root /usr/share/nginx/html;
        index index.html;
    }
}
EOF

cat > app/web/Dockerfile <<'EOF'
FROM nginxinc/nginx-unprivileged:1.29-alpine
COPY default.conf /etc/nginx/conf.d/default.conf
COPY index.html /usr/share/nginx/html/index.html
EXPOSE 8080
EOF

cat > kind/cluster.yaml <<'EOF'
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
name: lab
nodes:
- role: control-plane
  extraPortMappings:
  - containerPort: 30080
    hostPort: 30080
- role: worker
- role: worker
EOF

cat > scripts/build.sh <<'EOF'
#!/usr/bin/env bash
# Builds both images with a tag (default v1) and loads them into the kind cluster.
set -euo pipefail
TAG="${1:-v1}"
docker build -q -t tasklist-api:"$TAG" --build-arg VERSION="$TAG" app/api
docker build -q -t tasklist-web:"$TAG" app/web
kind load docker-image tasklist-api:"$TAG" tasklist-web:"$TAG" --name lab
EOF
chmod +x scripts/build.sh

cat > scripts/call.sh <<'EOF'
#!/usr/bin/env bash
# Sends one HTTP request from inside a Pod's api container and prints the status and body.
# Usage: scripts/call.sh <pod> <METHOD> <path>, for example: scripts/call.sh api-7d9f-abcde POST /admin/ready/off
set -euo pipefail
kubectl exec "$1" -c api -- python -c '
import sys, urllib.request as u, urllib.error as e
try:
    r = u.urlopen(u.Request("http://localhost:8080" + sys.argv[2], method=sys.argv[1]), timeout=10)
    print(r.status, r.read().decode())
except e.HTTPError as x:
    print(x.code, x.read().decode())
' "$2" "$3"
EOF
chmod +x scripts/call.sh

echo "Installing kind $KIND_VERSION, kubectl $KUBECTL_VERSION and Helm $HELM_VERSION into /usr/local/bin"
curl -fsSLo /tmp/kind "https://kind.sigs.k8s.io/dl/$KIND_VERSION/kind-linux-amd64"
curl -fsSLo /tmp/kubectl "https://dl.k8s.io/release/$KUBECTL_VERSION/bin/linux/amd64/kubectl"
curl -fsSL "https://get.helm.sh/helm-$HELM_VERSION-linux-amd64.tar.gz" | tar -xz -C /tmp linux-amd64/helm
sudo install -m 0755 /tmp/kind /tmp/kubectl /tmp/linux-amd64/helm /usr/local/bin/
echo "Done. Check the versions with: kind version; kubectl version --client; helm version"
SETUP_EOF
```

8. Run it:

   ```bash
   bash setup.sh
   ```

   It creates `app/api` (the Tasklist API in Python with Flask and its `Dockerfile`), `app/web` (an nginx front end that serves one page and passes `/api/` requests to a Service called `api`), `kind/cluster.yaml`, `scripts/build.sh`, `scripts/call.sh` (sends a request from inside a Pod, used in later labs) and an empty `k8s/` folder for your manifests. Then it installs pinned versions of kind, kubectl and Helm. It ends with `Done.`

9. Check the versions:

   ```bash
   kind version
   kubectl version --client
   helm version --short
   ```

   You see kind `v0.33.0`, kubectl `v1.38.0` and Helm `v4.3.3`. kubectl also prints its Kustomize version.

## 3. Run the API as a plain container

10. Build the API image and run it. With no database settings, the API keeps tasks in memory:

    ```bash
    docker build -t tasklist-api:v1 --build-arg VERSION=v1 app/api
    docker run -d --name api-test -p 8080:8080 tasklist-api:v1
    ```

11. Call it:

    ```bash
    curl -s localhost:8080/healthz; echo
    curl -s -X POST -H 'Content-Type: application/json' -d '{"title":"Learn Pods"}' localhost:8080/api/tasks; echo
    curl -s localhost:8080/api/tasks; echo
    curl -s localhost:8080/api/info; echo
    ```

    `healthz` answers `ok`, the POST returns the new task with `"id":1`, the list shows it, and `info` shows `"version":"v1"`, `"storage":"MemoryStore"` and a `pod` value, which is the container's hostname.

12. Look at the container's processes from the host and from inside:

    ```bash
    docker top api-test
    docker exec api-test sh -c 'id; ls /proc | grep -E "^[0-9]+$"'
    ```

    From the host you see two `gunicorn` processes with ordinary host process IDs, running as user `10001`. Inside, `id` shows `uid=10001`, and the process list starts at `1`: the PID namespace gives the container its own numbering. A container is a normal Linux process with a restricted view.

13. Remove the test container:

    ```bash
    docker rm -f api-test
    ```

## 4. Create the cluster

14. Look at the cluster definition, then create the cluster. It takes one to three minutes:

    ```bash
    cat kind/cluster.yaml
    kind create cluster --config kind/cluster.yaml
    ```

    The file asks for one `control-plane` node and two `worker` nodes, and maps port `30080` of the control plane node to the Codespace, which a NodePort Service uses later. kind prints `Set kubectl context to "kind-lab"` at the end.

15. Check the nodes and the system Pods:

    ```bash
    kubectl get nodes -o wide
    kubectl get pods -n kube-system
    docker ps --format '{{.Names}}'
    ```

    Three nodes are `Ready`: `lab-control-plane`, `lab-worker` and `lab-worker2`. In `kube-system` you see `etcd-lab-control-plane`, `kube-apiserver-lab-control-plane`, `kube-controller-manager-lab-control-plane`, `kube-scheduler-lab-control-plane`, two `coredns-...` Pods, one `kube-proxy-...` and one `kindnet-...` Pod per node (kindnet is kind's network plugin). `docker ps` shows the three nodes as containers. If a Pod still shows `ContainerCreating`, wait a few seconds and run the command again.

## 5. Load the images into the cluster

16. The nodes run their own container runtime (containerd), so they can't see images in the Codespace's Docker. The build script builds both images with a tag and loads them into every node:

    ```bash
    cat scripts/build.sh
    ./scripts/build.sh v1
    ```

    It prints `Image: "tasklist-api:v1" ... loading...` and the same for `tasklist-web:v1`.

17. Confirm a node has them:

    ```bash
    docker exec lab-worker crictl images | grep tasklist
    ```

    You see `docker.io/library/tasklist-api` and `docker.io/library/tasklist-web`, both with tag `v1`.

18. Save your work:

    ```bash
    git add -A
    git commit -m "Tasklist app and kind cluster"
    git push
    ```

## Check your work

- `kubectl get nodes` shows three `Ready` nodes.
- `kubectl get pods -n kube-system` shows the API server, etcd, scheduler, controller manager, CoreDNS and kube-proxy Pods running.
- `docker exec lab-worker crictl images | grep tasklist` lists both images with tag `v1`.

## When you come back after a break

A stopped Codespace stops the node containers too. When you open the Codespace again, start them and wait for the nodes:

```bash
docker start lab-control-plane lab-worker lab-worker2
kubectl wait --for=condition=Ready nodes --all --timeout=180s
```

If the cluster doesn't recover, delete it and create it again with `kind delete cluster --name lab`, `kind create cluster --config kind/cluster.yaml` and `./scripts/build.sh v1`. Your manifests are in the repository, so you can re-apply them.

## Clean up

Keep the cluster for the next lab. Stop the Codespace when you take a break (on github.com: **Code > Codespaces**, then **...** next to the Codespace and **Stop codespace**); the cluster comes back with `docker start`, as above, or you can recreate it from `kind/cluster.yaml`.
