# Cluster certificates: the kubeadm PKI, checking expiry and renewing

Every conversation inside a kubeadm cluster is protected by TLS. The API server proves who it is to clients, the kubelet proves who it is to the API server, and etcd only talks to clients holding a certificate it trusts. kubeadm creates all of these for you at `kubeadm init`. Most of them last **one year**, so an administrator needs to know where they live, how to check them and how to renew them before a quiet Monday turns into an outage.

## Where the certificates live

On a control plane node, the public key infrastructure (PKI) is in `/etc/kubernetes/pki`:

| File | What it is |
|---|---|
| `ca.crt`, `ca.key` | the **cluster CA**: signs the API server's and the clients' certificates |
| `apiserver.crt` | the API server's serving certificate, with its SANs (names and IPs it answers on) |
| `apiserver-kubelet-client.crt` | the API server's client certificate for talking to kubelets |
| `apiserver-etcd-client.crt` | the API server's client certificate for etcd |
| `front-proxy-ca.crt`, `front-proxy-client.crt` | for API aggregation (metrics-server and similar) |
| `sa.key`, `sa.pub` | not a certificate: the key pair that signs service account tokens |
| `etcd/ca.crt` | **etcd's own CA**, separate from the cluster CA |
| `etcd/server.crt`, `etcd/peer.crt`, `etcd/healthcheck-client.crt` | etcd's serving, peer and health-check certificates |

Some client certificates don't live in `pki` at all. They're embedded, base64-encoded, inside kubeconfig files in `/etc/kubernetes`: `admin.conf`, `super-admin.conf`, `controller-manager.conf` and `scheduler.conf`. `kubelet.conf` instead points at `/var/lib/kubelet/pki/kubelet-client-current.pem`, which the kubelet rotates itself.

## Checking expiry

kubeadm has a command for exactly this:

```bash
sudo kubeadm certs check-expiration
```

It prints every certificate kubeadm manages, with its expiry date, the time left and the CA that signed it, and a second table for the CAs themselves. Leaf certificates last one year; the CAs last ten.

To read any certificate in detail, use `openssl`:

```bash
sudo openssl x509 -in /etc/kubernetes/pki/apiserver.crt -noout -text
```

Look at four fields: **Subject** (who it's for; for a client certificate, CN is the user name and O is the group), **Issuer** (which CA signed it), **Validity** (Not Before / Not After) and **X509v3 Subject Alternative Name** (the DNS names and IPs it's valid for). For just the dates, use `-noout -dates`.

## Renewing

```bash
sudo kubeadm certs renew all
# or a single one:
sudo kubeadm certs renew apiserver
```

Renewal writes new files signed by the same CA, but running components still hold the old certificate in memory. Restart the control plane static Pods so they load the new ones. A simple, safe way is to move each manifest out of `/etc/kubernetes/manifests` for about twenty seconds, then back:

```bash
cd /etc/kubernetes/manifests
sudo mv kube-apiserver.yaml /tmp/ && sleep 20 && sudo mv /tmp/kube-apiserver.yaml .
```

Repeat for the controller manager, scheduler and etcd. `admin.conf` is renewed too, so copy it again to `~/.kube/config` if that's how you use kubectl.

You'll rarely need to do this by hand on a cluster that's upgraded regularly: **`kubeadm upgrade` renews the control plane certificates** every time it runs. A cluster upgraded at least once a year never hits the one-year limit.

## The kubelet's certificates

The kubelet's **client** certificate (used to talk to the API server) is rotated automatically: the kubelet requests a new one as expiry approaches, and the files in `/var/lib/kubelet/pki` are updated. Its **serving** certificate (used when the API server calls the kubelet, for `kubectl logs` and `exec`) is self-signed by default. With `serverTLSBootstrap: true` in the kubelet configuration, the kubelet requests a properly signed serving certificate through a CertificateSigningRequest, which an administrator approves:

```bash
kubectl get csr
kubectl certificate approve <csr-name>
```

## When a certificate has expired

The symptoms are clear once you know them: kubectl fails with `x509: certificate has expired or is not yet valid`, and the API server's logs (read with `crictl logs`) show TLS handshake errors. Run `kubeadm certs check-expiration`, renew, restart the static Pods, refresh your kubeconfig.

## Try it

1. On cp1, run `kubeadm certs check-expiration` and note the date for `apiserver`.
2. Read the API server's certificate with `openssl` and list its SANs.
3. Renew just the `apiserver` certificate, restart the API server Pod, and check the new date.

## Key terms

- **PKI**: the set of CAs, certificates and keys that let components prove their identity.
- **SAN**: Subject Alternative Name, the names and IPs a serving certificate is valid for.
- **CSR**: a CertificateSigningRequest, the API object used to ask the cluster to sign a certificate.
