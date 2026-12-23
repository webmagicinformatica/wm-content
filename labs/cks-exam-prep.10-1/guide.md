# Lab: Turn on audit logging and investigate an incident

## Goal

Turn on Kubernetes audit logging with a policy that records Secrets at `Metadata` level, pod exec at `RequestResponse` and everything else at `Metadata`, without the `RequestReceived` stage. Then run a short incident script in which a service account reads a Secret and execs into a pod, and use `jq` on the audit log to answer who read the Secret, when, and from which IP address.

## Where and cost

- **Where**: your two-node practice cluster. Everything runs on cp1 (`multipass shell cp1`), where the API server runs.
- **Time**: about 40 minutes.
- **Cost**: free; it runs on your own computer.

## Before you start

- Both nodes are Ready.
- You edit the API server's static pod manifest. Take a Multipass snapshot first if you have no recent one.
- Install `jq` if you don't have it yet: `sudo apt-get install -y jq`.
- Set up `crictl` once so you can watch the API server restart: `echo 'runtime-endpoint: unix:///run/containerd/containerd.sock' | sudo tee /etc/crictl.yaml`.

## Write the audit policy

1. Create the policy file. Rules are checked in order and the **first** match wins, so specific rules go before the catch-all. `omitStages` drops the `RequestReceived` stage, which would otherwise log every request twice.

   ```bash
   sudo mkdir -p /etc/kubernetes/audit
   sudo tee /etc/kubernetes/audit/policy.yaml > /dev/null <<'EOF'
   apiVersion: audit.k8s.io/v1
   kind: Policy
   omitStages:
   - RequestReceived
   rules:
   # Secrets: who touched which Secret, never the values.
   - level: Metadata
     resources:
     - group: ""
       resources: ["secrets"]
   # Exec into pods: the full request and response.
   - level: RequestResponse
     resources:
     - group: ""
       resources: ["pods/exec"]
   # Everything else.
   - level: Metadata
   EOF
   ```

   Secrets stay at `Metadata` because `Request` or `RequestResponse` would copy the Secret's data into the log.

## Turn on audit logging in the API server

2. Back up the manifest:

   ```bash
   sudo cp /etc/kubernetes/manifests/kube-apiserver.yaml /root/kube-apiserver.yaml.pre-audit
   ```

3. Open it with `sudo vim /etc/kubernetes/manifests/kube-apiserver.yaml` and add three groups of lines, keeping the indentation of their neighbours.

   Under `command:`, with the other flags:

   ```yaml
       - --audit-policy-file=/etc/kubernetes/audit/policy.yaml
       - --audit-log-path=/var/log/kubernetes/audit/audit.log
       - --audit-log-maxage=7
       - --audit-log-maxbackup=2
       - --audit-log-maxsize=50
   ```

   The last three keep 7 days of logs, 2 rotated files, and rotate at 50 MB.

   Under `volumeMounts:`:

   ```yaml
       - mountPath: /etc/kubernetes/audit/policy.yaml
         name: audit-policy
         readOnly: true
       - mountPath: /var/log/kubernetes/audit/
         name: audit-log
   ```

   Under `volumes:`:

   ```yaml
     - hostPath:
         path: /etc/kubernetes/audit/policy.yaml
         type: File
       name: audit-policy
     - hostPath:
         path: /var/log/kubernetes/audit/
         type: DirectoryOrCreate
       name: audit-log
   ```

4. Save and watch the API server restart:

   ```bash
   watch -n 2 sudo crictl ps --name kube-apiserver
   ```

   Within a minute the container is replaced and `Running`. Press Ctrl+C. If it doesn't come back, check `sudo crictl ps -a --name kube-apiserver` and `sudo journalctl -u kubelet -n 50`; a missing volume or wrong path is the usual cause.

5. Check the log is being written:

   ```bash
   kubectl get --raw='/readyz' ; echo
   sudo ls -l /var/log/kubernetes/audit/
   sudo tail -1 /var/log/kubernetes/audit/audit.log | jq '{level, stage, verb, user: .user.username, uri: .requestURI}'
   ```

   You see `ok`, an `audit.log` file growing, and one event with `stage` `ResponseComplete` (never `RequestReceived`).

## Run the incident script

6. Save this as `incident.sh`. It sets up a namespace, a service account `reporter` with a Role that can read Secrets and exec into pods, a Secret and a pod. Then, **as the service account**, using a short-lived token in a separate kubeconfig, it reads the Secret and runs a command in the pod.

   ```bash
   #!/usr/bin/env bash
   set -e
   kubectl create namespace incident
   kubectl -n incident create serviceaccount reporter
   kubectl -n incident create role reporter --verb=get,list --resource=secrets,pods
   kubectl -n incident create role reporter-exec --verb=create,get --resource=pods/exec
   kubectl -n incident create rolebinding reporter --role=reporter --serviceaccount=incident:reporter
   kubectl -n incident create rolebinding reporter-exec --role=reporter-exec --serviceaccount=incident:reporter
   kubectl -n incident create secret generic db-credentials --from-literal=password=example-only
   kubectl -n incident run shell --image=busybox:1.36 -- sleep 3600
   kubectl -n incident wait --for=condition=Ready pod/shell --timeout=120s

   TOKEN=$(kubectl -n incident create token reporter --duration=1h)
   SERVER=$(kubectl config view --minify -o jsonpath='{.clusters[0].cluster.server}')
   KC=/tmp/reporter.kubeconfig
   kubectl config set-cluster lab --server="$SERVER" --certificate-authority=/etc/kubernetes/pki/ca.crt --embed-certs=true --kubeconfig=$KC
   kubectl config set-credentials reporter --token="$TOKEN" --kubeconfig=$KC
   kubectl config set-context reporter --cluster=lab --user=reporter --namespace=incident --kubeconfig=$KC
   kubectl config use-context reporter --kubeconfig=$KC

   sleep 5
   kubectl --kubeconfig=$KC get secret db-credentials -o yaml > /dev/null
   kubectl --kubeconfig=$KC exec shell -- cat /etc/hostname
   rm -f $KC
   echo "incident done"
   ```

7. Run it:

   ```bash
   bash incident.sh
   ```

   It prints the objects it creates, the pod's host name (`shell`) and `incident done`.

## Investigate with jq

8. **Who read the Secret, when, and from where?** Filter for `get` requests on that Secret:

   ```bash
   sudo jq -c 'select(.objectRef.resource=="secrets" and .objectRef.name=="db-credentials" and .verb=="get") | {user: .user.username, groups: .user.groups, time: .requestReceivedTimestamp, ips: .sourceIPs, level, code: .responseStatus.code}' /var/log/kubernetes/audit/audit.log
   ```

   One line: user `system:serviceaccount:incident:reporter`, the time of the read, `sourceIPs` with one address, `level` `Metadata` and code `200`. There is no `requestObject` or `responseObject`, so the password never reached the log.

9. **Which address is that?** Compare it with cp1's addresses:

   ```bash
   hostname -I
   ```

   The first address matches: the script ran on cp1. In a real incident, an address that isn't one of your nodes or admin workstations is a strong lead.

10. **What did the account run in the pod?**

    ```bash
    sudo jq -c 'select(.objectRef.subresource=="exec") | {user: .user.username, pod: .objectRef.name, ns: .objectRef.namespace, time: .requestReceivedTimestamp, level, uri: .requestURI}' /var/log/kubernetes/audit/audit.log
    ```

    One or two lines for pod `shell` in `incident`, by the same user, at `RequestResponse` level. The `uri` contains `command=cat&command=%2Fetc%2Fhostname`: the exact command.

11. **Everything the account did**, in order:

    ```bash
    sudo jq -r 'select(.user.username=="system:serviceaccount:incident:reporter") | [.requestReceivedTimestamp, .verb, .objectRef.resource, (.objectRef.subresource // "-"), (.objectRef.name // "-"), (.responseStatus.code|tostring)] | @tsv' /var/log/kubernetes/audit/audit.log
    ```

    A short timeline: the Secret `get`, the pod `get` that kubectl makes before exec, and the exec itself.

## Check your work

- `/var/log/kubernetes/audit/audit.log` exists on cp1 and keeps growing.
- Your answers: the Secret `db-credentials` was read by `system:serviceaccount:incident:reporter`, at the timestamp from step 8, from cp1's IP address; the same account ran `cat /etc/hostname` in pod `shell`.

## Clean up

Delete the incident namespace and the script. **Keep audit logging on**: later labs and the mock exam use it.

```bash
kubectl delete namespace incident
rm -f incident.sh
```
