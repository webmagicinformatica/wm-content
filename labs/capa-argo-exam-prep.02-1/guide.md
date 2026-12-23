# Lab: Install Argo CD and log in with the UI and the CLI

**Goal:** install Argo CD on your `argo-lab` cluster, open the web UI, log in with the `argocd` CLI and change the admin password.

**Where and cost:** your local kind cluster `argo-lab` (Docker Desktop or Docker Engine), or a GitHub Codespace. About 15 minutes. Free on your own computer; a Codespace uses your free monthly hours.

**Before you start:** continue with the `argo-lab` cluster and the `argocd` CLI from the lab where you created the cluster. Check that `kubectl config current-context` prints `kind-argo-lab`.

## Install Argo CD

1. Create the namespace:

   ```bash
   kubectl create namespace argocd
   ```

   Expected output: `namespace/argocd created`.

2. Open the Argo CD documentation, **Getting Started > 1. Install Argo CD**, and copy the current install command for the non-HA manifest. At the time of writing it is:

   ```bash
   kubectl apply -n argocd --server-side --force-conflicts \
     -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
   ```

   You should see a long list of lines ending in `serverside-applied`: CRDs, ServiceAccounts, Roles, ConfigMaps, Secrets, Services, Deployments and one StatefulSet. If the guide shows different flags, use the guide's version.

## Wait for the pods and open a port-forward

3. Wait for every pod to be ready. The first time, images are pulled, so this can take a few minutes:

   ```bash
   kubectl wait --for=condition=Ready pods --all -n argocd --timeout=300s
   kubectl get pods -n argocd
   ```

   Every pod should show `Running` and a `READY` value such as `1/1`.

4. Open a **second terminal** and start the port-forward. Leave it running for the rest of the lab:

   ```bash
   kubectl port-forward svc/argocd-server -n argocd 8080:443
   ```

   Expected output: `Forwarding from 127.0.0.1:8080 -> 8080`. In a Codespace, the **Ports** tab shows port 8080; open it from there.

## Log in with the UI

5. Read the initial admin password:

   ```bash
   argocd admin initial-password -n argocd
   ```

   The first line is the password. If you prefer `kubectl`:

   ```bash
   kubectl -n argocd get secret argocd-initial-admin-secret \
     -o jsonpath='{.data.password}' | base64 -d; echo
   ```

6. In your browser, open `https://localhost:8080`. The certificate is self-signed, so the browser shows a warning. Choose **Advanced > Proceed to localhost** (the wording depends on your browser). This is fine for a local lab only.

7. On the login page, enter:
   - **Username:** `admin`
   - **Password:** the password from step 5

   Select **Sign in**. You see the **Applications** page with the message that there are no applications yet.

8. In the left menu, open **User Info**. It shows **Username: admin** and **Issuer: argocd**.

## Log in with the CLI and change the password

9. In your first terminal, log in through the port-forward. `--insecure` accepts the self-signed certificate:

   ```bash
   argocd login localhost:8080 --username admin --insecure
   ```

   Enter the initial password when asked. Expected output: `'admin:login' logged in successfully` and `Context 'localhost:8080' updated`.

10. Change the admin password. Choose one of at least 8 characters and keep it in your password manager:

    ```bash
    argocd account update-password
    ```

    Enter the current password, then the new one twice. Expected output: `Password updated`.

11. Delete the Secret that holds the initial password. It is no longer needed:

    ```bash
    kubectl -n argocd delete secret argocd-initial-admin-secret
    ```

12. In the browser, still on the **User Info** page, select **Log out** (top right) and sign in again with the new password.

## Look at what you installed

13. Check that the CLI talks to the server, then list the components:

    ```bash
    argocd version
    kubectl get deployments,statefulsets -n argocd
    ```

    `argocd version` prints an `argocd:` client block and an `argocd-server:` block. The second command lists:

    | Workload | Role |
    |---|---|
    | `argocd-server` | API server behind the UI and the CLI; login and RBAC |
    | `argocd-repo-server` | Clones Git and renders manifests |
    | `argocd-application-controller` (StatefulSet) | Compares desired and live state; syncs |
    | `argocd-applicationset-controller` | Generates Applications from ApplicationSets |
    | `argocd-notifications-controller` | Sends notifications |
    | `argocd-redis` | Cache |
    | `argocd-dex-server` | Optional single sign-on |

## Check your work

You are done when both of these are true:

- You are logged in to the UI at `https://localhost:8080` as `admin`, with your new password.
- This command runs without an error:

  ```bash
  argocd app list
  ```

  It prints only the header line (`NAME  CLUSTER  NAMESPACE  PROJECT  STATUS ...`) because there are no applications yet.

If `argocd app list` fails with a connection error, check that the port-forward in the second terminal is still running, and start it again if it stopped.

## Clean up

Keep Argo CD installed: the next labs use it. When you are done for now, stop the port-forward with **Ctrl+C** in the second terminal. Next time, start it again with the command in step 4 and log in with `argocd login localhost:8080 --username admin --insecure`.
