# Lab: Adapter and ambassador containers: reformat logs and proxy outgoing calls

**Goal:** build the two multi-container patterns the previous lab didn't: an **adapter** that turns an app's own log format into structured JSON other tools can read, and an **ambassador** that the app calls on `localhost`, which forwards the calls to the real backend. Both run as native sidecars next to an app you don't change.

**Where and cost:** your own computer, on the kind cluster from lab 01-1. Free. About 20 minutes.

**Before you start:** do the lab "An init container, a native sidecar and a persistent volume" first. Continue on the `ckad` cluster with the `k` alias, then:

```bash
mkdir -p ~/ckad/lab05b && cd ~/ckad/lab05b
k create namespace patterns-lab
k config set-context --current --namespace=patterns-lab
```

## Step 1: An adapter

1. The "legacy app" writes lines like `2026-12-25 10:00:01|WARN|disk 81%` to a file. The adapter reads the file and prints each line as JSON. Save `adapter.yaml`:

   ```yaml
   apiVersion: v1
   kind: Pod
   metadata:
     name: legacy
   spec:
     initContainers:
     - name: adapter
       image: busybox:1.37
       restartPolicy: Always
       command: ["sh", "-c"]
       args:
       - |
         touch /logs/app.log
         tail -F /logs/app.log | while IFS='|' read -r ts level msg; do
           echo "{\"time\":\"$ts\",\"level\":\"$level\",\"message\":\"$msg\"}"
         done
       volumeMounts:
       - name: logs
         mountPath: /logs
     containers:
     - name: app
       image: busybox:1.37
       command: ["sh", "-c"]
       args:
       - |
         i=0
         while true; do
           i=$((i+1))
           echo "$(date '+%F %T')|INFO|request $i served" >> /logs/app.log
           [ $((i % 3)) -eq 0 ] && echo "$(date '+%F %T')|WARN|slow request $i" >> /logs/app.log
           sleep 5
         done
       volumeMounts:
       - name: logs
         mountPath: /logs
     volumes:
     - name: logs
       emptyDir: {}
   ```

   The adapter is an init container with `restartPolicy: Always`: a native sidecar that starts before the app and keeps running beside it.
2. Run it and compare the two views:

   ```bash
   k apply -f adapter.yaml
   k wait --for=condition=Ready pod/legacy --timeout=90s
   sleep 20
   k exec legacy -c app -- tail -3 /logs/app.log
   k logs legacy -c adapter --tail 3
   ```

   The app's file has pipe-separated lines; the adapter's output has the same events as JSON, such as `{"time":"2026-12-25 10:00:15","level":"WARN","message":"slow request 3"}`. A log collector reading container output now gets structured fields, and the app wasn't changed.

## Step 2: An ambassador

3. Create the real backend: a Deployment and Service in another namespace, which the app shouldn't need to know about:

   ```bash
   k create namespace backend
   k -n backend create deployment orders --image=nginx:1.28
   k -n backend expose deployment orders --port=80
   k -n backend rollout status deployment orders
   ```

4. The ambassador is nginx configured as a proxy: it listens on port 8080 in the Pod and forwards to the backend's full DNS name. Create its configuration:

   ```bash
   cat > proxy.conf <<'EOF'
   server {
     listen 8080;
     location / {
       proxy_pass http://orders.backend.svc.cluster.local;
       add_header X-Via ambassador;
     }
   }
   EOF
   k create configmap ambassador-conf --from-file=default.conf=proxy.conf
   ```

5. Save `ambassador.yaml`. The app only ever calls `http://localhost:8080`:

   ```yaml
   apiVersion: v1
   kind: Pod
   metadata:
     name: client
   spec:
     initContainers:
     - name: ambassador
       image: nginx:1.28
       restartPolicy: Always
       ports:
       - containerPort: 8080
       volumeMounts:
       - name: conf
         mountPath: /etc/nginx/conf.d
     containers:
     - name: app
       image: busybox:1.37
       command: ["sh", "-c", "while true; do wget -qS -O /dev/null http://localhost:8080/ 2>&1 | grep -E 'HTTP/|X-Via'; sleep 10; done"]
     volumes:
     - name: conf
       configMap:
         name: ambassador-conf
   ```

6. Run it:

   ```bash
   k apply -f ambassador.yaml
   k wait --for=condition=Ready pod/client --timeout=90s
   sleep 15
   k logs client -c app --tail 4
   k logs client -c ambassador --tail 2
   ```

   The app logs `HTTP/1.1 200 OK` and `X-Via: ambassador`: its call to `localhost` reached nginx in the `backend` namespace through the ambassador. The ambassador's access log shows the requests from `127.0.0.1`: containers in a Pod share one network namespace.
7. Move the backend without touching the app. Point the ambassador at a different Service and restart the Pod:

   ```bash
   k -n backend create deployment orders-v2 --image=httpd:2.4
   k -n backend expose deployment orders-v2 --port=80
   k -n backend rollout status deployment orders-v2
   sed -i 's/orders.backend/orders-v2.backend/' proxy.conf
   k create configmap ambassador-conf --from-file=default.conf=proxy.conf $do | k apply -f -
   k delete pod client $now && k apply -f ambassador.yaml
   k wait --for=condition=Ready pod/client --timeout=90s
   sleep 3
   k exec client -c app -- wget -qO- http://localhost:8080/
   ```

   The answer is now Apache's `<html><body><h1>It works!</h1></body></html>`. The app's command and address didn't change; only the ambassador's configuration did. (nginx reads its configuration at start, so the Pod had to restart.) The `apply` of the ConfigMap prints a warning about a missing last-applied annotation, because it was made with `create`; that's expected, and `apply` adds it.

## Check your work

- `k logs legacy -c adapter --tail 1` prints a JSON line.
- `k exec client -c app -- wget -qO- http://localhost:8080/` returns Apache's default page, `<h1>It works!</h1>`.
- `k get pod legacy client` shows `2/2` READY for both (the sidecar counts as a container).

## Clean up

```bash
k delete namespace patterns-lab backend
k config set-context --current --namespace=default
cd ~ && rm -r ~/ckad/lab05b
```

## Troubleshooting

- **The adapter prints nothing.** Check the app writes: `k exec legacy -c app -- tail /logs/app.log`. Both containers must mount the same volume at `/logs`.
- **The app logs `wget: server returned error: HTTP/1.1 502 Bad Gateway`.** nginx can't reach the backend. Check `k -n backend get endpoints orders` lists a Pod IP, and the name in `proxy.conf` is `orders.backend.svc.cluster.local`.
- **`client` is stuck in `Init:CrashLoopBackOff`.** nginx rejected the configuration. Read `k logs client -c ambassador`; usually a missing `;` or brace in `proxy.conf`.
