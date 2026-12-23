# Lab: Explore the cluster with kubectl

**Goal:** get comfortable with kubectl: contexts and namespaces, get, describe, explain, api-resources, logs, exec and port-forward, and set up your own kubectl preferences with a kuberc file.

**Where and cost:** your `k8s-lab` Codespace and the kind cluster from the setup lab. No cost beyond Codespace time. About 20 minutes.

## Before you start

Continue in your `k8s-lab` Codespace, in `/workspaces/k8s-lab`. If you stopped the Codespace, start the cluster first:

```bash
docker start lab-control-plane lab-worker lab-worker2
kubectl wait --for=condition=Ready nodes --all --timeout=180s
```

## 1. Contexts and a namespace for the app

1. Look at the kubeconfig kind wrote and the current context:

   ```bash
   kubectl config view --minify
   kubectl config get-contexts
   ```

   The minified view shows one cluster (`kind-lab`, with a `server: https://127.0.0.1:<port>` address), one user and one context. In `get-contexts`, the `*` marks `kind-lab` as current. The `NAMESPACE` column is empty, which means `default`.

2. Create a namespace for the app and make it the default for this context:

   ```bash
   kubectl create namespace tasklist
   kubectl config set-context --current --namespace=tasklist
   kubectl config get-contexts
   ```

   The `NAMESPACE` column now shows `tasklist`. From here on, commands without `-n` work in `tasklist`.

## 2. Run and inspect a Pod

3. Run the API image as a single Pod. The image was loaded into the nodes in the setup lab, and a tagged image (not `:latest`) is pulled only if it isn't already there:

   ```bash
   kubectl run api-test --image=tasklist-api:v1 --port=8080 --labels=app=api-test
   kubectl get pods -o wide
   ```

   After a few seconds the Pod is `Running`, with a Pod IP (from `10.244.x.x`) and the worker node it landed on.

4. Look at the same Pod in three more ways:

   ```bash
   kubectl get pod api-test -o yaml | head -40
   kubectl get pod api-test -o jsonpath='{.status.podIP}{"\n"}'
   kubectl describe pod api-test
   ```

   The YAML shows the `spec` you asked for plus fields Kubernetes filled in (`imagePullPolicy: IfNotPresent`, `restartPolicy: Always`, `dnsPolicy`) and a `status` block. `jsonpath` prints just the IP. At the bottom of `describe`, the **Events** list `Scheduled`, `Pulled` (`already present on machine`), `Created` and `Started`.

5. List recent events for the namespace another way:

   ```bash
   kubectl events
   ```

## 3. Find fields and resource types

6. Find the field that sets the image pull policy, without leaving the terminal:

   ```bash
   kubectl explain pod.spec.containers.imagePullPolicy
   kubectl explain deployment.spec.strategy --recursive | head -20
   ```

   `explain` prints the field's type and description from the API server's schema, including the allowed values `Always`, `IfNotPresent` and `Never`.

7. List resource types with their short names, API group and scope:

   ```bash
   kubectl api-resources | head -20
   kubectl api-resources --namespaced=false | head -15
   ```

   Find the short names for pods (`po`), services (`svc`), deployments (`deploy`), configmaps (`cm`) and namespaces (`ns`). The second command lists cluster-scoped kinds such as `nodes`, `namespaces`, `persistentvolumes` and `storageclasses`. Write the five short names in a notes file: `mkdir -p notes` and then edit `notes/kubectl.md` in the editor.

## 4. Logs, exec and port-forward

8. Read the Pod's logs, then send it a request from inside the Pod and read them again:

   ```bash
   kubectl logs api-test
   kubectl exec api-test -- python -c "import urllib.request;print(urllib.request.urlopen('http://localhost:8080/api/info').read().decode())"
   kubectl logs api-test --tail=3
   ```

   The first log lines are gunicorn's start-up messages. The `exec` prints the API's `info` JSON, with `pod` equal to `api-test`: the container's hostname is the Pod name. The last log line is the access log entry for that request.

9. Open a shell in the container and look around, then leave with `exit`:

   ```bash
   kubectl exec -it api-test -- sh
   id
   hostname
   cat /etc/resolv.conf
   exit
   ```

   You are user `10001`, the hostname is `api-test`, and `resolv.conf` points at the cluster DNS with search domains starting `tasklist.svc.cluster.local`.

10. Reach the Pod from the Codespace with a port-forward. In this terminal run:

    ```bash
    kubectl port-forward pod/api-test 9090:8080
    ```

    It prints `Forwarding from 127.0.0.1:9090 -> 8080`. Open a second terminal (**Terminal > New Terminal**) and run:

    ```bash
    curl -s localhost:9090/api/info; echo
    ```

    You get the same JSON. Stop the port-forward with **Ctrl+C** in the first terminal.

## 5. Your own kubectl preferences

11. Create a kuberc file with an alias and a default. kuberc holds personal preferences only, never cluster details or credentials, so scripts that don't read it are unaffected:

    ```bash
    mkdir -p ~/.kube
    cat > ~/.kube/kuberc <<'EOF'
    apiVersion: kubectl.config.k8s.io/v1
    kind: Preference
    aliases:
    - name: getw
      command: get
      options:
      - name: output
        default: wide
    defaults:
    - command: delete
      options:
      - name: interactive
        default: "true"
    EOF
    ```

12. Try them:

    ```bash
    kubectl getw pods
    kubectl delete pod api-test
    ```

    `getw` prints the wide output. `delete` now asks for confirmation; answer `y`. The Pod is deleted and, because it was a bare Pod, nothing replaces it: `kubectl get pods` shows `No resources found in tasklist namespace.`

13. Commit your notes:

    ```bash
    git add notes && git commit -m "kubectl notes" && git push
    ```

## Check your work

- `kubectl config get-contexts` shows `kind-lab` with namespace `tasklist`.
- You inspected a Pod with get, describe, explain and events, read its logs, ran a command in it and reached it through a port-forward.
- `kubectl getw pods` works, and `kubectl delete` asks before deleting.

## Clean up

The test Pod is already deleted. Keep the `tasklist` namespace, your kuberc and the cluster for the next lab. Stop the Codespace when you take a break; the cluster comes back with `docker start`, as in the setup lab, or recreate it from `kind/cluster.yaml`.
