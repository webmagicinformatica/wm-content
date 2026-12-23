# Lab: Blue-green with an analysis that fails

**Goal:** run a blue-green release with a manual promotion, then add a pre-promotion analysis that fails on purpose and watch it stop the next release.

**Where and cost:** your local kind cluster `argo-lab` (Docker Desktop or Docker Engine), or a GitHub Codespace. About 20 minutes. Free.

## Before you start

Continue in your `argo-lab` cluster from the canary lab: the Argo Rollouts controller runs in the `argo-rollouts` namespace and `kubectl argo rollouts version` works. Work in the `default` namespace.

## Create the blue-green Rollout

1. Save this as `bluegreen.yaml`. It is the blue-green example from the Argo Rollouts repository (`examples/rollout-bluegreen.yaml`), with two replicas, an active and a preview Service, and `autoPromotionEnabled: false`:

   ```yaml
   apiVersion: argoproj.io/v1alpha1
   kind: Rollout
   metadata:
     name: rollout-bluegreen
   spec:
     replicas: 2
     revisionHistoryLimit: 2
     selector:
       matchLabels:
         app: rollout-bluegreen
     template:
       metadata:
         labels:
           app: rollout-bluegreen
       spec:
         containers:
         - name: rollouts-demo
           image: argoproj/rollouts-demo:blue
           ports:
           - containerPort: 8080
     strategy:
       blueGreen:
         activeService: rollout-bluegreen-active
         previewService: rollout-bluegreen-preview
         autoPromotionEnabled: false
   ---
   apiVersion: v1
   kind: Service
   metadata:
     name: rollout-bluegreen-active
   spec:
     selector:
       app: rollout-bluegreen
     ports:
     - protocol: TCP
       port: 80
       targetPort: 8080
   ---
   apiVersion: v1
   kind: Service
   metadata:
     name: rollout-bluegreen-preview
   spec:
     selector:
       app: rollout-bluegreen
     ports:
     - protocol: TCP
       port: 80
       targetPort: 8080
   ```

2. Apply it and start a watch in a second terminal:

   ```bash
   kubectl apply -f bluegreen.yaml
   kubectl argo rollouts get rollout rollout-bluegreen --watch
   ```

   After a few seconds the watch shows `Strategy: BlueGreen`, `Status: ✔ Healthy` and one ReplicaSet (revision 1, blue) marked `stable, active`.

## Release green and promote it

3. Change the image:

   ```bash
   kubectl argo rollouts set image rollout-bluegreen rollouts-demo=argoproj/rollouts-demo:green
   ```

   A second ReplicaSet (revision 2) starts two green pods and is marked `preview`. Once they are ready, the status becomes `॥ Paused`, because auto-promotion is off.

4. Compare the two Services:

   ```bash
   kubectl get svc rollout-bluegreen-active rollout-bluegreen-preview -o wide
   ```

   The `SELECTOR` column now includes `rollouts-pod-template-hash`, with a different hash for each Service. The active Service still selects blue, and the preview Service selects green.

5. Test the preview version. Port-forward the preview Service:

   ```bash
   kubectl port-forward svc/rollout-bluegreen-preview 8081:80
   ```

   Open `http://localhost:8081` in your browser. The demo page draws green squares. Stop the port-forward with Ctrl+C.

6. Promote:

   ```bash
   kubectl argo rollouts promote rollout-bluegreen
   ```

   You could also select **Promote** in the dashboard (`kubectl argo rollouts dashboard`, then `http://localhost:3100`). Run the `kubectl get svc ... -o wide` command from step 4 again. Both Services now show the green hash. The watch marks revision 2 as `stable, active`. Revision 1 keeps running for the 30-second scale-down delay, then scales to zero.

## Add an analysis that fails

7. Save this as `always-fail.yaml`. Its only metric runs a Kubernetes Job whose container exits with code 1:

   ```yaml
   apiVersion: argoproj.io/v1alpha1
   kind: AnalysisTemplate
   metadata:
     name: always-fail
   spec:
     metrics:
     - name: smoke-test
       provider:
         job:
           spec:
             backoffLimit: 0
             template:
               spec:
                 restartPolicy: Never
                 containers:
                 - name: smoke
                   image: busybox:1.36
                   command: ["sh", "-c", "echo smoke test failed; exit 1"]
   ```

   ```bash
   kubectl apply -f always-fail.yaml
   ```

8. Add it to the Rollout as `prePromotionAnalysis`. Use a patch, because re-applying `bluegreen.yaml` would also set the image back to blue and start a new release:

   ```bash
   kubectl patch rollout rollout-bluegreen --type merge \
     -p '{"spec":{"strategy":{"blueGreen":{"prePromotionAnalysis":{"templates":[{"templateName":"always-fail"}]}}}}}'
   ```

   Expect `rollout.argoproj.io/rollout-bluegreen patched`. A change to the strategy does not start a release.

## Release again and watch it fail

9. Update the image:

   ```bash
   kubectl argo rollouts set image rollout-bluegreen rollouts-demo=argoproj/rollouts-demo:yellow
   ```

10. In the watch, revision 3 (yellow) starts as `preview`. When its pods are ready, an AnalysisRun appears under it, with a Job. The Job fails, the AnalysisRun shows `✖ Failed`, and the Rollout status becomes `✖ Degraded` with a message that the update was aborted. The active Service never left green, so users saw no change.

11. Read the AnalysisRun:

    ```bash
    kubectl get analysisrun
    kubectl describe analysisrun <name-from-the-list>
    ```

    `kubectl get analysisrun` lists a run whose name ends in `-pre` with `STATUS` `Failed`. In `describe`, the `Status` section shows `Phase: Failed` and a message like `Metric "smoke-test" assessed Failed due to failed (1) > failureLimit (0)`. The default `failureLimit` is 0, so one failed measurement was enough.

## Check your work

You are done when:

- After the first promotion, the active Service selector showed the green hash and green was `stable, active`.
- The yellow release was stopped by a Failed AnalysisRun, the Rollout showed `Degraded`, and the active Service stayed on green.

## Clean up

Stop the watch with Ctrl+C. Delete the Rollout, both Services and the AnalysisTemplate:

```bash
kubectl delete -f bluegreen.yaml
kubectl delete analysistemplate always-fail
```

Deleting the Rollout also removes its AnalysisRuns and Jobs. When you have finished the Argo Rollouts labs and your laptop needs the memory, delete the controller as well:

```bash
kubectl delete namespace argo-rollouts
```
