# Lab: Give a service account least-privilege RBAC and enforce Pod Security Admission

**Goal:** give a workload identity only the permissions it needs with a Role and a RoleBinding, look at the short-lived token Kubernetes mounts into its Pod, and see Pod Security Admission reject a privileged Pod.

**Where and cost:** your Codespace and the `kcna` kind cluster, namespace `kcna`. No cost beyond Codespace time. About 20 minutes.

## Before you start

Continue in the `kcna-lab` folder; the cluster is running and your context's namespace is `kcna`. If you stopped the Codespace, run `docker start kcna-control-plane kcna-worker kcna-worker2` first and wait until `kubectl get nodes` shows three `Ready` nodes.

## 1. A service account with no rights

1. Create the service account and ask the API what it may do:

   ```bash
   kubectl create serviceaccount reader
   kubectl auth can-i list pods --as=system:serviceaccount:kcna:reader
   ```

   The answer is `no`. A new service account is authenticated but authorized for almost nothing. `--as` lets you, as the cluster admin, ask the authorizer on its behalf.

## 2. A Role and a RoleBinding

2. Allow reading Pods in this namespace only:

   ```bash
   kubectl create role pod-reader --verb=get,list,watch --resource=pods
   kubectl create rolebinding reader-pods --role=pod-reader --serviceaccount=kcna:reader
   kubectl get role pod-reader -o yaml | grep -A8 rules
   ```

   The Role lists one rule: API group `""` (the core group), resource `pods`, verbs `get`, `list` and `watch`.
3. Check again, including what must stay forbidden:

   ```bash
   for check in "list pods" "get pods" "delete pods" "get secrets" "list pods -n kube-system"; do
     printf '%-28s %s\n' "$check" "$(kubectl auth can-i $check --as=system:serviceaccount:kcna:reader)"
   done
   ```

   Only `list pods` and `get pods` answer `yes`. Deleting Pods, reading Secrets and listing Pods in another namespace answer `no`: a Role and RoleBinding apply in one namespace. For the same rights across all namespaces you would use a ClusterRole and a ClusterRoleBinding, which is rarely what a workload needs.

## 3. The token in the Pod

4. Run a Pod as `reader` and look at what is mounted:

   ```bash
   cat > reader-pod.yaml <<'YAML'
   apiVersion: v1
   kind: Pod
   metadata:
     name: reader-pod
   spec:
     serviceAccountName: reader
     containers:
       - name: app
         image: busybox:1.37
         command: ["sh", "-c", "sleep 3600"]
   YAML
   kubectl apply -f reader-pod.yaml
   kubectl wait --for=condition=Ready pod/reader-pod --timeout=60s
   kubectl exec reader-pod -- ls /var/run/secrets/kubernetes.io/serviceaccount
   kubectl get pod reader-pod -o jsonpath='{.spec.volumes[0].projected.sources[0].serviceAccountToken}{"\n"}'
   ```

   The folder holds `ca.crt`, `namespace` and `token`. The volume is a projected service account token with an `expirationSeconds` value: the kubelet requests a token bound to this Pod and refreshes it before it expires. No long-lived token Secret is created.
5. Ask for a short-lived token yourself:

   ```bash
   kubectl create token reader --duration=10m | cut -c1-40; echo
   ```

   It prints the start of a signed JSON Web Token. Tools outside the cluster can use such a token, and it stops working after ten minutes.

## 4. Pod Security Admission

6. Create a namespace that enforces the restricted standard:

   ```bash
   kubectl create namespace psa-demo
   kubectl label namespace psa-demo pod-security.kubernetes.io/enforce=restricted
   ```

7. Try a privileged Pod there:

   ```bash
   cat > priv-pod.yaml <<'YAML'
   apiVersion: v1
   kind: Pod
   metadata:
     name: priv
     namespace: psa-demo
   spec:
     containers:
       - name: app
         image: busybox:1.37
         command: ["sh", "-c", "sleep 3600"]
         securityContext:
           privileged: true
   YAML
   kubectl apply -f priv-pod.yaml
   ```

   The API server refuses it: `pods "priv" is forbidden: violates PodSecurity "restricted:latest"`, followed by the reasons, such as `privileged`, `allowPrivilegeEscalation != false`, `unrestricted capabilities`, `runAsNonRoot != true` and `seccompProfile`. Admission control runs after authentication and authorization, so even a cluster admin is refused.
8. Create a Pod that meets the standard:

   ```bash
   cat > safe-pod.yaml <<'YAML'
   apiVersion: v1
   kind: Pod
   metadata:
     name: safe
     namespace: psa-demo
   spec:
     securityContext:
       runAsNonRoot: true
       runAsUser: 1000
       seccompProfile:
         type: RuntimeDefault
     containers:
       - name: app
         image: busybox:1.37
         command: ["sh", "-c", "sleep 3600"]
         securityContext:
           allowPrivilegeEscalation: false
           capabilities:
             drop: ["ALL"]
   YAML
   kubectl apply -f safe-pod.yaml
   kubectl wait --for=condition=Ready pod/safe -n psa-demo --timeout=60s
   kubectl get pod safe -n psa-demo
   ```

   This one is created and reaches `Running`.

## Check your work

- `kubectl auth can-i` shows `reader` can list and get Pods in `kcna`, but cannot read Secrets or delete Pods.
- The `psa-demo` namespace rejected `priv` and accepted `safe`.

## Clean up

```bash
kubectl delete namespace psa-demo
kubectl delete pod reader-pod
kubectl delete rolebinding reader-pods
kubectl delete role pod-reader
kubectl delete serviceaccount reader
```

Deleting the namespace also deletes the `safe` Pod in it. Deleting a busybox Pod takes about 30 seconds: its shell ignores the stop signal, so Kubernetes waits out the grace period. Keep `web` and the cluster for the next lab. Stop the Codespace when you take a break; the kind node containers come back with `docker start kcna-control-plane kcna-worker kcna-worker2`.
