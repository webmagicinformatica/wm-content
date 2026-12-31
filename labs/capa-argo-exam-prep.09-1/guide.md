# Lab: Install Argo Rollouts and run a canary release

**Goal:** install the Argo Rollouts controller and its kubectl plugin, then take the `rollouts-demo` app through one canary release you promote and one you abort.

**Where and cost:** your local kind cluster `argo-lab` (Docker Desktop or Docker Engine), or a GitHub Codespace. About 20 minutes. Free: everything runs on your own computer, and Codespaces has a free monthly allowance.

## Before you start

- The kind cluster `argo-lab` is running and `kubectl config current-context` prints `kind-argo-lab`.
- You can download files from GitHub with `curl`.

## Install the controller and the plugin

1. Create the namespace and apply the official install manifest. The command below uses the latest release; check the current installation documentation if it has changed. `--server-side` is needed because the CustomResourceDefinitions are too large for a plain `kubectl apply`.

   ```bash
   kubectl create namespace argo-rollouts
   kubectl apply --server-side -n argo-rollouts -f https://github.com/argoproj/argo-rollouts/releases/latest/download/install.yaml
   ```

   You should see the CustomResourceDefinitions (`rollouts.argoproj.io`, `analysistemplates.argoproj.io` and others), a ServiceAccount, roles and the `argo-rollouts` Deployment created.

2. Wait for the controller:

   ```bash
   kubectl -n argo-rollouts rollout status deployment/argo-rollouts
   ```

   Expect `deployment "argo-rollouts" successfully rolled out`.

3. Install the kubectl plugin, if you didn't already install it in the first lab (if `kubectl argo rollouts version` works, skip to step 4). On Linux or in a Codespace (use `linux-arm64` instead of `linux-amd64` on an ARM machine):

   ```bash
   curl -LO https://github.com/argoproj/argo-rollouts/releases/latest/download/kubectl-argo-rollouts-linux-amd64
   chmod +x ./kubectl-argo-rollouts-linux-amd64
   sudo mv ./kubectl-argo-rollouts-linux-amd64 /usr/local/bin/kubectl-argo-rollouts
   ```

   On macOS you can run `brew install argoproj/tap/kubectl-argo-rollouts` instead.

4. Check the plugin:

   ```bash
   kubectl argo rollouts version
   ```

   It prints `kubectl-argo-rollouts:` followed by a version, build date and Git commit.

## Deploy the canary example

5. Apply the Rollout and Service from the Argo Rollouts getting-started guide:

   ```bash
   kubectl apply -f https://raw.githubusercontent.com/argoproj/argo-rollouts/master/docs/getting-started/basic/rollout.yaml
   kubectl apply -f https://raw.githubusercontent.com/argoproj/argo-rollouts/master/docs/getting-started/basic/service.yaml
   ```

   The Rollout is named `rollouts-demo`, has 5 replicas, runs `argoproj/rollouts-demo:blue`, and has these steps:

   ```yaml
   steps:
   - setWeight: 20
   - pause: {}
   - setWeight: 40
   - pause: {duration: 10}
   - setWeight: 60
   - pause: {duration: 10}
   - setWeight: 80
   - pause: {duration: 10}
   ```

6. Open a second terminal and keep this watch running for the rest of the lab:

   ```bash
   kubectl argo rollouts get rollout rollouts-demo --watch
   ```

   The first version skips the steps, because there is nothing to compare it with. After a few seconds you see `Status: ✔ Healthy`, `Step: 8/8`, `SetWeight: 100` and five pods in one ReplicaSet marked `stable`.

## Release yellow and promote it

7. In the first terminal, change the image:

   ```bash
   kubectl argo rollouts set image rollouts-demo rollouts-demo=argoproj/rollouts-demo:yellow
   ```

8. In the watch, the Rollout reaches the first pause. You see `Status: ॥ Paused`, `Step: 1/8`, `SetWeight: 20` and a new ReplicaSet (revision 2) marked `canary` with 1 pod, next to 4 pods of the `stable` revision 1. One pod in five is the 20% weight, because there is no traffic router.

9. Optional, the dashboard: run `kubectl argo rollouts dashboard` in a third terminal and open `http://localhost:3100`. Select **rollouts-demo** to see the same steps and ReplicaSets. Stop it with Ctrl+C when you are done.

10. Promote the Rollout past the pause:

    ```bash
    kubectl argo rollouts promote rollouts-demo
    ```

    You could also select **Promote** on the Rollout page in the dashboard. In the watch, the weight moves to 40, 60 and 80, with a 10-second pause each time, then to 100. Finally `Status: ✔ Healthy` returns and revision 2 (yellow) is marked `stable`. Revision 1 scales down.

## Release red and abort it

11. Start another update:

    ```bash
    kubectl argo rollouts set image rollouts-demo rollouts-demo=argoproj/rollouts-demo:red
    ```

    Wait until the watch shows `Status: ॥ Paused` at `Step: 1/8` with one red pod (revision 3) marked `canary`.

12. Abort it:

    ```bash
    kubectl argo rollouts abort rollouts-demo
    ```

    The red ReplicaSet scales to zero and yellow scales back to five pods. The watch shows `Status: ✖ Degraded` with a message that the update to revision 3 was aborted. The pods are healthy, but the desired image in the spec is still red, so the Rollout counts as Degraded.

13. Set the desired version back to the stable image:

    ```bash
    kubectl argo rollouts set image rollouts-demo rollouts-demo=argoproj/rollouts-demo:yellow
    ```

    The Rollout becomes `✔ Healthy` straight away. No steps run, because it is returning to the stable ReplicaSet.

## Check your work

You are done when:

- `kubectl argo rollouts version` printed a version.
- The watch output showed the yellow release pause at `Step: 1/8`, and after `promote` it reached `SetWeight: 100` with yellow as `stable`.
- The red release went to `Degraded` after `abort`, with all pods back on yellow, and became `Healthy` after you set the image back.

Run `kubectl argo rollouts status rollouts-demo` for a short summary. It should print `Healthy`.

## Clean up

Stop the watch with Ctrl+C. Then delete the demo Rollout and its Service:

```bash
kubectl delete rollout rollouts-demo
kubectl delete service rollouts-demo
```

Keep the Argo Rollouts controller in the `argo-rollouts` namespace and the kubectl plugin. The blue-green lab uses them next.
