# Lab: Quotas, an autoscaler and scheduling rules

**Goal**

Put limits on a team's namespace with a LimitRange and a ResourceQuota, then watch a HorizontalPodAutoscaler scale an application under load. Finish with the scheduling rules the exam asks about: node affinity, a topology spread constraint, and a taint with a matching toleration.

**Where and cost**

- **Environment:** your practice cluster: the Ubuntu VMs `cp1` (control plane), `w1` and `w2` (workers) made with Multipass on your computer; run kubectl on `cp1`.
- **Time:** about 35 minutes.
- **Cost:** free.

**Before you start**

- All three nodes are `Ready`.
- metrics-server is installed (Helm lab) and `kubectl top nodes` prints usage. The autoscaler needs it.
- Work in a folder on `cp1`: `mkdir -p ~/lab08 && cd ~/lab08`.

## Limit the team-a namespace

1. Create the namespace and a LimitRange with default requests and limits for every container:

   ```bash
   kubectl create namespace team-a
   cat <<'EOF' | kubectl apply -f -
   apiVersion: v1
   kind: LimitRange
   metadata:
     name: defaults
     namespace: team-a
   spec:
     limits:
     - type: Container
       defaultRequest:
         cpu: 100m
         memory: 128Mi
       default:
         cpu: 250m
         memory: 256Mi
   EOF
   ```

2. Add a quota for the whole namespace:

   ```bash
   kubectl -n team-a create quota team-a-quota \
     --hard=requests.cpu=2,requests.memory=2Gi,pods=10
   kubectl -n team-a describe quota team-a-quota
   ```

   The table shows each resource with Used `0` and the Hard limit.

3. See the defaults applied to a Pod that sets nothing:

   ```bash
   kubectl -n team-a run probe --image=busybox:1.36 -- sleep 3600
   kubectl -n team-a get pod probe -o jsonpath='{.spec.containers[0].resources}{"\n"}'
   kubectl -n team-a describe quota team-a-quota
   kubectl -n team-a delete pod probe
   ```

   The Pod got `requests` of `100m` and `128Mi` and `limits` of `250m` and `256Mi`, and the quota's Used column counted them.

## Scale an application with an HPA

1. Deploy a small application with a CPU request of 200m. It sits idle until you give it work; `busybox` runs on both Intel and Arm computers:

   ```bash
   kubectl -n team-a create deployment cpu-app --image=busybox:1.36 -- sleep 1d
   kubectl -n team-a set resources deployment cpu-app --requests=cpu=200m
   kubectl -n team-a rollout status deployment cpu-app
   ```

   The LimitRange gives the container its default CPU limit of `250m`.

2. Create an autoscaler for 50% CPU, between 1 and 5 replicas:

   ```bash
   kubectl -n team-a autoscale deployment cpu-app --cpu=50% --min=1 --max=5
   kubectl -n team-a get hpa cpu-app -o yaml | head -20
   ```

   The object is `autoscaling/v2`. After a minute, `kubectl -n team-a get hpa` shows TARGETS like `cpu: 0%/50%`. If it shows `<unknown>`, wait: metrics arrive every 15 seconds or so. (Older kubectl versions used `--cpu-percent=50`, which still works but is deprecated.)

3. In a second terminal on `cp1`, make one Pod busy with a loop that uses all the CPU it's allowed, for five minutes:

   ```bash
   kubectl -n team-a exec deploy/cpu-app -- timeout 300 sh -c 'while :; do :; done'
   ```

   It prints nothing while it runs. Leave it running.

4. Back in the first terminal, watch:

   ```bash
   kubectl -n team-a top pods
   kubectl -n team-a get hpa cpu-app -w
   ```

   `top` shows one Pod near `250m`, its limit. That's 125% of its 200m request, so within a minute or two TARGETS rises well above 50% and REPLICAS climbs to about `3`: the HPA adds Pods until the average across them is close to the target. The new Pods are idle, because only one Pod is running the loop. Press Ctrl+C.

5. Stop the load with Ctrl+C in the second terminal (or let the five minutes run out). The HPA scales back down after its five-minute stabilization window; you don't need to wait.

## Node affinity: only on SSD nodes

1. Label `w1` and create a Deployment that requires the label:

   ```bash
   kubectl label node w1 disktype=ssd
   kubectl create deployment ssd-app --image=nginx:1.27 --replicas=2 \
     --dry-run=client -o yaml > ssd-app.yaml
   ```

2. Add this under `spec.template.spec` in `ssd-app.yaml` (same level as `containers`):

   ```yaml
         affinity:
           nodeAffinity:
             requiredDuringSchedulingIgnoredDuringExecution:
               nodeSelectorTerms:
               - matchExpressions:
                 - key: disktype
                   operator: In
                   values: ["ssd"]
   ```

3. Apply and check:

   ```bash
   kubectl apply -f ssd-app.yaml
   kubectl get pods -l app=ssd-app -o wide
   ```

   Both Pods run on `w1`.

## Spread Pods evenly across nodes

1. Create a 4-replica Deployment with a topology spread constraint:

   ```bash
   cat <<'EOF' | kubectl apply -f -
   apiVersion: apps/v1
   kind: Deployment
   metadata:
     name: spread
   spec:
     replicas: 4
     selector:
       matchLabels:
         app: spread
     template:
       metadata:
         labels:
           app: spread
       spec:
         topologySpreadConstraints:
         - maxSkew: 1
           topologyKey: kubernetes.io/hostname
           whenUnsatisfiable: DoNotSchedule
           nodeTaintsPolicy: Honor
           labelSelector:
             matchLabels:
               app: spread
         containers:
         - name: web
           image: nginx:1.27
   EOF
   kubectl get pods -l app=spread -o wide
   ```

   Two Pods run on `w1` and two on `w2`.

2. Why `nodeTaintsPolicy: Honor`? By default, a spread constraint counts every node, tainted or not. `cp1` carries the control plane taint, so it would count as a node with zero Pods, and the skew between `cp1` and the workers would stop Pods from scheduling. `Honor` leaves out nodes the Pod doesn't tolerate.

## A taint and a toleration

1. Reserve `w2` for batch work:

   ```bash
   kubectl taint node w2 dedicated=batch:NoSchedule
   ```

   Existing Pods stay: `NoSchedule` only affects new Pods.

2. Run a Pod that tolerates the taint and asks for `w2`:

   ```bash
   cat <<'EOF' | kubectl apply -f -
   apiVersion: v1
   kind: Pod
   metadata:
     name: batch-job
   spec:
     nodeSelector:
       kubernetes.io/hostname: w2
     tolerations:
     - key: dedicated
       operator: Equal
       value: batch
       effect: NoSchedule
     containers:
     - name: job
       image: busybox:1.36
       args: ["sleep", "3600"]
   EOF
   kubectl get pod batch-job -o wide
   ```

   It runs on `w2`. A toleration only *allows* a node; the `nodeSelector` is what sends it there.

3. Prove the taint works: run a Pod with the same `nodeSelector` but no toleration.

   ```bash
   kubectl run no-toleration --image=busybox:1.36 \
     --overrides='{"spec":{"nodeSelector":{"kubernetes.io/hostname":"w2"}}}' -- sleep 3600
   kubectl describe pod no-toleration | tail -3
   ```

   It stays `Pending` with `untolerated taint {dedicated: batch}`.

**Check your work**

- Under load, `kubectl -n team-a get hpa` showed more than 1 replica, and `kubectl -n team-a describe quota` shows usage.
- The `ssd-app` Pods run only on `w1`, `batch-job` runs on `w2`, and the `spread` Deployment has 2 Pods on each worker.

**Clean up**

```bash
kubectl delete namespace team-a
kubectl delete deployment ssd-app spread
kubectl delete pod batch-job no-toleration
kubectl label node w1 disktype-
kubectl taint node w2 dedicated-
cd ~ && rm -rf ~/lab08
```

The trailing `-` removes a label or a taint.
