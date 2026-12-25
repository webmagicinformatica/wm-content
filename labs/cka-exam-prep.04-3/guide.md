# Lab: Check and renew the cluster's certificates with kubeadm

**Goal**

Find out when each certificate of your kubeadm cluster expires, read one with `openssl`, renew the control plane certificates by hand, restart the components so they load the new ones, and check how the kubelet rotates its own client certificate.

**Where and cost**

- **Environment:** your practice cluster: the Ubuntu VMs `cp1` (control plane), `w1` and `w2` (workers) made with Multipass on your computer; run kubectl on `cp1`.
- **Time:** about 20 minutes.
- **Cost:** free.

**Before you start**

- All three nodes are `Ready` (`kubectl get nodes` on `cp1`), after the upgrade and etcd labs.
- Open a terminal on `cp1` with `multipass shell cp1`.
- Watch the lesson "Cluster certificates: the kubeadm PKI, checking expiry and renewing" first.

## Check expiry

1. List every certificate kubeadm manages:

   ```bash
   sudo kubeadm certs check-expiration
   ```

   The first table lists the certificates and kubeconfig files (`admin.conf`, `apiserver`, `apiserver-etcd-client`, `apiserver-kubelet-client`, `controller-manager.conf`, `etcd-healthcheck-client`, `etcd-peer`, `etcd-server`, `front-proxy-client`, `scheduler.conf`, `super-admin.conf`) with an expiry about one year after the cluster was built or upgraded, and the CA that signed each. The second table lists the CAs (`ca`, `etcd-ca`, `front-proxy-ca`), valid for ten years. `kubeadm upgrade apply` renews the leaf certificates, which is why a cluster upgraded at least once a year never sees them expire.
2. Read one certificate directly, the way you would on a cluster not built with kubeadm:

   ```bash
   sudo openssl x509 -in /etc/kubernetes/pki/apiserver.crt -noout -subject -issuer -enddate
   sudo openssl x509 -in /etc/kubernetes/pki/apiserver.crt -noout -ext subjectAltName
   ```

   The subject is `CN=kube-apiserver`, the issuer `CN=kubernetes` (the cluster CA), and `notAfter=` the expiry date. The subject alternative names list `kubernetes`, `kubernetes.default.svc.cluster.local`, `cp1`, the Service IP `10.96.0.1` and the node's IP: every name clients may use for the API server. Write the `notAfter` date down.

## Renew the certificates

3. Renew all the certificates kubeadm manages:

   ```bash
   sudo kubeadm certs renew all
   ```

   Each line says `certificate ... renewed`. The last lines say you must restart `kube-apiserver`, `kube-controller-manager`, `kube-scheduler` and `etcd` so that they use the new certificates: renewing writes new files, but running processes keep the old ones in memory.
4. Restart the control plane static Pods. The kubelet stops a static Pod when its manifest leaves `/etc/kubernetes/manifests` and starts it again when the manifest comes back:

   ```bash
   sudo mkdir -p /tmp/manifests
   sudo sh -c 'mv /etc/kubernetes/manifests/*.yaml /tmp/manifests/'
   until [ -z "$(sudo crictl ps --name 'kube-apiserver|etcd' -q)" ]; do sleep 5; done
   echo stopped
   sudo sh -c 'mv /tmp/manifests/*.yaml /etc/kubernetes/manifests/'
   ```

   The `sh -c` is needed because your own shell can't expand `*.yaml` in a folder only root can read. The loop waits until the kubelet has stopped the API server and etcd, then prints `stopped`. After you move the manifests back, wait a minute until `kubectl get nodes` answers again.
5. `admin.conf` holds a client certificate that was renewed too. Copy the new one into your kubeconfig and check:

   ```bash
   sudo cp /etc/kubernetes/admin.conf ~/.kube/config
   sudo chown $(id -u):$(id -g) ~/.kube/config
   kubectl get nodes
   sudo openssl x509 -in /etc/kubernetes/pki/apiserver.crt -noout -enddate
   echo | openssl s_client -connect cp1:6443 2>/dev/null | openssl x509 -noout -enddate
   ```

   The nodes are `Ready`. The file's `notAfter` is about a year from today, later than the date you wrote down. The last command reads the certificate the running API server presents on port 6443: the same new date, which proves the restart picked it up.

## The kubelet's own certificates

6. kubelets are not covered by `kubeadm certs`: each one rotates its client certificate itself, asking the API server for a new one before the old one expires. Open a new terminal on your computer (not inside `cp1`) and look on `w1`:

   ```bash
   multipass shell w1
   sudo grep rotateCertificates /var/lib/kubelet/config.yaml
   sudo ls -l /var/lib/kubelet/pki/
   sudo openssl x509 -in /var/lib/kubelet/pki/kubelet-client-current.pem -noout -subject -enddate
   exit
   ```

   `rotateCertificates: true` is set. `kubelet-client-current.pem` is a link to the newest dated file, and the subject is `O=system:nodes, CN=system:node:w1`: that's how the API server's Node authorizer knows which node is calling. Back in the `cp1` terminal, `kubectl get csr` lists kubelet CSRs that were approved automatically for rotation; approved CSRs are deleted after an hour, so on a cluster that hasn't rotated recently it says `No resources found`, which is normal.

**Check your work**

- `sudo kubeadm certs check-expiration` on `cp1` shows every leaf certificate expiring about a year from today.
- The API server on port 6443 presents the renewed certificate.
- `kubectl get nodes` works with the renewed `admin.conf`.

**Clean up**

Nothing to remove: the renewed certificates are what the cluster should use. `/tmp/manifests` is empty again; delete it with `sudo rmdir /tmp/manifests`. Keep the cluster for the next lab; stop the VMs with `multipass stop --all` between sessions.

**Troubleshooting**

- **`kubectl` says `x509: certificate has expired or is not yet valid` or `Unauthorized`.** Your `~/.kube/config` still has the old client certificate. Copy `/etc/kubernetes/admin.conf` again (step 5).
- **The API server doesn't come back after step 4.** Check the manifests are back in `/etc/kubernetes/manifests` (`ls`) and read `sudo crictl ps -a --name kube-apiserver` and `sudo journalctl -u kubelet -n 30`.
- **`openssl s_client` hangs.** Press **Ctrl+C**; the `echo |` at the start is needed so it closes the connection.
