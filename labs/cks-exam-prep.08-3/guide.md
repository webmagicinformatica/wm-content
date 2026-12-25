# Lab: Encrypt pod-to-pod traffic with Cilium WireGuard and prove it with tcpdump

## Goal

Run a client pod on cp1 that keeps calling a web server pod on worker1. Capture the traffic on worker1's network interface and read the HTTP request in plain text. Then turn on Cilium's transparent WireGuard encryption, capture again, and see only encrypted WireGuard packets on the wire. Finish by turning encryption off again.

## Where and cost

- **Where**: your two-node practice cluster (cp1 and worker1, Cilium in the default tunnel mode). kubectl runs on cp1; the captures run on worker1.
- **Time**: about 30 minutes.
- **Cost**: free; it runs on your own computer.

## Before you start

- Both nodes are Ready and `cilium status` on cp1 shows `OK`.
- Open two terminals: one with `multipass shell cp1`, one with `multipass shell worker1`.
- Watch the lesson "Pod-to-pod encryption: Cilium transparent encryption and Istio mutual TLS" first.
- Cilium's WireGuard encryption needs the `wireguard` kernel module (Linux 5.6 or newer). Check on **both** nodes:

  ```bash
  sudo modprobe wireguard && lsmod | grep -m1 wireguard
  ```

  A line starting with `wireguard` means the module is there. Ubuntu 24.04 includes it.

## Start traffic between the nodes

1. On **cp1**, create a namespace, a web server pinned to worker1 and a client pinned to cp1. `nodeName` skips the scheduler, so the control plane's taint doesn't stop the client:

   ```bash
   kubectl create namespace enc-lab
   cat > enc-lab.yaml <<'EOF'
   apiVersion: v1
   kind: Pod
   metadata:
     name: server
     namespace: enc-lab
   spec:
     nodeName: worker1
     containers:
     - name: web
       image: nginx:1.27
   EOF
   kubectl apply -f enc-lab.yaml
   kubectl -n enc-lab wait --for=condition=Ready pod/server --timeout=120s
   SERVER_IP=$(kubectl -n enc-lab get pod server -o jsonpath='{.status.podIP}')
   echo $SERVER_IP
   kubectl -n enc-lab run client --image=curlimages/curl:8.11.1 \
     --overrides='{"spec":{"nodeName":"cp1"}}' --command -- \
     sh -c "while true; do curl -s -o /dev/null http://$SERVER_IP/secret-lab-path; sleep 1; done"
   kubectl -n enc-lab get pods -o wide
   ```

   Both pods are `Running`, `server` on worker1 and `client` on cp1. The client requests `/secret-lab-path` once a second. Nginx answers 404, which doesn't matter: we only want to see the request.

2. Note cp1's node IP; you need it on worker1:

   ```bash
   kubectl get node cp1 -o jsonpath='{.status.addresses[?(@.type=="InternalIP")].address}'; echo
   ```

## Capture without encryption

3. On **worker1**, install tcpdump if it's missing, and find the interface that faces cp1 (replace `<cp1-ip>`):

   ```bash
   sudo apt-get install -y tcpdump
   IF=$(ip -o route get <cp1-ip> | awk '{for(i=1;i<=NF;i++) if($i=="dev") print $(i+1)}')
   echo $IF
   ```

   It prints the VM's network interface, for example `enp0s1` or `ens3`.

4. Capture 20 seconds of Cilium's VXLAN tunnel traffic (UDP port 8472) and look for the path:

   ```bash
   sudo timeout 20 tcpdump -l -i $IF -nn -A 'udp port 8472' 2>/dev/null | grep -m3 'secret-lab-path'
   ```

   You see lines like `GET /secret-lab-path HTTP/1.1`. The tunnel wraps pod packets in UDP but doesn't encrypt them: anyone who can capture on the network between the nodes can read pod-to-pod traffic.

## Turn on WireGuard

5. On **cp1**, set the option in Cilium's ConfigMap and restart the agents so they read it. This is the manual method in Cilium's WireGuard documentation:

   ```bash
   kubectl -n kube-system patch configmap cilium-config --type merge -p '{"data":{"enable-wireguard":"true"}}'
   kubectl -n kube-system rollout restart daemonset/cilium
   kubectl -n kube-system rollout status daemonset/cilium --timeout=300s
   cilium status --wait
   ```

   (On a new cluster you'd set it at install time instead: `cilium install --set encryption.enabled=true --set encryption.type=wireguard`.)

6. Check the agents agree:

   ```bash
   kubectl -n kube-system exec ds/cilium -c cilium-agent -- cilium-dbg status | grep Encryption
   ```

   Expected: `Encryption: Wireguard [NodeEncryption: Disabled, cilium_wg0 (Pubkey: <...>, Port: 51871, Peers: 1)]`. Peers is the number of nodes minus one. Each node has made a key pair and shares its public key with the others through its CiliumNode object.

## Capture with encryption

7. On **worker1**, capture again:

   ```bash
   sudo timeout 20 tcpdump -l -i $IF -nn -A 'udp port 8472' 2>/dev/null | grep -c 'secret-lab-path'
   sudo timeout 10 tcpdump -i $IF -nn -c 5 'udp port 51871'
   ```

   The first command prints `0`: no readable request crosses the wire any more. The second shows UDP packets between the two node IPs on port 51871, WireGuard's port. In tunnel mode the pod packet is put in VXLAN first and the VXLAN packet is then encrypted by WireGuard.

8. Optional: capture on the WireGuard interface itself, which sees the packets before encryption (on the way out) and after decryption (on the way in):

   ```bash
   sudo timeout 10 tcpdump -l -i cilium_wg0 -nn -A 2>/dev/null | grep -m1 'secret-lab-path'
   ```

   The path is readable here. Encryption protects the traffic between nodes, not inside a node: anyone with root on a node still sees it.

## What it doesn't cover

- By default only pod-to-pod traffic is encrypted. Node-to-node traffic, such as the kubelet talking to the API server, is not; `encryption.nodeEncryption=true` (beta) adds it, and control-plane nodes opt out of it by default.
- Traffic between two pods on the same node never leaves the node and is not encrypted.
- WireGuard encrypts between nodes; it doesn't authenticate workloads to each other. That's what mutual TLS in a service mesh such as Istio adds: each workload gets its own certificate and identity.

## Check your work

- Before encryption, `GET /secret-lab-path` appeared in the capture on port 8472.
- `cilium-dbg status` showed `Encryption: Wireguard` with `Peers: 1`.
- After encryption, the 8472 capture counted `0` and packets appeared on port 51871.

## Clean up

On **cp1**, delete the lab namespace, then turn encryption off again so the cluster matches the other labs:

```bash
kubectl delete namespace enc-lab
rm -f enc-lab.yaml
kubectl -n kube-system patch configmap cilium-config --type merge -p '{"data":{"enable-wireguard":"false"}}'
kubectl -n kube-system rollout restart daemonset/cilium
kubectl -n kube-system rollout status daemonset/cilium --timeout=300s
cilium status --wait
kubectl -n kube-system exec ds/cilium -c cilium-agent -- cilium-dbg status | grep Encryption
```

The last command prints `Encryption: Disabled`.

## Troubleshooting

- **The first capture finds nothing.** Check the client is running (`kubectl -n enc-lab logs client` is empty when curl works; `kubectl -n enc-lab get pods -o wide`) and that `$IF` is set in the worker1 terminal. If your Cilium uses native routing instead of a tunnel, there's no port 8472: capture with `sudo timeout 20 tcpdump -l -i $IF -nn -A 'tcp port 80'` instead.
- **`Encryption: Disabled` after step 5.** The agents didn't restart, or the patch went to another ConfigMap. Check `kubectl -n kube-system get configmap cilium-config -o jsonpath='{.data.enable-wireguard}'` prints `true`, then restart the DaemonSet again.
- **Agents crash-loop after enabling.** The `wireguard` module is missing on that node. Run the check from "Before you start", then set the option back to `false` and restart.
- **`cilium upgrade` later turns encryption off.** The ConfigMap patch is overwritten by a Helm-based upgrade; pass `--set encryption.enabled=true --set encryption.type=wireguard` with the upgrade to keep it.
