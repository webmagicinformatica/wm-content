# Verifying Kubernetes binaries before you deploy: checksums and signatures

You are installing a new node and a colleague sends you a `kubelet` binary from a shared drive to save time. It runs, the node joins, and everything looks normal. You have no idea whether that file is the one the Kubernetes project built. Verifying platform binaries before you install them takes a minute and removes that doubt.

## What it is and why it matters

The kubelet, kubeadm and kubectl run with high privileges: the kubelet controls every container on its node, and kubeadm writes the cluster's certificates. A modified binary is one of the most powerful footholds an attacker can get, and nothing inside the cluster would notice it. Verification answers two questions:

- **Integrity**: is this file byte-for-byte the one that was published? A **checksum** answers this.
- **Authenticity**: was it published by the Kubernetes project? A **signature** answers this.

## Checksums from dl.k8s.io

Kubernetes release binaries are served from `dl.k8s.io`, and every binary has matching checksum files next to it, such as `kubectl.sha256` and `kubectl.sha512`:

```bash
VERSION=v1.37.0     # use the version you are installing
curl -LO "https://dl.k8s.io/release/${VERSION}/bin/linux/amd64/kubectl"
curl -LO "https://dl.k8s.io/release/${VERSION}/bin/linux/amd64/kubectl.sha512"
echo "$(cat kubectl.sha512)  kubectl" | sha512sum --check
# kubectl: OK
```

Notes:

- There are **two spaces** between the hash and the file name in the line given to `--check`.
- If the file was changed, the output is `kubectl: FAILED` and a warning that a computed checksum did not match.
- You can also compute the hash with `sha512sum kubectl` and compare it with the published value by eye, character for character, if a task gives you the expected hash directly.
- The same pattern works for `kubeadm`, `kubelet`, and the server and node tarballs listed in each release's changelog with their hashes.

## Signatures with Sigstore

A checksum proves the file matches the checksum file, but if an attacker controls the download location, they could replace both. Kubernetes therefore also **signs its release artifacts** with Sigstore. Next to each binary, the project publishes a signature (`.sig`) and a certificate (`.cert`), and `cosign` checks them:

```bash
curl -LO "https://dl.k8s.io/release/${VERSION}/bin/linux/amd64/kubectl.sig"
curl -LO "https://dl.k8s.io/release/${VERSION}/bin/linux/amd64/kubectl.cert"
cosign verify-blob kubectl \
  --signature kubectl.sig --certificate kubectl.cert \
  --certificate-identity krel-staging@k8s-releng-prod.iam.gserviceaccount.com \
  --certificate-oidc-issuer https://accounts.google.com
# Verified OK
```

The identity and issuer values are the ones published in the Kubernetes documentation page "Verify Signed Kubernetes Artifacts"; copy them from there for your version rather than from memory. Container images of the control plane are signed the same way, and `cosign verify` checks them.

## Packages and running versions

- Packages from `pkgs.k8s.io` are signed with the repository's GPG key, which `apt` and `dnf` check automatically when the key is installed as the setup instructions describe. Never disable signature checks to make an install work.
- To check what a node is actually running: `kubelet --version`, `kubeadm version`, `kubectl version`, and for control plane pods, compare the image tags and digests in `kubectl get pods -n kube-system -o yaml` with the release you expect.

## What a mismatch means

A failed check means **stop**: don't install the file, don't "try it anyway". Delete it, download again from the official source over HTTPS, and verify again. If the official download fails verification too, check that you fetched the checksum for the same version and architecture before suspecting anything worse.

## A worked example

A task says: "The binaries in `/opt/candidates/` include one kubelet that doesn't match the official v1.37.0 release; delete it." You download the official `kubelet.sha512` for v1.37.0 and amd64, run `sha512sum /opt/candidates/kubelet*`, compare each hash with the published one, and delete the file whose hash differs.

## Try it

1. Download `kubectl` and `kubectl.sha512` for your cluster's version and architecture.
2. Run the `sha512sum --check` line and see `OK`.
3. Make a copy, append one byte (`echo x >> kubectl-copy`), and check the copy against the same hash: it fails.
4. Clean up: delete both downloaded binaries, the copy and the checksum file.

## Exam tips

- Match version, operating system and architecture exactly (`v1.37.0`, `linux`, `amd64`) when fetching the checksum.
- `sha512sum --check` needs "hash, two spaces, file name".
- If the task gives you the expected hash, compute `sha512sum <file>` and compare.
- Verify what is running with `--version` flags and image digests, not just what is on disk.

## Key terms

- **Checksum**: a fixed-length fingerprint of a file; any change produces a different one.
- **sha512sum**: the command that computes and checks SHA-512 checksums.
- **Signature**: cryptographic proof that a known identity published a file.
- **cosign**: Sigstore's tool for signing and verifying files and container images.
