# Lab: Least-privilege RBAC for a user and a service account

## Goal

Give an app's service account, and a user, exactly one permission: get and list ConfigMaps in the `dev` namespace. Prove it with `kubectl auth can-i` and with a real API call from a pod, stop tokens being mounted where they are not needed, and find and remove an over-broad ClusterRoleBinding that has been planted in the cluster.

## Where and cost

- **Where**: your two-node practice cluster. Run every command on cp1 (`multipass shell cp1`).
- **Time**: about 35 minutes.
- **Cost**: free; it runs on your own computer.

## Before you start

- The cluster is running and both nodes are Ready.
- Run this once to plant the problem you will look for later. It pretends a past teammate "fixed" a permissions error the quick way:

  ```bash
  kubectl create namespace dev
  kubectl -n dev create serviceaccount app
  kubectl create clusterrolebinding ops-helper --clusterrole=cluster-admin --serviceaccount=dev:app
  ```

  Don't look at it again until the guide asks you to find it.

## Create the Role and binding

1. Save this as `rbac.yaml`. The Role allows only `get` and `list` on ConfigMaps in `dev`. The RoleBinding gives it to the `app` service account and to a user called `alice`.

   ```yaml
   apiVersion: rbac.authorization.k8s.io/v1
   kind: Role
   metadata:
     name: configmap-reader
     namespace: dev
   rules:
   - apiGroups: [""]
     resources: ["configmaps"]
     verbs: ["get", "list"]
   ---
   apiVersion: rbac.authorization.k8s.io/v1
   kind: RoleBinding
   metadata:
     name: configmap-reader
     namespace: dev
   roleRef:
     apiGroup: rbac.authorization.k8s.io
     kind: Role
     name: configmap-reader
   subjects:
   - kind: ServiceAccount
     name: app
     namespace: dev
   - kind: User
     name: alice
     apiGroup: rbac.authorization.k8s.io
   ```

2. Apply it and add a ConfigMap to read:

   ```bash
   kubectl apply -f rbac.yaml
   kubectl -n dev create configmap app-settings --from-literal=mode=test
   ```

## Check with kubectl auth can-i

3. Ask the API server what each identity may do. `--as` impersonates the identity, so you see its permissions without its credentials.

   ```bash
   SA=system:serviceaccount:dev:app
   kubectl auth can-i list configmaps -n dev --as=$SA
   kubectl auth can-i get configmaps -n dev --as=$SA
   kubectl auth can-i delete configmaps -n dev --as=$SA
   kubectl auth can-i list secrets -n dev --as=$SA
   kubectl auth can-i list configmaps -n default --as=$SA
   kubectl auth can-i list configmaps -n dev --as=alice
   kubectl auth can-i list secrets -n dev --as=alice
   ```

   This is what least privilege should look like:

   | Check | Expected |
   |---|---|
   | app: list configmaps in dev | yes |
   | app: get configmaps in dev | yes |
   | app: delete configmaps in dev | no |
   | app: list secrets in dev | no |
   | app: list configmaps in default | no |
   | alice: list configmaps in dev | yes |
   | alice: list secrets in dev | no |

   Alice's answers match. The service account answers `yes` to everything: something else grants it far more than your Role. Find out what before going on.

## Find and remove the over-broad ClusterRoleBinding

4. List every ClusterRoleBinding with its role and subjects, and filter for `cluster-admin`:

   ```bash
   kubectl get clusterrolebindings -o custom-columns='NAME:.metadata.name,ROLE:.roleRef.name,KIND:.subjects[*].kind,SUBJECT:.subjects[*].name,NS:.subjects[*].namespace' | grep -E "NAME|cluster-admin"
   ```

   You see the built-in `cluster-admin` binding for the `system:masters` group, the kubeadm binding for `kubeadm:cluster-admins`, and `ops-helper`, which binds `cluster-admin` to the ServiceAccount `app` in `dev`.

5. Look at it, then delete it:

   ```bash
   kubectl describe clusterrolebinding ops-helper
   kubectl delete clusterrolebinding ops-helper
   ```

6. Run the `can-i` checks from step 3 again. Every answer now matches the table.

## Turn off token automount where it is not needed

7. Stop the `default` service account in `dev` from mounting its token into pods:

   ```bash
   kubectl -n dev patch serviceaccount default -p '{"automountServiceAccountToken": false}'
   kubectl -n dev get serviceaccount default -o jsonpath='{.automountServiceAccountToken}'; echo
   ```

   It prints `false`.

8. Save this as `no-token.yaml`. It is a pod that never calls the API, so it also turns automount off at pod level, which wins over the service account's setting:

   ```yaml
   apiVersion: v1
   kind: Pod
   metadata:
     name: no-token
     namespace: dev
   spec:
     automountServiceAccountToken: false
     containers:
     - name: app
       image: busybox:1.36
       command: ["sleep", "3600"]
   ```

   ```bash
   kubectl apply -f no-token.yaml
   kubectl -n dev wait --for=condition=Ready pod/no-token --timeout=90s
   kubectl -n dev exec no-token -- ls /var/run/secrets/kubernetes.io/serviceaccount
   ```

   The `ls` fails with `No such file or directory`: there is no token in the pod.

## Call the API with the app's token

9. Save this as `api-client.yaml`. It runs as the `app` service account, which still mounts its token:

   ```yaml
   apiVersion: v1
   kind: Pod
   metadata:
     name: api-client
     namespace: dev
   spec:
     serviceAccountName: app
     containers:
     - name: curl
       image: curlimages/curl
       command: ["sleep", "3600"]
   ```

   ```bash
   kubectl apply -f api-client.yaml
   kubectl -n dev wait --for=condition=Ready pod/api-client --timeout=90s
   ```

10. List ConfigMaps with the pod's own token. The token, the cluster CA and the namespace are mounted under `/var/run/secrets/kubernetes.io/serviceaccount`.

    ```bash
    kubectl -n dev exec api-client -- sh -c 'D=/var/run/secrets/kubernetes.io/serviceaccount; curl -s --cacert $D/ca.crt -H "Authorization: Bearer $(cat $D/token)" https://kubernetes.default.svc/api/v1/namespaces/dev/configmaps | grep "\"name\""'
    ```

    It prints the names of the ConfigMaps in `dev`, including `app-settings` and `kube-root-ca.crt`.

11. Try Secrets with the same token:

    ```bash
    kubectl -n dev exec api-client -- sh -c 'D=/var/run/secrets/kubernetes.io/serviceaccount; curl -s --cacert $D/ca.crt -H "Authorization: Bearer $(cat $D/token)" https://kubernetes.default.svc/api/v1/namespaces/dev/secrets'
    ```

    It returns a JSON `Status` with `"code": 403` and a message that `system:serviceaccount:dev:app` cannot list resource `secrets`. Before you removed `ops-helper`, this same call would have returned every Secret in the namespace.

## Check your work

- The `can-i` answers match the table in step 3.
- `kubectl -n dev exec no-token -- ls /var/run/secrets/kubernetes.io/serviceaccount` fails: the pod has no token.
- From `api-client`, listing ConfigMaps works and listing Secrets returns 403.
- This prints nothing, so no binding grants `cluster-admin` to the app account:

  ```bash
  kubectl get clusterrolebindings,rolebindings -A -o custom-columns='ROLE:.roleRef.name,SUBJECT:.subjects[*].name' | grep cluster-admin | grep -w app
  ```

## Clean up

Delete the namespace (the Role, RoleBinding, service account and pods go with it) and your files. The planted ClusterRoleBinding is already gone; this command confirms it and prints `NotFound` if so.

```bash
kubectl delete namespace dev
kubectl get clusterrolebinding ops-helper
rm -f rbac.yaml no-token.yaml api-client.yaml
```
