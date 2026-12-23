# Lab: Encrypt Secrets at rest in etcd

## Goal

See for yourself that a Secret is stored in etcd as readable data, then turn on encryption at rest with an `EncryptionConfiguration` that uses the `aescbc` provider. Rewrite every existing Secret so it is encrypted, and confirm that etcd now holds ciphertext starting with `k8s:enc:aescbc:v1:` while kubectl still reads the Secret normally.

## Where and cost

- **Where**: your two-node practice cluster. Everything runs on cp1 (`multipass shell cp1`), where etcd and the API server run.
- **Time**: about 40 minutes.
- **Cost**: free; it runs on your own computer.

## Before you start

- Both nodes are Ready.
- You edit the API server's static pod manifest. Take a Multipass snapshot first if you have no recent one, and back up the manifest outside `/etc/kubernetes/manifests`.
- Install the etcd command-line client on cp1:

  ```bash
  sudo apt-get update
  sudo apt-get install -y etcd-client
  etcdctl version
  ```

  If your Ubuntu repositories don't have `etcd-client`, download `etcdctl` for the same version as your etcd (see `kubectl -n kube-system get pod etcd-cp1 -o jsonpath='{.spec.containers[0].image}'`) from the etcd releases page linked from etcd.io/docs.

- Make a short alias for etcdctl with the API server's own client certificate, which etcd trusts:

  ```bash
  alias etcdget='sudo ETCDCTL_API=3 etcdctl --endpoints=https://127.0.0.1:2379 --cacert=/etc/kubernetes/pki/etcd/ca.crt --cert=/etc/kubernetes/pki/apiserver-etcd-client.crt --key=/etc/kubernetes/pki/apiserver-etcd-client.key get'
  ```

## Read a Secret raw from etcd

1. Create a Secret:

   ```bash
   kubectl create secret generic db-pass --from-literal=password=S3cr3tValue
   ```

2. Read its key in etcd. Kubernetes stores each object under `/registry/<resource>/<namespace>/<name>`:

   ```bash
   etcdget /registry/secrets/default/db-pass | cat -v
   ```

   The output is the key path followed by the stored object in Kubernetes' binary format. Among the control characters you can read `db-pass`, `password` and the value `S3cr3tValue` in plain text. Base64 in a Secret's YAML is an encoding, not encryption; anyone who can read etcd or its backups can read every Secret.

## Write the EncryptionConfiguration

3. Generate a random 32-byte key, base64-encoded:

   ```bash
   ENC_KEY=$(head -c 32 /dev/urandom | base64)
   echo $ENC_KEY
   ```

4. Write the configuration to a folder only root can read. The **first** provider encrypts new writes; the others are only used to read. `identity` (no encryption) stays second so Secrets written before this change can still be read until you rewrite them.

   ```bash
   sudo mkdir -p /etc/kubernetes/enc
   sudo tee /etc/kubernetes/enc/enc.yaml > /dev/null <<EOF
   apiVersion: apiserver.config.k8s.io/v1
   kind: EncryptionConfiguration
   resources:
   - resources:
     - secrets
     providers:
     - aescbc:
         keys:
         - name: key1
           secret: ${ENC_KEY}
     - identity: {}
   EOF
   sudo chmod 600 /etc/kubernetes/enc/enc.yaml
   sudo cat /etc/kubernetes/enc/enc.yaml
   ```

   The file shows your key in the `secret` field. In production you would use the KMS v2 provider, which keeps the key in an external key service; `aescbc` with a local key is what exam tasks usually ask for and is simple to practise.

## Point the API server at it

5. Back up the manifest:

   ```bash
   sudo cp /etc/kubernetes/manifests/kube-apiserver.yaml /root/kube-apiserver.yaml.pre-enc
   ```

6. Open it with `sudo vim /etc/kubernetes/manifests/kube-apiserver.yaml` and make three additions, keeping the indentation of the lines around them.

   Under `command:`, add the flag with the other `--` flags:

   ```yaml
       - --encryption-provider-config=/etc/kubernetes/enc/enc.yaml
   ```

   Under `volumeMounts:`, add:

   ```yaml
       - mountPath: /etc/kubernetes/enc
         name: enc
         readOnly: true
   ```

   Under `volumes:`, add:

   ```yaml
     - hostPath:
         path: /etc/kubernetes/enc
         type: DirectoryOrCreate
       name: enc
   ```

   Without the volume and mount, the flag points at a path that doesn't exist inside the API server's container, and it won't start.

7. Save the file and watch the API server restart:

   ```bash
   echo 'runtime-endpoint: unix:///run/containerd/containerd.sock' | sudo tee /etc/crictl.yaml
   watch -n 2 sudo crictl ps --name kube-apiserver
   ```

   Within a minute the container is replaced and `Running` with an age of a few seconds. Press Ctrl+C, then check:

   ```bash
   kubectl get --raw='/readyz?verbose' | tail -1
   kubectl -n kube-system get pod kube-apiserver-cp1 -o yaml | grep encryption-provider-config
   ```

   You see `readyz check passed` and your flag. If the API server doesn't come back, look at `sudo crictl ps -a --name kube-apiserver`, `sudo crictl logs <container-id>` and `sudo journalctl -u kubelet -n 50`; a YAML indentation error or a wrong path is the usual cause. Restore the backup if you are stuck.

## Rewrite the existing Secrets

8. The old Secret is still stored as plain text: encryption applies on write. Check:

   ```bash
   etcdget /registry/secrets/default/db-pass | cat -v | head -c 300; echo
   ```

   You still see `S3cr3tValue`.

9. Rewrite every Secret in the cluster through the API server, which encrypts each one as it writes it:

   ```bash
   kubectl get secrets --all-namespaces -o json | kubectl replace -f -
   ```

   kubectl prints a `replaced` line for each Secret.

10. Read it from etcd again:

    ```bash
    etcdget /registry/secrets/default/db-pass | cat -v | head -c 300; echo
    ```

    After the key path, the value now starts with `k8s:enc:aescbc:v1:key1:` followed by unreadable bytes. The prefix names the provider and key that encrypted it; `S3cr3tValue` no longer appears.

11. Check that kubectl still reads it normally, because the API server decrypts on read:

    ```bash
    kubectl get secret db-pass -o jsonpath='{.data.password}' | base64 -d; echo
    ```

    It prints `S3cr3tValue`.

## Check your work

- `etcdget /registry/secrets/default/db-pass` shows the value starting with `k8s:enc:aescbc:v1:`.
- `kubectl get secret db-pass` still returns the original value.

## Clean up

1. Delete the test Secret:

   ```bash
   kubectl delete secret db-pass
   ```

2. **Keep encryption on**; later labs expect it.
3. Keep a copy of the key file. If you lose `/etc/kubernetes/enc/enc.yaml`, the API server can't decrypt any Secret. Copy it next to your other backups on cp1, readable only by root:

   ```bash
   sudo cp /etc/kubernetes/enc/enc.yaml /root/enc.yaml.backup
   sudo chmod 600 /root/enc.yaml.backup
   ```

   Take a Multipass snapshot too, so the key is saved with the cluster.
