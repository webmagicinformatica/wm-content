# Lab: Run a canary release with Argo Rollouts

**Goal:** replace a Deployment with an Argo Rollouts `Rollout`, release a new version as a canary that takes 20% and then 50% of the Pods, pause to check it, promote it, and abort a bad release.

**Where and cost:** your Codespace and the `kcna` kind cluster, namespace `kcna`. No cost beyond Codespace time. About 20 minutes.

## Before you start

Continue in the `kcna-lab` folder after the Helm and Kustomize lab; the cluster is running and your context's namespace is `kcna`. If you stopped the Codespace, run `docker start kcna-control-plane kcna-worker kcna-worker2` first and wait until `kubectl get nodes` shows three `Ready` nodes. Watch the lesson "Progressive delivery: rolling, blue-green and canary with Argo Rollouts and Flagger" first.

## 1. Install Argo Rollouts and its kubectl plugin

1. Install the controller and the CRDs, pinned to release v1.9.1 (check the Argo Rollouts releases page for a newer one and use the same version in every command of this lab):

   ```bash
   kubectl create namespace argo-rollouts
   kubectl apply -n argo-rollouts -f https://github.com/argoproj/argo-rollouts/releases/download/v1.9.1/install.yaml
   kubectl -n argo-rollouts rollout status deployment/argo-rollouts
   ```

2. Install the kubectl plugin, which shows a rollout's steps and lets you promote and abort:

   ```bash
   curl -fsSLo /tmp/kubectl-argo-rollouts https://github.com/argoproj/argo-rollouts/releases/download/v1.9.1/kubectl-argo-rollouts-linux-amd64
   sudo install -m 0755 /tmp/kubectl-argo-rollouts /usr/local/bin/
   kubectl argo rollouts version
   ```

   The plugin prints `kubectl-argo-rollouts: v1.9.1` and build details.

## 2. A Rollout with canary steps

3. Write a Rollout with five replicas of the demo app's `blue` image and a Service. The strategy says: move to 20%, pause until someone promotes, move to 50%, wait 30 seconds, then finish:

   ```bash
   cat > rollout.yaml <<'YAML'
   apiVersion: argoproj.io/v1alpha1
   kind: Rollout
   metadata:
     name: rollouts-demo
   spec:
     replicas: 5
     selector:
       matchLabels:
         app: rollouts-demo
     template:
       metadata:
         labels:
           app: rollouts-demo
       spec:
         containers:
           - name: rollouts-demo
             image: argoproj/rollouts-demo:blue
             ports:
               - containerPort: 8080
     strategy:
       canary:
         steps:
           - setWeight: 20
           - pause: {}
           - setWeight: 50
           - pause: {duration: 30s}
   ---
   apiVersion: v1
   kind: Service
   metadata:
     name: rollouts-demo
   spec:
     selector:
       app: rollouts-demo
     ports:
       - port: 80
         targetPort: 8080
   YAML
   kubectl apply -f rollout.yaml
   kubectl argo rollouts get rollout rollouts-demo
   ```

   After a short wait the status is `✔ Healthy` with five Pods in one ReplicaSet marked `stable`. The first version goes straight to 100%; steps apply to updates.

## 3. Release, pause, promote

4. Open a **second terminal** (in `kcna-lab`) and leave this running to watch:

   ```bash
   kubectl argo rollouts get rollout rollouts-demo --watch
   ```

5. In the first terminal, release the `yellow` version:

   ```bash
   kubectl argo rollouts set image rollouts-demo rollouts-demo=argoproj/rollouts-demo:yellow
   ```

   In the watch, the status becomes `॥ Paused` at `Step: 1/4` with `SetWeight: 20`: one Pod runs `yellow` (the `canary` ReplicaSet) and four still run `blue`. Without a traffic router, Argo Rollouts reaches the weight by the ratio of Pods behind the same Service, so about one request in five goes to the new version.
6. Check the canary, then let it continue:

   ```bash
   kubectl run sampler --image=busybox:1.37 --restart=Never --rm -i --quiet -- sh -c 'sleep 3; for i in $(seq 20); do wget -qO- http://rollouts-demo/color; echo; done' | sort | uniq -c
   kubectl argo rollouts promote rollouts-demo
   ```

   The count shows mostly `"blue"` and a few `"yellow"`. After `promote`, the watch shows 50%, a 30-second pause, then all five Pods on `yellow`, and the old ReplicaSet scaled down. Status `✔ Healthy`.

## 4. Abort a bad release

7. Release a version you decide is bad, and abort it at the first pause:

   ```bash
   kubectl argo rollouts set image rollouts-demo rollouts-demo=argoproj/rollouts-demo:red
   sleep 20
   kubectl argo rollouts abort rollouts-demo
   ```

   The watch shows the canary Pod scaled away and all traffic back on `yellow`; the status is `✖ Degraded` with a message that the rollout was aborted. Only 20% of the Pods ever ran the bad version. To clear the state, set the image back to the stable one:

   ```bash
   kubectl argo rollouts set image rollouts-demo rollouts-demo=argoproj/rollouts-demo:yellow
   ```

   The status returns to `✔ Healthy`. In production, an `AnalysisTemplate` can query metrics (for example from Prometheus) at each step and abort automatically.

## Check your work

- The watch showed `Paused` at 20% with one `yellow` Pod and four `blue`.
- After `promote`, all five Pods ran `yellow`.
- The `red` release was aborted and the Rollout is `Healthy` on `yellow`.

## Clean up

Stop the watch with **Ctrl+C**, then remove the Rollout and Argo Rollouts:

```bash
kubectl delete -f rollout.yaml
kubectl delete -n argo-rollouts -f https://github.com/argoproj/argo-rollouts/releases/download/v1.9.1/install.yaml
kubectl delete namespace argo-rollouts
```

Keep the plugin binary; it does nothing without the controller. Keep the cluster for the next lab; stop the Codespace when you take a break (the kind node containers come back with `docker start kcna-control-plane kcna-worker kcna-worker2`).

## Troubleshooting

- **`kubectl argo rollouts` says unknown command.** The plugin must be on the `PATH` and named `kubectl-argo-rollouts`. Check `ls -l /usr/local/bin/kubectl-argo-rollouts`.
- **The rollout doesn't pause.** Check the image actually changed: `kubectl argo rollouts get rollout rollouts-demo` shows the images per ReplicaSet. Setting the same image again starts no update.
- **The `wget` loop prints nothing.** The demo app answers on `/color`. Check the Service has endpoints with `kubectl get endpointslices -l kubernetes.io/service-name=rollouts-demo`.
