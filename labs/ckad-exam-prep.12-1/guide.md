# Lab: A least-privilege service account and a hardened Pod

**Goal:** give an app exactly the API access it needs through a ServiceAccount, a Role and a RoleBinding; prove the access with `kubectl auth can-i` and from inside a Pod; turn the token off for a Pod that needs no API access; then harden the Pod's security context until it passes the restricted Pod Security Standard.

**Where and cost:** your own computer, on the kind cluster from lab 01-1. Free. About 25 minutes. The reader Pod downloads the kubectl binary from the official Kubernetes download site, so you need internet access.

**Before you start:** continue on the `ckad` kind cluster from lab 01-1. Then:

```bash
mkdir -p ~/ckad/lab12 && cd ~/ckad/lab12
k create namespace app
k config set-context --current --namespace=app
```

## Step 1: ServiceAccount, Role and RoleBinding

```bash
k create serviceaccount reader
k create role pod-reader --verb=get,list,watch --resource=pods
k create rolebinding reader-binding --role=pod-reader --serviceaccount=app:reader
k describe rolebinding reader-binding
```

The binding shows `Role: pod-reader` and one subject: `ServiceAccount reader` in namespace `app`. Note the `--serviceaccount` format: `namespace:name`.

## Step 2: Check the permissions from outside

```bash
k auth can-i list pods --as=system:serviceaccount:app:reader -n app
k auth can-i delete pods --as=system:serviceaccount:app:reader -n app
k auth can-i list pods --as=system:serviceaccount:app:reader -n default
```

The answers are `yes`, `no` and `no`. A Role only grants access in its own namespace.

## Step 3: Use the token from inside a Pod, and turn it off for another

1. The reader Pod uses an init container to download kubectl into a shared emptyDir, then the main container runs it. Save as `reader.yaml`:

   ```yaml
   apiVersion: v1
   kind: Pod
   metadata:
     name: reader
   spec:
     serviceAccountName: reader
     initContainers:
     - name: get-kubectl
       image: curlimages/curl:8.11.1
       command:
       - sh
       - -c
       - |
         ARCH=$(uname -m); [ "$ARCH" = "aarch64" ] && ARCH=arm64 || ARCH=amd64
         curl -sSL -o /tools/kubectl "https://dl.k8s.io/release/$(curl -sSL https://dl.k8s.io/release/stable.txt)/bin/linux/$ARCH/kubectl"
         chmod +x /tools/kubectl
       volumeMounts:
       - {name: tools, mountPath: /tools}
     containers:
     - name: main
       image: curlimages/curl:8.11.1
       command: ["sleep", "86400"]
       env:
       - {name: HOME, value: /tmp}
       volumeMounts:
       - {name: tools, mountPath: /tools}
       - {name: tmp, mountPath: /tmp}
     volumes:
     - {name: tools, emptyDir: {}}
     - {name: tmp, emptyDir: {}}
   ```

   ```bash
   k apply -f reader.yaml
   k wait --for=condition=Ready pod/reader --timeout=120s
   k exec reader -c main -- ls /var/run/secrets/kubernetes.io/serviceaccount
   k exec reader -c main -- /tools/kubectl get pods
   k exec reader -c main -- /tools/kubectl delete pod reader
   ```

   The token folder holds `ca.crt`, `namespace` and `token`: a short-lived, projected token that the kubelet refreshes. kubectl finds it on its own (in-cluster configuration) and lists the `reader` Pod. The delete fails with `Forbidden`, naming `system:serviceaccount:app:reader`.

2. A Pod that never calls the API should not carry a token. Save as `notoken.yaml`:

   ```yaml
   apiVersion: v1
   kind: Pod
   metadata:
     name: notoken
   spec:
     automountServiceAccountToken: false
     containers:
     - name: main
       image: busybox:1.37
       command: ["sleep", "86400"]
   ```

   ```bash
   k apply -f notoken.yaml
   k wait --for=condition=Ready pod/notoken --timeout=60s
   k exec notoken -- ls /var/run/secrets/kubernetes.io/serviceaccount
   ```

   The `ls` fails with `No such file or directory`: no token is mounted.

## Step 4: Harden the reader Pod and enforce the restricted standard

1. Turn on the restricted Pod Security Standard for the namespace:

   ```bash
   k label namespace app pod-security.kubernetes.io/enforce=restricted
   ```

   kubectl warns that existing Pods (`reader` and `notoken`) violate the new level. Enforcement only applies to Pods created from now on; running Pods are not removed.

2. Replace `reader.yaml` with a hardened version. Save as `reader-hardened.yaml`:

   ```yaml
   apiVersion: v1
   kind: Pod
   metadata:
     name: reader
   spec:
     serviceAccountName: reader
     securityContext:
       runAsNonRoot: true
       runAsUser: 1000
     initContainers:
     - name: get-kubectl
       image: curlimages/curl:8.11.1
       command:
       - sh
       - -c
       - |
         ARCH=$(uname -m); [ "$ARCH" = "aarch64" ] && ARCH=arm64 || ARCH=amd64
         curl -sSL -o /tools/kubectl "https://dl.k8s.io/release/$(curl -sSL https://dl.k8s.io/release/stable.txt)/bin/linux/$ARCH/kubectl"
         chmod +x /tools/kubectl
       securityContext:
         allowPrivilegeEscalation: false
         readOnlyRootFilesystem: true
         capabilities:
           drop: ["ALL"]
       volumeMounts:
       - {name: tools, mountPath: /tools}
     containers:
     - name: main
       image: curlimages/curl:8.11.1
       command: ["sleep", "86400"]
       env:
       - {name: HOME, value: /tmp}
       securityContext:
         allowPrivilegeEscalation: false
         readOnlyRootFilesystem: true
         capabilities:
           drop: ["ALL"]
           add: ["NET_BIND_SERVICE"]
       volumeMounts:
       - {name: tools, mountPath: /tools}
       - {name: tmp, mountPath: /tmp}
     volumes:
     - {name: tools, emptyDir: {}}
     - {name: tmp, emptyDir: {}}
   ```

   The root filesystem is read-only, so everything that must be written goes to emptyDir volumes: `/tools` for the binary and `/tmp` for kubectl's cache (that is why `HOME` is `/tmp`).

3. Recreate the Pod and read what admission rejects:

   ```bash
   k delete pod reader $now
   k apply -f reader-hardened.yaml
   ```

   The apply is refused: the Pod violates `restricted` because `seccompProfile` is not set; it must be `RuntimeDefault` or `Localhost`. Everything else already passes.

4. Fix it. In `reader-hardened.yaml`, add a `seccompProfile` to the Pod-level `securityContext` so it reads:

   ```yaml
     securityContext:
       runAsNonRoot: true
       runAsUser: 1000
       seccompProfile:
         type: RuntimeDefault
   ```

   ```bash
   k apply -f reader-hardened.yaml
   k wait --for=condition=Ready pod/reader --timeout=120s
   k exec reader -c main -- id
   k exec reader -c main -- /tools/kubectl get pods
   k exec reader -c main -- touch /test
   ```

   The Pod is created and runs. `id` shows `uid=1000`, kubectl still lists Pods, and `touch /test` fails with `Read-only file system`.

## Check your work

- `auth can-i` answered `yes` for list and `no` for delete.
- The reader Pod listed Pods with its own token.
- `notoken` has no token folder.
- The hardened `reader` Pod runs in the namespace labelled `enforce=restricted`.

## Clean up

```bash
k delete namespace app
k config set-context --current --namespace=default
```

This removes the ServiceAccount, Role, RoleBinding and both Pods. Keep the `ckad` cluster for the next lab.
