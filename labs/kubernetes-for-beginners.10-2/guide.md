# Capstone: Make the Tasklist app production-ready

**Goal:** review your Tasklist Helm chart against a production readiness checklist, close every gap, install the release into a fresh, locked-down `tasklist-prod` namespace, pass a smoke test, roll a new version out and back under load with no failed requests, and document how to run it.

**Where and cost:** your `k8s-lab` Codespace and kind cluster, with Envoy Gateway and metrics-server from earlier labs. No cost beyond Codespace time. About 45 minutes.

## Before you start

Continue from the earlier labs: the `tasklist` Helm release, the chart in `charts/tasklist`, the `tasklist-api:v3` and `tasklist-web:v3` images from the Helm lab, the zone labels on the workers, Envoy Gateway with the `eg` GatewayClass, and metrics-server. If you stopped the Codespace, start the cluster with `docker start lab-control-plane lab-worker lab-worker2`.

## 1. Review against the checklist

1. Compare the chart with the checklist below and note, for each line, whether the chart already covers it. Today the chart holds only the API and web Deployments and Services; everything else in `tasklist` was created with `kubectl`.

   | Area | What production needs | Where it goes |
   |---|---|---|
   | Images | Immutable versions: never reuse a tag; third-party images pinned by digest | `values-prod.yaml` |
   | Resources | Requests and limits on every container | Already in the templates |
   | Health | Startup, readiness and liveness probes; a `preStop` pause | API template; web and Postgres readiness |
   | Availability | 3 or more API replicas, spread across zones, a PodDisruptionBudget, `maxUnavailable: 0` rollouts | HPA (minimum 3), PDB, spread constraint |
   | Scaling | HorizontalPodAutoscaler on CPU | `templates/autoscaling.yaml` |
   | Config and Secrets | ConfigMaps in the chart, a rollout when they change; Secrets created outside Git | `templates/config.yaml`; Secret by hand |
   | Security | `restricted` Pod Security enforced; non-root, read-only root filesystem, no capabilities | Namespace labels; existing security contexts |
   | Network | Default-deny NetworkPolicies with explicit allows; one entry point through a Gateway | `templates/networkpolicies.yaml`, `templates/gateway.yaml` |
   | Data | Database on a PersistentVolume | `templates/postgres.yaml` |
   | Operations | A smoke test, a rollback procedure, a README | `scripts/smoke.sh`, `README.md` |

   Backups, alerting, TLS, a dedicated service account per app and image scanning also belong on a real checklist; they are beyond this lab, and the README should say so.

## 2. Close the gaps in the chart

New parts are switched on by values, so the existing `tasklist` release, whose ConfigMaps and policies were created with `kubectl`, keeps working.

2. In `charts/tasklist/templates/api.yaml`, make the Redis Secret optional (the production API uses only Postgres) by replacing the `secretRef` entry for `redis-auth` with:

   ```yaml
           {{- with .Values.api.redisSecret }}
           - secretRef:
               name: {{ . }}
           {{- end }}
   ```

   And replace the `tasklist.example.com/config-hash` annotation's value with a hash of the config template, so any ConfigMap change rolls out new Pods:

   ```yaml
           tasklist.example.com/config-hash: {{ include (print $.Template.BasePath "/config.yaml") . | sha256sum | trunc 16 | quote }}
   ```

3. In `charts/tasklist/templates/web.yaml`, make the NodePort optional; production traffic comes through the Gateway:

   ```yaml
   spec:
     type: {{ if .Values.web.nodePort }}NodePort{{ else }}ClusterIP{{ end }}
     selector:
       app.kubernetes.io/name: web
     ports:
     - name: http
       port: 80
       targetPort: http
       {{- with .Values.web.nodePort }}
       nodePort: {{ . }}
       {{- end }}
   ```

   Replace `templates/NOTES.txt` so it fits both cases:

   ```text
   Tasklist API {{ .Values.api.image.tag }} and web {{ .Values.web.image.tag }} are installed in {{ .Release.Namespace }}.
   {{- if .Values.web.nodePort }}
   Open http://localhost:{{ .Values.web.nodePort }} in the Codespace.
   {{- else if .Values.gateway.enabled }}
   Reach the app through the Gateway "tasklist" in {{ .Release.Namespace }}.
   {{- end }}
   ```

4. Add these new templates. `templates/config.yaml`:

   ```yaml
   {{- if .Values.config.enabled }}
   apiVersion: v1
   kind: ConfigMap
   metadata:
     name: api-env
     labels:
       app.kubernetes.io/name: api
   data:
     TASKLIST_BANNER: {{ .Values.config.banner | quote }}
   ---
   apiVersion: v1
   kind: ConfigMap
   metadata:
     name: api-files
     labels:
       app.kubernetes.io/name: api
   data:
     settings.ini: |
       [tasks]
       max_title_length = 120
       page_size = 50
   {{- end }}
   ```

   `templates/postgres.yaml`, the hardened StatefulSet from the security lab with the image and sizes taken from values:

   ```yaml
   {{- if .Values.postgres.enabled }}
   apiVersion: v1
   kind: Service
   metadata:
     name: postgres
     labels:
       app.kubernetes.io/name: postgres
   spec:
     clusterIP: None
     selector:
       app.kubernetes.io/name: postgres
     ports:
     - name: postgres
       port: 5432
   ---
   apiVersion: apps/v1
   kind: StatefulSet
   metadata:
     name: postgres
     labels:
       app.kubernetes.io/name: postgres
       app.kubernetes.io/part-of: tasklist
   spec:
     serviceName: postgres
     replicas: 1
     selector:
       matchLabels:
         app.kubernetes.io/name: postgres
     template:
       metadata:
         labels:
           app.kubernetes.io/name: postgres
           app.kubernetes.io/part-of: tasklist
       spec:
         securityContext:
           runAsNonRoot: true
           runAsUser: 999
           runAsGroup: 999
           seccompProfile:
             type: RuntimeDefault
         containers:
         - name: postgres
           image: {{ .Values.postgres.image | quote }}
           securityContext:
             allowPrivilegeEscalation: false
             readOnlyRootFilesystem: true
             capabilities:
               drop: ["ALL"]
           ports:
           - name: postgres
             containerPort: 5432
           env:
           - name: POSTGRES_USER
             value: tasklist
           - name: POSTGRES_DB
             value: tasklist
           - name: POSTGRES_PASSWORD
             valueFrom:
               secretKeyRef:
                 name: postgres-auth
                 key: POSTGRES_PASSWORD
           readinessProbe:
             exec:
               command: ["pg_isready", "-U", "tasklist", "-d", "tasklist"]
             periodSeconds: 5
           volumeMounts:
           - name: tmp
             mountPath: /tmp
           - name: run
             mountPath: /var/run/postgresql
           - name: data
             mountPath: /var/lib/postgresql
           resources:
             {{- toYaml .Values.postgres.resources | nindent 10 }}
         volumes:
         - name: tmp
           emptyDir: {}
         - name: run
           emptyDir: {}
     volumeClaimTemplates:
     - metadata:
         name: data
       spec:
         accessModes: ["ReadWriteOnce"]
         resources:
           requests:
             storage: {{ .Values.postgres.storage }}
   {{- end }}
   ```

   `templates/autoscaling.yaml`:

   ```yaml
   {{- if .Values.autoscaling.enabled }}
   apiVersion: autoscaling/v2
   kind: HorizontalPodAutoscaler
   metadata:
     name: api
   spec:
     scaleTargetRef:
       apiVersion: apps/v1
       kind: Deployment
       name: api
     minReplicas: {{ .Values.autoscaling.minReplicas }}
     maxReplicas: {{ .Values.autoscaling.maxReplicas }}
     metrics:
     - type: Resource
       resource:
         name: cpu
         target:
           type: Utilization
           averageUtilization: {{ .Values.autoscaling.cpuPercent }}
     behavior:
       scaleDown:
         stabilizationWindowSeconds: 60
   ---
   apiVersion: policy/v1
   kind: PodDisruptionBudget
   metadata:
     name: api
   spec:
     minAvailable: 2
     selector:
       matchLabels:
         app.kubernetes.io/name: api
   {{- end }}
   ```

   `templates/networkpolicies.yaml`, your policies without the Redis rules:

   ```yaml
   {{- if .Values.networkPolicies.enabled }}
   # 1. Nothing may reach any Pod in this namespace unless another policy allows it.
   apiVersion: networking.k8s.io/v1
   kind: NetworkPolicy
   metadata:
     name: default-deny-ingress
   spec:
     podSelector: {}
     policyTypes: ["Ingress"]
   ---
   # 2. The web front end accepts traffic from anywhere on its port (NodePort and Gateway).
   apiVersion: networking.k8s.io/v1
   kind: NetworkPolicy
   metadata:
     name: web-allow-http
   spec:
     podSelector:
       matchLabels:
         app.kubernetes.io/name: web
     policyTypes: ["Ingress"]
     ingress:
     - ports:
       - port: 8080
   ---
   # 3. The API accepts traffic from the web Pods, from API clients in this namespace, and from the Gateway's proxy.
   apiVersion: networking.k8s.io/v1
   kind: NetworkPolicy
   metadata:
     name: api-allow-clients
   spec:
     podSelector:
       matchLabels:
         app.kubernetes.io/name: api
     policyTypes: ["Ingress"]
     ingress:
     - from:
       - podSelector:
           matchLabels:
             app.kubernetes.io/name: web
       - podSelector:
           matchLabels:
             tasklist.example.com/api-client: "true"
       - namespaceSelector:
           matchLabels:
             kubernetes.io/metadata.name: envoy-gateway-system
       ports:
       - port: 8080
   ---
   # Postgres accepts traffic only from the API Pods.
   apiVersion: networking.k8s.io/v1
   kind: NetworkPolicy
   metadata:
     name: postgres-allow-api
   spec:
     podSelector:
       matchLabels:
         app.kubernetes.io/name: postgres
     policyTypes: ["Ingress"]
     ingress:
     - from:
       - podSelector:
           matchLabels:
             app.kubernetes.io/name: api
       ports:
       - port: 5432
   ---
   # The API may only talk to Postgres and to the cluster DNS.
   apiVersion: networking.k8s.io/v1
   kind: NetworkPolicy
   metadata:
     name: api-egress
   spec:
     podSelector:
       matchLabels:
         app.kubernetes.io/name: api
     policyTypes: ["Egress"]
     egress:
     - to:
       - podSelector:
           matchLabels:
             app.kubernetes.io/name: postgres
       ports:
       - port: 5432
     - to:
       - namespaceSelector:
           matchLabels:
             kubernetes.io/metadata.name: kube-system
         podSelector:
           matchLabels:
             k8s-app: kube-dns
       ports:
       - port: 53
         protocol: UDP
       - port: 53
         protocol: TCP
   {{- end }}
   ```

   `templates/gateway.yaml`, a Gateway and HTTPRoute of the release's own:

   ```yaml
   {{- if .Values.gateway.enabled }}
   apiVersion: gateway.networking.k8s.io/v1
   kind: Gateway
   metadata:
     name: tasklist
   spec:
     gatewayClassName: {{ .Values.gateway.className }}
     listeners:
     - name: http
       protocol: HTTP
       port: 80
       allowedRoutes:
         namespaces:
           from: Same
   ---
   apiVersion: gateway.networking.k8s.io/v1
   kind: HTTPRoute
   metadata:
     name: tasklist
   spec:
     parentRefs:
     - name: tasklist
     rules:
     - matches:
       - path:
           type: PathPrefix
           value: /api
       backendRefs:
       - name: api
         port: 8080
     - matches:
       - path:
           type: PathPrefix
           value: /
       backendRefs:
       - name: web
         port: 80
   {{- end }}
   ```

5. Add the new settings to `charts/tasklist/values.yaml`. Under `api:`, after `image:`:

   ```yaml
     # Secret with REDIS_PASSWORD, loaded with envFrom; leave empty when the API doesn't use Redis.
     redisSecret: redis-auth
   ```

   At the end of the file:

   ```yaml
   # Optional parts, off by default so the release in `tasklist` keeps using
   # the objects you created with kubectl. values-prod.yaml switches them on.
   config:
     enabled: false
     banner: "Welcome to Tasklist"
   
   postgres:
     enabled: false
     image: "postgres:18"
     storage: 1Gi
     resources:
       requests:
         cpu: 100m
         memory: 128Mi
       limits:
         memory: 512Mi
   
   autoscaling:
     enabled: false
     minReplicas: 3
     maxReplicas: 8
     cpuPercent: 60
   
   networkPolicies:
     enabled: false
   
   gateway:
     enabled: false
     className: eg
   ```

6. Create `charts/tasklist/values-prod.yaml`, which switches everything on:

   ```yaml
   api:
     image:
       tag: v3
     redisSecret: ""
   web:
     image:
       tag: v3
     nodePort: null
   config:
     enabled: true
     banner: "Tasklist (production)"
   postgres:
     enabled: true
     image: "postgres:18@sha256:REPLACE_WITH_DIGEST"
   autoscaling:
     enabled: true
   networkPolicies:
     enabled: true
   gateway:
     enabled: true
   ```

   Pin Postgres to the exact image you tested. Pull it on the Codespace and write its digest into the file:

   ```bash
   docker pull -q postgres:18
   DIGEST=$(docker inspect --format '{{index .RepoDigests 0}}' postgres:18 | cut -d@ -f2)
   echo $DIGEST
   sed -i "s/sha256:REPLACE_WITH_DIGEST/$DIGEST/" charts/tasklist/values-prod.yaml
   grep image: charts/tasklist/values-prod.yaml
   ```

   The image line now reads `postgres:18@sha256:` followed by 64 hexadecimal characters. With a digest, every node runs exactly the same image, even if someone pushes a new `18` tag. Your own images were loaded straight into kind, not pushed to a registry, so they have no registry digest; you use version tags (`v3`) that you never reuse. In a real pipeline you would push them and pin them by digest too.

7. Check the chart:

   ```bash
   helm lint charts/tasklist -f charts/tasklist/values-prod.yaml
   helm template tasklist charts/tasklist -f charts/tasklist/values-prod.yaml | grep -E "^kind:" | sort | uniq -c
   helm template tasklist charts/tasklist | grep -E "^kind:" | sort | uniq -c
   ```

   With the production values you get 2 ConfigMaps, 2 Deployments, 5 NetworkPolicies, 3 Services and one each of Gateway, HTTPRoute, HorizontalPodAutoscaler, PodDisruptionBudget and StatefulSet. With the default values, only the 2 Deployments and 2 Services: the `tasklist` release is unchanged.

## 3. Install into a fresh namespace and smoke test

8. Prepare the namespace: enforce `restricted` before anything runs in it, and create the database Secret by hand so it never lands in Git:

   ```bash
   kubectl create namespace tasklist-prod
   kubectl label ns tasklist-prod pod-security.kubernetes.io/enforce=restricted pod-security.kubernetes.io/enforce-version=latest
   kubectl -n tasklist-prod create secret generic postgres-auth \
     --from-literal=POSTGRES_PASSWORD="$(openssl rand -hex 16)"
   ```

9. Install the release and wait for it:

   ```bash
   helm install tasklist charts/tasklist -n tasklist-prod -f charts/tasklist/values-prod.yaml --wait --timeout 5m
   kubectl -n tasklist-prod get pods -o wide
   kubectl -n tasklist-prod get gateway,httproute,hpa,pdb
   ```

   `--wait` returns when the Pods are ready. The chart sets no API `replicas`, so the HPA raises the API to its minimum of three within a minute. Wait for that before you go on:

   ```bash
   kubectl -n tasklist-prod wait --for=jsonpath='{.status.readyReplicas}'=3 deployment/api --timeout=180s
   kubectl -n tasklist-prod get pods -o wide
   ```

   Three API Pods run across both zones, plus three web Pods and `postgres-0`. As in the Gateway API lab, the Gateway's `PROGRAMMED` column may stay `False` because kind has no load balancer; you reach it with a port-forward. The API starts before Postgres is ready, so its first readiness checks may fail; that is the readiness probe doing its job.

10. Create `scripts/smoke.sh`, which checks the app end to end through the Gateway:

    ```bash
    #!/usr/bin/env bash
    # Usage: scripts/smoke.sh http://localhost:8889
    set -euo pipefail
    BASE=${1:?give the base URL, for example http://localhost:8889}
    fail() { echo "FAIL: $1"; exit 1; }
    
    curl -sf -m 5 "$BASE/" | grep -qi "<html" || fail "the web page did not load"
    INFO=$(curl -sf -m 5 "$BASE/api/info") || fail "GET /api/info"
    echo "$INFO" | grep -q '"storage":"PostgresStore"' || fail "the API is not using Postgres: $INFO"
    
    TITLE="smoke test $(date -u +%H%M%S)"
    NEW=$(curl -sf -m 5 -X POST -H 'Content-Type: application/json' \
      -d "{\"title\":\"$TITLE\"}" "$BASE/api/tasks") || fail "POST /api/tasks"
    ID=$(echo "$NEW" | python3 -c 'import json,sys; print(json.load(sys.stdin)["id"])')
    curl -sf -m 5 "$BASE/api/tasks" | grep -q "$TITLE" || fail "the new task is not in the list"
    curl -sf -m 5 -X POST "$BASE/api/tasks/$ID/done" >/dev/null || fail "POST /api/tasks/$ID/done"
    
    echo "PASS: web page, API on Postgres, create, list and complete a task ($INFO)"
    ```

    Forward a local port to the Envoy proxy of the production Gateway and run it:

    ```bash
    chmod +x scripts/smoke.sh
    SVC=$(kubectl -n envoy-gateway-system get svc -o name \
      -l gateway.envoyproxy.io/owning-gateway-namespace=tasklist-prod,gateway.envoyproxy.io/owning-gateway-name=tasklist)
    kubectl -n envoy-gateway-system port-forward $SVC 8889:80 >/dev/null &
    sleep 2
    ./scripts/smoke.sh http://localhost:8889
    ```

    The script ends with `PASS:` and the API's `info`, showing `v3` and `PostgresStore`. If a step fails, it names the step, and you follow the troubleshooting method from the drill.

## 4. Roll out and roll back under load

11. Create `prod/request-loop.yaml`, a client that calls the API five times a second and prints the version that answered, or `FAIL`. It meets the `restricted` standard and carries the label the API's NetworkPolicy allows:

    ```yaml
    apiVersion: v1
    kind: Pod
    metadata:
      name: request-loop
      labels:
        tasklist.example.com/api-client: "true"
    spec:
      securityContext:
        runAsNonRoot: true
        runAsUser: 65534
        seccompProfile:
          type: RuntimeDefault
      containers:
      - name: loop
        image: busybox:1.37
        command:
        - /bin/sh
        - -c
        - |
          while true; do
            if OUT=$(wget -q -T 2 -O- http://api:8080/api/info); then
              echo "$OUT" | grep -o '"version":"[^"]*"'
            else
              echo FAIL
            fi
            sleep 0.2
          done
        securityContext:
          allowPrivilegeEscalation: false
          readOnlyRootFilesystem: true
          capabilities:
            drop: ["ALL"]
        resources:
          requests:
            cpu: 10m
            memory: 16Mi
          limits:
            memory: 32Mi
    ```

    ```bash
    kubectl -n tasklist-prod apply -f prod/request-loop.yaml
    kubectl -n tasklist-prod wait --for=condition=Ready pod/request-loop
    ```

12. Build a new version and upgrade the API to it while the loop runs:

    ```bash
    ./scripts/build.sh v4
    helm upgrade tasklist charts/tasklist -n tasklist-prod -f charts/tasklist/values-prod.yaml \
      --set api.image.tag=v4 --wait
    kubectl -n tasklist-prod logs request-loop --since=2m | sort | uniq -c
    ```

    The counts show only `"version":"v3"` and `"version":"v4"` lines, with no `FAIL`. Each new Pod received traffic only after its readiness probe passed (`maxUnavailable: 0`), and each old Pod left the endpoints during its `preStop` pause, before gunicorn stopped.

13. Roll back and check again:

    ```bash
    helm rollback tasklist 1 -n tasklist-prod --wait
    kubectl -n tasklist-prod logs request-loop --since=1m | sort | uniq -c
    helm history tasklist -n tasklist-prod
    ./scripts/smoke.sh http://localhost:8889
    ```

    Again no `FAIL`, the latest lines say `v3`, the history ends with `Rollback to 1`, and the smoke test passes.

## 5. Document it

14. Add a section to the repository's `README.md` with what a colleague needs on a bad day. For example:

    ```markdown
    ## Running Tasklist in production

    **Deploy:** create the `tasklist-prod` namespace with the `restricted` Pod Security labels and the
    `postgres-auth` Secret (see the capstone steps), then:
    `helm upgrade --install tasklist charts/tasklist -n tasklist-prod -f charts/tasklist/values-prod.yaml --wait`
    Build and load new images with `./scripts/build.sh <version>`; never reuse a version.

    **Check:** port-forward to the Gateway's Envoy Service and run `./scripts/smoke.sh http://localhost:8889`.

    **Roll back:** `helm history tasklist -n tasklist-prod`, then `helm rollback tasklist <revision> -n tasklist-prod --wait`.

    **Debug:** `kubectl get pods`, `kubectl describe pod`, events, `kubectl logs --previous`, then
    dependencies (Services and EndpointSlices, NetworkPolicies, the Gateway). `kubectl debug` for
    images without a shell, with `--profile=restricted` in this namespace.

    **Not covered yet:** database backups, alerting, TLS on the Gateway, a dedicated service account per app, image scanning.
    ```

15. Commit everything:

    ```bash
    kill %1
    kubectl -n tasklist-prod delete pod request-loop --interactive=false
    git add charts scripts prod README.md && git commit -m "Production-ready release" && git push
    ```

## Check your work

- `./scripts/smoke.sh http://localhost:8889` prints `PASS`, and every line of the checklist points to something in the chart, the namespace or the README.
- The request loop showed no `FAIL` during the upgrade to `v4` and the rollback to `v3`.
- `README.md` explains how to deploy, check, roll back and debug the app.

## Clean up

Your repository holds everything needed to rebuild the cluster and the app, so you can delete the cluster now:

```bash
kind delete cluster --name lab
```

Then stop the Codespace, or delete it from **github.com > Codespaces** (the **...** menu next to it, **Delete**). Keep the repository. To start again later, create a Codespace, run `kind create cluster --config kind/cluster.yaml`, build the images and install the release.
