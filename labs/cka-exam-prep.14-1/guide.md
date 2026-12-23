# Lab: Timed mini mock exam (eight tasks, 60 minutes)

**Goal**

Work eight exam-style tasks against the clock, one from each part of the curriculum, using the routine from the course: right host, read the whole task, build, verify, move on. Then score yourself with the check commands and turn every miss into a lesson to rewatch.

**Where and cost**

- **Environment:** your practice cluster: the Ubuntu VMs `cp1` (control plane), `w1` and `w2` (workers) made with Multipass on your computer; run kubectl on `cp1`.
- **Time:** 60 minutes for the tasks, plus 15 minutes to score and review.
- **Cost:** free.

**Before you start**

- All three nodes are `Ready`. etcdctl and etcdutl are installed on `cp1` (etcd lab), metrics-server is running (Helm lab), the local-path StorageClass exists (storage lab) and a Gateway API controller is installed (Gateway API lab). If you removed one, reinstall it now, before the timer starts.
- Only the allowed documentation: kubernetes.io/docs, helm.sh/docs and gateway-api.sigs.k8s.io. No notes, no earlier labs.
- Create the namespaces and the output folder on `cp1`:

  ```bash
  for n in 2 3 4 5 6 7; do kubectl create namespace mock-$n; done
  sudo mkdir -p /opt/mock
  ```

- Break a node for task 8. On `w1`, run this line. It changes one kubelet setting; if you'd like to see what it does first, run it with `base64 -d` alone and read it, but you'll learn more by diagnosing it:

  ```bash
  echo 'c2VkIC1pICdzI2NsaWVudENBRmlsZTogL2V0Yy9rdWJlcm5ldGVzL3BraS9jYS5jcnQjY2xpZW50Q0FGaWxlOiAvZXRjL2t1YmVybmV0ZXMvcGtpL2NhLW9sZC5jcnQjJyAvdmFyL2xpYi9rdWJlbGV0L2NvbmZpZy55YW1sICYmIHN5c3RlbWN0bCByZXN0YXJ0IGt1YmVsZXQ=' | base64 -d | sudo bash
  ```

## The tasks

Start a 60-minute timer. Treat `cp1` as the exam's base system: run kubectl there, and for node work open a shell on that node (`multipass shell w1` from your computer, as the exam's `ssh` would), then exit back. Do quick tasks first and flag long ones. Verify each before moving on.

1. **etcd (Cluster Architecture).** Save a snapshot of the cluster's etcd to `/opt/mock/etcd.db`. etcd listens on `https://127.0.0.1:2379`; find the certificates yourself.

2. **RBAC (Cluster Architecture).** In namespace `mock-2`, create a service account `deployer`. It must be able to `get`, `list`, `create` and `update` Deployments in `mock-2`, and nothing else. Use a Role named `deploy-manager` and a RoleBinding named `deployer-binding`.

3. **Rollout (Workloads).** In `mock-3`, create a Deployment `app` with image `nginx:1.27` and 3 replicas. Update it to `nginx:1.28`. Then roll it back to the previous revision. It must end up running `nginx:1.27` with 3 ready replicas.

4. **Autoscaling (Workloads).** In `mock-4`, create a Deployment `cpu` with image `nginx:1.27` and a CPU request of `100m`. Add a HorizontalPodAutoscaler named `cpu` that keeps it between 2 and 6 replicas at 60% average CPU.

5. **NetworkPolicy (Services and Networking).** In `mock-5`, run three Pods from `nginx:1.27`: `db` with label `app=db`, `api` with label `app=api`, and `other` with label `app=other`. Create a NetworkPolicy `db-allow` so that `db` accepts traffic only from Pods labelled `app=api`, on TCP port 80. All other traffic into `db` must be blocked.

6. **Gateway API (Services and Networking).** In `mock-6`, create a Deployment `site` (`nginx:1.27`) and a ClusterIP Service `site` on port 80. Create a Gateway `mock-gw` in `mock-6` using your controller's GatewayClass, with an HTTP listener on port 80 for hostname `mock.example.test`. Create an HTTPRoute `site-route` that sends all paths for that hostname to the `site` Service.

7. **Storage.** In `mock-7`, create a PVC `data` of `500Mi`, `ReadWriteOnce`, with StorageClass `local-path`. Run a Pod `writer` (`busybox:1.36`) that mounts it at `/data` and writes the text `mock` into `/data/out.txt`, then keeps running.

8. **Troubleshooting.** Node `w1` is `NotReady`. Find out why and fix it so the fix survives a kubelet restart. Write the cause in one line to `/opt/mock/node.txt` on `cp1`.

## Score yourself

When the timer ends, stop working and run the checks on `cp1`. Each task scores 1 if every line of its check gives the expected result.

```bash
# 1: prints a table with a hash and a key count
sudo etcdutl snapshot status /opt/mock/etcd.db -w table

# 2: yes, yes, no, no
kubectl auth can-i create deployments -n mock-2 --as system:serviceaccount:mock-2:deployer
kubectl auth can-i update deployments -n mock-2 --as system:serviceaccount:mock-2:deployer
kubectl auth can-i delete deployments -n mock-2 --as system:serviceaccount:mock-2:deployer
kubectl auth can-i create deployments -n default --as system:serviceaccount:mock-2:deployer

# 3: nginx:1.27 and 3
kubectl -n mock-3 get deploy app -o jsonpath='{.spec.template.spec.containers[0].image} {.status.readyReplicas}{"\n"}'

# 4: 2 6 60
kubectl -n mock-4 get hpa cpu -o jsonpath='{.spec.minReplicas} {.spec.maxReplicas} {.spec.metrics[0].resource.target.averageUtilization}{"\n"}'

# 5: the first prints HTML, the second times out
DB=$(kubectl -n mock-5 get pod db -o jsonpath='{.status.podIP}')
kubectl -n mock-5 exec api -- curl -s -m 3 http://$DB | head -2
kubectl -n mock-5 exec other -- curl -s -m 3 http://$DB || echo blocked

# 6: True and True
kubectl -n mock-6 get gateway mock-gw -o jsonpath='{.status.conditions[?(@.type=="Programmed")].status}{"\n"}'
kubectl -n mock-6 get httproute site-route -o jsonpath='{.status.parents[0].conditions[?(@.type=="Accepted")].status}{"\n"}'

# 7: Bound and mock
kubectl -n mock-7 get pvc data -o jsonpath='{.status.phase}{"\n"}'
kubectl -n mock-7 exec writer -- cat /data/out.txt

# 8: w1 Ready, and a cause in the file
kubectl get node w1
cat /opt/mock/node.txt
```

Count your points. **6 or more out of 8** is a pass at the exam's level (66%).

## If you got stuck

Use these hints only after the timer, to understand what you missed:

- **1:** the paths are in `/etc/kubernetes/manifests/etcd.yaml`; `etcdctl snapshot save` needs `--cacert`, `--cert` and `--key`, and `sudo`.
- **2:** `kubectl create role deploy-manager --verb=get,list,create,update --resource=deployments.apps -n mock-2`, then `kubectl create rolebinding deployer-binding --role=deploy-manager --serviceaccount=mock-2:deployer -n mock-2`.
- **3:** `kubectl set image`, then `kubectl rollout undo`.
- **4:** `kubectl set resources --requests=cpu=100m`, then `kubectl autoscale --min=2 --max=6 --cpu=60%`.
- **5:** `podSelector` `app: db`, `policyTypes: [Ingress]`, one `from` with `podSelector` `app: api` and `ports` TCP 80. Remember the nginx image has `curl`.
- **6:** `kubectl get gatewayclass` gives the class name; copy the Gateway and HTTPRoute examples from gateway-api.sigs.k8s.io and set `parentRefs` to `mock-gw`.
- **7:** a PVC with `storageClassName: local-path` stays `Pending` until the Pod exists; that's normal.
- **8:** on `w1`, `systemctl status kubelet` and `journalctl -u kubelet -n 30` name the missing file; the setting is `clientCAFile` in `/var/lib/kubelet/config.yaml`, which must point to `/etc/kubernetes/pki/ca.crt`. Restart the kubelet after fixing it.

## Review

Write down every task you missed or finished late, and why: speed, a command you didn't know, the wrong namespace, no verification. Next to each, write the lesson to rewatch. Repeat this mock in a week; aim for all eight in under 45 minutes.

**Check your work**

- The check commands pass for at least 6 of the 8 tasks.
- Node `w1` is `Ready` again.

**Clean up**

```bash
for n in 2 3 4 5 6 7; do kubectl delete namespace mock-$n; done
sudo rm -rf /opt/mock
```

When you've finished the course, stop or remove the VMs from your computer:

```bash
multipass delete --purge cp1 w1 w2
```
