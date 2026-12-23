# Lab: Package the app with Helm and Kustomize

**Goal:** install, upgrade and roll back a third-party chart from an OCI registry, turn the Tasklist API and web front end into your own Helm chart and run the app from it, then build Kustomize `dev` and `prod` overlays for the API from one base.

**Where and cost:** your `k8s-lab` Codespace and kind cluster. No cost beyond Codespace time. About 35 minutes.

## Before you start

Continue from the previous lab: the app runs in `tasklist`, which enforces the `restricted` Pod Security Standard. If you stopped the Codespace, start the cluster with `docker start lab-control-plane lab-worker lab-worker2`. Check Helm with `helm version`: it shows `v4.3.3`, installed by the setup script.

## 1. A third-party chart from an OCI registry

1. podinfo is a small demo web app whose chart is published to the GitHub Container Registry. Look at the chart and its default values, pinned to version `7.1.0`:

   ```bash
   helm show chart oci://ghcr.io/stefanprodan/charts/podinfo --version 7.1.0
   helm show values oci://ghcr.io/stefanprodan/charts/podinfo --version 7.1.0 | head -40
   ```

2. Create `helm/podinfo-values.yaml` with the values you want to change:

   ```yaml
   replicaCount: 2
   ui:
     message: "Hello from Helm"
   resources:
     requests:
       cpu: 10m
       memory: 32Mi
     limits:
       memory: 64Mi
   ```

   Install it as a release named `podinfo` in a new namespace, `demo`:

   ```bash
   helm install podinfo oci://ghcr.io/stefanprodan/charts/podinfo --version 7.1.0 \
     -n demo --create-namespace -f helm/podinfo-values.yaml
   kubectl -n demo rollout status deployment/podinfo
   kubectl -n demo port-forward svc/podinfo 9898:9898 >/dev/null &
   sleep 2; curl -s localhost:9898 | grep message
   ```

   The response contains `"message": "Hello from Helm"`.

3. Upgrade with a change, look at the history and roll back:

   ```bash
   helm upgrade podinfo oci://ghcr.io/stefanprodan/charts/podinfo --version 7.1.0 \
     -n demo -f helm/podinfo-values.yaml --set ui.message="Upgraded"
   kubectl -n demo rollout status deployment/podinfo
   helm history podinfo -n demo
   helm rollback podinfo 1 -n demo
   helm history podinfo -n demo
   ```

   The history shows revision 1 (`Install complete`), 2 (`Upgrade complete`) and, after the rollback, 3 (`Rollback to 1`). A rollback is a new revision with the old values, not a deletion of history. `helm get values podinfo -n demo` shows the values the current revision uses. Stop the port-forward with `kill %1`.

## 2. Your own chart for Tasklist

4. Create a chart skeleton and remove the example templates:

   ```bash
   mkdir -p charts && helm create charts/tasklist
   rm -r charts/tasklist/templates/* charts/tasklist/charts
   ```

5. Replace `charts/tasklist/Chart.yaml` and `charts/tasklist/values.yaml`:

   ```yaml
   apiVersion: v2
   name: tasklist
   description: The Tasklist web front end and API
   type: application
   version: 0.1.0
   appVersion: "v2"
   ```

   ```yaml
   api:
     image:
       repository: tasklist-api
       tag: v2
     resources:
       requests:
         cpu: 100m
         memory: 128Mi
       limits:
         cpu: 500m
         memory: 256Mi
   
   web:
     image:
       repository: tasklist-web
       tag: v1
     replicas: 3
     nodePort: 30080
     resources:
       requests:
         cpu: 50m
         memory: 32Mi
       limits:
         memory: 64Mi
   ```

6. Copy the app's manifests into the chart as templates:

   ```bash
   cat k8s/api/deployment.yaml > charts/tasklist/templates/api.yaml
   echo "---" >> charts/tasklist/templates/api.yaml
   cat k8s/api/service.yaml >> charts/tasklist/templates/api.yaml
   cp k8s/web/web.yaml charts/tasklist/templates/web.yaml
   ```

   Now edit them to read the values. In `templates/api.yaml`:

   - Replace the image line with `image: "{{ .Values.api.image.repository }}:{{ .Values.api.image.tag }}"`.
   - Replace both `app.kubernetes.io/version: v2` lines with `app.kubernetes.io/version: {{ .Values.api.image.tag | quote }}`.
   - Replace `app.kubernetes.io/managed-by: kubectl` with `app.kubernetes.io/managed-by: {{ .Release.Service }}`, and delete the `kubernetes.io/change-cause` annotation line: Helm keeps the history now.
   - Replace the whole `resources:` block of the container with:

     ```yaml
             resources:
               {{- toYaml .Values.api.resources | nindent 10 }}
     ```

   In `templates/web.yaml`, do the same for the image (`.Values.web.image`) and resources (`.Values.web.resources`), and replace `replicas: 3` with `replicas: {{ .Values.web.replicas }}` and `nodePort: 30080` with `nodePort: {{ .Values.web.nodePort }}`. The API template keeps no `replicas`, because its HPA sets the count.

   Add `charts/tasklist/templates/NOTES.txt`, which Helm prints after each install or upgrade:

   ```text
   Tasklist API {{ .Values.api.image.tag }} and web {{ .Values.web.image.tag }} are installed in {{ .Release.Namespace }}.
   Open http://localhost:{{ .Values.web.nodePort }} in the Codespace.
   ```

7. Lint the chart and render it without installing:

   ```bash
   helm lint charts/tasklist
   helm template tasklist charts/tasklist | grep -E "image:|replicas:|nodePort:"
   ```

   `helm lint` ends with `1 chart(s) linted, 0 chart(s) failed` (an `[INFO]` line about an icon is fine). The rendered output shows `tasklist-api:v2`, `tasklist-web:v1`, `replicas: 3` and `nodePort: 30080`. If a template has a mistake, `helm template` prints the file and line.

## 3. Run the app from your release

8. Helm doesn't take over objects that `kubectl apply` created: an install would stop with `invalid ownership metadata`. Delete the API and web objects (a short outage for the front end) and let the release create them. ConfigMaps, Secrets, Postgres, Redis, the HPA, the PDB and the NetworkPolicies stay as they are:

   ```bash
   kubectl delete -f k8s/api/deployment.yaml -f k8s/api/service.yaml -f k8s/web/web.yaml --interactive=false
   helm install tasklist charts/tasklist -n tasklist
   kubectl rollout status deployment/api
   kubectl rollout status deployment/web
   curl -s localhost:30080/api/info; echo
   ```

   The install prints your NOTES, and `info` shows `"version":"v2"` and `PostgresStore`. The new API Deployment starts with one replica, and the HPA scales it back to three within a minute. Your tasks are still there, because they live in Postgres.

9. Build a new image tag and upgrade the release to it:

   ```bash
   ./scripts/build.sh v3
   helm upgrade tasklist charts/tasklist -n tasklist --set api.image.tag=v3
   kubectl rollout status deployment/api
   curl -s localhost:30080/api/info; echo
   ```

   `info` shows `"version":"v3"`.

10. Roll back and read the history:

    ```bash
    helm rollback tasklist 1 -n tasklist
    kubectl rollout status deployment/api
    curl -s localhost:30080/api/info; echo
    helm history tasklist -n tasklist
    ```

    `info` is back on `v2`, and the history shows `Install complete`, `Upgrade complete` and `Rollback to 1`.

11. The chart is now the source of truth for these objects. Remove the old files so nobody applies them by mistake:

    ```bash
    git rm -q k8s/api/deployment.yaml k8s/api/service.yaml k8s/web/web.yaml
    ```

## 4. Kustomize overlays

12. Separately from Helm, build a Kustomize base for the API with two overlays. Create these files.

    `kustomize/base/deployment.yaml`, a simpler API that stores tasks in memory:

    ```yaml
    apiVersion: apps/v1
    kind: Deployment
    metadata:
      name: api
    spec:
      replicas: 1
      selector:
        matchLabels:
          app.kubernetes.io/name: api
      template:
        metadata:
          labels:
            app.kubernetes.io/name: api
        spec:
          securityContext:
            runAsNonRoot: true
            seccompProfile:
              type: RuntimeDefault
          containers:
          - name: api
            image: tasklist-api:v2
            ports:
            - name: http
              containerPort: 8080
            envFrom:
            - configMapRef:
                name: api-env
            readinessProbe:
              httpGet:
                path: /readyz
                port: http
              periodSeconds: 5
            securityContext:
              allowPrivilegeEscalation: false
              readOnlyRootFilesystem: true
              capabilities:
                drop: ["ALL"]
            volumeMounts:
            - name: tmp
              mountPath: /tmp
            resources:
              requests:
                cpu: 100m
                memory: 128Mi
              limits:
                memory: 256Mi
          volumes:
          - name: tmp
            emptyDir: {}
    ```

    `kustomize/base/service.yaml`:

    ```yaml
    apiVersion: v1
    kind: Service
    metadata:
      name: api
    spec:
      selector:
        app.kubernetes.io/name: api
      ports:
      - name: http
        port: 8080
        targetPort: http
    ```

    `kustomize/base/kustomization.yaml`. The `configMapGenerator` creates `api-env` with a hash suffix in its name and updates the reference in the Deployment, so a config change rolls out new Pods:

    ```yaml
    apiVersion: kustomize.config.k8s.io/v1beta1
    kind: Kustomization
    resources:
    - deployment.yaml
    - service.yaml
    labels:
    - pairs:
        app.kubernetes.io/part-of: tasklist
    configMapGenerator:
    - name: api-env
      literals:
      - TASKLIST_BANNER=Tasklist
    ```

    `kustomize/overlays/dev/kustomization.yaml`:

    ```yaml
    apiVersion: kustomize.config.k8s.io/v1beta1
    kind: Kustomization
    namespace: tasklist-dev
    resources:
    - ../../base
    images:
    - name: tasklist-api
      newTag: v3
    configMapGenerator:
    - name: api-env
      behavior: merge
      literals:
      - TASKLIST_BANNER=Tasklist (dev)
    ```

    `kustomize/overlays/prod/kustomization.yaml` and its patch, `kustomize/overlays/prod/resources.yaml`:

    ```yaml
    apiVersion: kustomize.config.k8s.io/v1beta1
    kind: Kustomization
    namespace: tasklist-prod
    resources:
    - ../../base
    images:
    - name: tasklist-api
      newTag: v2
    replicas:
    - name: api
      count: 3
    patches:
    - path: resources.yaml
    ```

    ```yaml
    apiVersion: apps/v1
    kind: Deployment
    metadata:
      name: api
    spec:
      template:
        spec:
          containers:
          - name: api
            resources:
              requests:
                cpu: 250m
                memory: 256Mi
              limits:
                memory: 512Mi
    ```

13. Preview both overlays and compare them:

    ```bash
    kubectl kustomize kustomize/overlays/dev > /tmp/dev.yaml
    kubectl kustomize kustomize/overlays/prod > /tmp/prod.yaml
    diff /tmp/dev.yaml /tmp/prod.yaml
    ```

    The differences are the namespace, the banner, the ConfigMap's hash suffix, the image tag (`v3` or `v2`), the replica count (1 or 3) and the resources. Everything else comes from the one base.

14. Apply the dev overlay to a new namespace and check it:

    ```bash
    kubectl create namespace tasklist-dev
    kubectl apply -k kustomize/overlays/dev
    kubectl -n tasklist-dev rollout status deployment/api
    kubectl -n tasklist-dev get configmap,deployment,pods
    ```

    The ConfigMap is named `api-env-` plus a hash, and one API Pod runs the `v3` image.

15. Commit the chart and the overlays:

    ```bash
    git add charts kustomize helm && git commit -m "Helm chart and Kustomize overlays" && git push
    ```

## Check your work

- `helm history tasklist -n tasklist` shows an install, an upgrade and a rollback, and `curl -s localhost:30080/api/info` answers from the release.
- `kubectl kustomize` renders different `dev` and `prod` manifests from one base.

## Clean up

Uninstall the podinfo release and delete the `demo` and dev namespaces. Keep the `tasklist` release, the chart and the overlays in the repository:

```bash
helm uninstall podinfo -n demo
kubectl delete namespace demo tasklist-dev --interactive=false
```

From now on, change the API and the web front end through the chart (`helm upgrade tasklist charts/tasklist -n tasklist`). Stop the Codespace when you take a break; the cluster comes back with `docker start lab-control-plane lab-worker lab-worker2`, or you can recreate it from `kind/cluster.yaml`.
