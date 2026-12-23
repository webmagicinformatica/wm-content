# Service accounts with care: default accounts, token automount and bound tokens

An attacker exploits a bug in a small web app and gets a shell in its container. They run one command, `cat /var/run/secrets/kubernetes.io/serviceaccount/token`, and now hold a credential for the Kubernetes API. The app never calls the API. It never needed that token. Service accounts are where many cluster compromises start, and most of the fix is turning things off.

## What it is and why it matters

A **service account** is an identity for processes running in pods. Every namespace gets one called `default`, and every pod that doesn't name another one runs as `default`. By default, the kubelet also **mounts a token** for that account into each container at `/var/run/secrets/kubernetes.io/serviceaccount/`, next to the cluster's CA certificate and the namespace name.

Anything that can read that file can call the API as the service account. If the account has broad permissions, or someone later binds a role to `default` "just to make something work", every pod in the namespace gets those permissions.

## Turning automount off

Set `automountServiceAccountToken: false` on the service account, on the pod, or both:

```yaml
apiVersion: v1
kind: ServiceAccount
metadata:
  name: default
  namespace: shop
automountServiceAccountToken: false
---
apiVersion: v1
kind: Pod
metadata:
  name: web
  namespace: shop
spec:
  automountServiceAccountToken: false
  containers:
  - name: web
    image: nginx
```

**The pod's setting wins** when both are set. Pods that need a token can set `automountServiceAccountToken: true` even when their account defaults to false. Remember that a pod's `spec` can't be changed after creation: change the Deployment template, or delete and recreate a bare pod.

## Bound tokens

Since Kubernetes v1.22, the mounted token is a **bound service account token**, delivered through a projected volume:

- **Short-lived**: the kubelet requests a token valid for about an hour and refreshes the file before then. For compatibility, the API server by default extends the token's real validity (up to a year) and logs any use after the first hour.
- **Audience-bound**: it is only valid for the audience it was issued for, the API server by default.
- **Bound to the pod**: when the pod is deleted, the token stops being valid.

Long-lived tokens stored in Secrets are **no longer created automatically**. If a tool outside the cluster needs a token, prefer a short-lived one:

```bash
kubectl create token deployer -n ci --duration=10m
```

Only create a Secret of type `kubernetes.io/service-account-token` when something truly can't refresh its token, and treat it like a password that never expires until the Secret is deleted.

## Old Secret tokens versus bound tokens

| | Secret-based token (old) | Bound token (current) |
|---|---|---|
| Lifetime | Never expires until the Secret is deleted | Expires, refreshed by the kubelet |
| Audience | Any | The audience it was issued for |
| Tied to | Nothing | One pod (and its node) |
| Created | By hand only, since v1.24 | Automatically for each pod, or with `kubectl create token` |

Clusters upgraded from older versions may still hold old token Secrets. List them with `kubectl get secrets -A --field-selector type=kubernetes.io/service-account-token` and delete the ones nothing uses; the API server also marks unused legacy tokens and can clean them up.

## Finding pods that still get tokens

To see which running pods have a token mounted, look for the projected volume named `kube-api-access-*` in their specs:

```bash
kubectl get pods -A -o jsonpath='{range .items[*]}{.metadata.namespace}{"\t"}{.metadata.name}{"\t"}{.spec.volumes[*].name}{"\n"}{end}' | grep kube-api-access
```

Each pod in that list can call the API as its service account. For each one, ask whether the app really calls the API; if not, turn automount off in its template.

## A dedicated, minimal account per app

For apps that do call the API:

1. Create a service account per app: `kubectl create serviceaccount orders -n shop`.
2. Create a Role with only the verbs and resources it uses, and bind it to that account.
3. Set `serviceAccountName: orders` in the pod template.
4. Never bind roles to `default`.

## A worked example: testing from inside a pod

```bash
kubectl exec -n shop deploy/orders -- sh -c '
  TOKEN=$(cat /var/run/secrets/kubernetes.io/serviceaccount/token)
  CA=/var/run/secrets/kubernetes.io/serviceaccount/ca.crt
  curl -s --cacert $CA -H "Authorization: Bearer $TOKEN" \
    https://kubernetes.default.svc/api/v1/namespaces/shop/configmaps | head -5
  curl -s -o /dev/null -w "%{http_code}\n" --cacert $CA -H "Authorization: Bearer $TOKEN" \
    https://kubernetes.default.svc/api/v1/namespaces/shop/secrets'
```

The first call lists ConfigMaps (allowed); the second prints `403` (forbidden). For a pod with automount off, `ls /var/run/secrets/kubernetes.io/serviceaccount` fails because the directory doesn't exist.

## Try it

1. Create a namespace `sa-test` and run `kubectl run probe --image=busybox -n sa-test -- sleep 3600`.
2. Run `kubectl exec -n sa-test probe -- ls /var/run/secrets/kubernetes.io/serviceaccount` and see the token.
3. Patch the `default` service account with `automountServiceAccountToken: false`, delete the pod, run it again and repeat the `ls`: the directory is gone.
4. Run `kubectl create token default -n sa-test --duration=10m` and paste the token into a JWT decoder you trust offline (or `cut -d. -f2 | base64 -d`) to see its expiry and audience.
5. Clean up: `kubectl delete namespace sa-test`.

## Exam tips

- "Disable the default service account token" usually means `automountServiceAccountToken: false` on the `default` ServiceAccount, and sometimes on pods too.
- The pod-level setting overrides the service account's.
- Changing a pod's service account or automount needs a new pod: edit the Deployment, or delete and recreate.
- Use `kubectl auth can-i ... --as=system:serviceaccount:<ns>:<name>` to check the account's permissions.

## Key terms

- **Service account**: an identity for workloads in a namespace.
- **Token automount**: the kubelet mounting the account's token into containers.
- **Bound service account token**: a short-lived, audience-bound token tied to one pod.
- **TokenRequest**: the API behind `kubectl create token` and projected tokens.
