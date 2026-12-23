"""The planned outline of CKA: Certified Kubernetes Administrator Exam Prep (wm-lms CB33-03).

Planned in a Claude session from the official CKA curriculum v1.37 (generator/inputs/exam-guides/<slug>.md, read
23 Dec 2026) and the current Kubernetes documentation. The owner chose (22 Dec) to have the content written in Claude
Code sessions, not by the paid API. The course fills the existing empty Coming-soon shell of the same slug. Run once
to write courses/<slug>.yaml and the lesson and lab meta files (re-running keeps keys by title; written work is never
retitled):

    python3 generator/inputs/outlines/cka-exam-prep.py

New shared lessons are k8s-admin.01 to .25 (registered in generator/inputs/k8s-shared.md, wm-content #72). The rest
reuses the wave-7 Kubernetes library: k8s-core.* (CB31), k8s-dev.* (CB34) and k8s-security.* (CB35), and core-exam.
A reused key whose meta.json is not on main yet (its course is still being planned) is left out with a note; run this
again once it lands, before the import.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tools.curriculum.core import validate_outline  # noqa: E402
from tools.curriculum.library import save_outline  # noqa: E402

SLUG = "cka-exam-prep"

WHERE = ("your practice cluster: the Ubuntu VMs cp1 (control plane), w1 and w2 (workers) made with Multipass on your "
         "computer; run kubectl on cp1")

PENDING: list[str] = []


def L(title, minutes, after, covers, show, exam, *, kind="course", ref=None, analogy=""):
    item = {"ref": ref, "kind": kind, "title": title, "minutes": minutes, "after": after, "covers": covers, "show": show, "exam": exam}
    if analogy:
        item["analogy"] = analogy
    return item


def N(ref, title, minutes, after, covers, show, exam, analogy=""):
    """A new shared library lesson (k8s-admin.*): written course-neutral (no course or exam framing in the script) so
    the other Kubernetes courses can reuse it; exam traps go in the reading text's "Exam tips"."""
    return L(title, minutes, after, covers, show, exam, kind="new", ref=ref, analogy=analogy)


def R(ref, title, exam=()):
    """A library lesson reused as written: its title, length and brief are the library's; only the exam tags are this
    course's. It keeps its one video (which names no course: wm-lms P10-41). None while its meta.json isn't on main."""
    mp = ROOT / "lessons" / ref / "meta.json"
    if not mp.exists():
        PENDING.append(ref)
        return None
    meta = json.loads(mp.read_text(encoding="utf-8"))
    assert meta["title"] == title, (ref, meta["title"])
    brief = meta.get("brief") or {}
    item = {"ref": ref, "kind": "reuse", "title": meta["title"], "minutes": meta["minutes"],
            **{k: brief[k] for k in ("after", "covers", "show", "analogy") if k in brief}, "exam": list(exam)}
    item.setdefault("after", meta["title"])
    if not meta.get("shared"):
        item.update(ref=None, key=ref, kind="course")
    return item


def LAB(title, after_lesson, minutes, steps, done_when, cleanup, *, where=WHERE, ui="5%", env="local"):
    return {"title": title, "env": env, "where": where, "ui_share": ui, "minutes": minutes, "after_lesson": after_lesson,
            "steps": steps, "done_when": done_when, "cleanup": cleanup}


CA, WS, SN, ST, TS = "CA", "WS", "SN", "ST", "TS"

S = []

# ------------------------------------------------------------------------------------------------ 1
S.append({
    "title": "Start here: the CKA exam and your practice cluster",
    "lessons": [
        L("The CKA exam: five domains, hands-on tasks, two hours", 6,
          "Explain how the Certified Kubernetes Administrator exam is delivered, scored and weighted, and how this course maps to its domains.",
          ["a performance-based exam: 15 to 20 tasks solved on real Kubernetes clusters from a command line, graded by the end state; pass mark 66%; 2 hours",
           "the five domains and weights (curriculum v1.37): Troubleshooting 30%, Cluster Architecture, Installation and Configuration 25%, Services and Networking 20%, Workloads and Scheduling 15%, Storage 10%",
           "based on Kubernetes v1.37; the environment follows each new minor release within about 4 to 8 weeks",
           "allowed in the exam browser: kubernetes.io/docs and the Kubernetes blog, helm.sh/docs and gateway-api.sigs.k8s.io; nothing else",
           "the price (US$445 at the time of writing) includes one retake and two simulator sessions; valid for 2 years; check the official page for current details",
           "each task gives an ssh command to its own host (kubectl already set up there): ssh, do the task, verify, exit back to the base system",
           "how the course sections, labs, quizzes and the final timed mini exam map to the domains"],
          "the five domains as a bar chart of weights, then the course path with each section lighting up its domain.", []),
        R("core-exam.05", "Hands-on (performance-based) exams: CKA, LFCS and lab tasks"),
        N("k8s-admin.01", "A practice cluster for administrators: kubeadm on three Multipass VMs", 6,
          "Plan and create the three Ubuntu VMs a real kubeadm cluster needs, and know when a throwaway kind cluster is enough.",
          ["why a real kubeadm cluster: installing, upgrading, backing up etcd and fixing nodes can't be practised on a managed service",
           "Multipass (free on Windows, macOS and Linux) launches Ubuntu LTS VMs: cp1 with 2 CPUs and 4 GB, w1 and w2 with 2 CPUs and 2 GB, 20 GB disks",
           "the VMs share a private network, so they reach each other by IP; add the names to /etc/hosts",
           "kind (Kubernetes in Docker) for quick, disposable practice of objects and kubectl, but not of kubeadm or node work",
           "saving money and time: stop the VMs when you're done (multipass stop --all), delete and relaunch when a lab breaks one",
           "a habit for every lab and exam task: note the host, do the task, verify, clean up"],
          "a laptop running cp1, w1 and w2 on a private network, with kind as a small box beside them for quick tests.", [CA],
          analogy="A training ground with real equipment: you learn to fly the plane, not just read about it."),
        R("k8s-dev.01", "kubectl at speed: imperative commands, dry-run YAML, kubectl explain and aliases", [CA, WS]),
        R("core-exam.03", "A 30-day study plan that works"),
    ],
    "labs": [
        LAB("Lab: Launch cp1, w1 and w2 and practise kubectl speed on kind", 4, 25,
            ["Install Multipass and launch three Ubuntu 24.04 VMs: cp1 (2 CPUs, 4 GB memory, 20 GB disk), w1 and w2 (2 CPUs, 2 GB, 20 GB).",
             "Find each VM's IP address with multipass list and add cp1, w1 and w2 to /etc/hosts on every VM; check with ping -c1 w1 from cp1.",
             "On your computer (or on cp1 with Docker installed), create a one-node kind cluster and point kubectl at it.",
             "Set up the speed kit: alias k=kubectl, Bash completion for k, export do='--dry-run=client -o yaml', and vim settings for two-space YAML.",
             "Generate a Deployment manifest imperatively with k create deployment web --image=nginx --replicas=2 $do > web.yaml, apply it and scale it to 3."],
            "multipass list shows cp1, w1 and w2 running; from cp1 ping -c1 w2 works; k get deploy web on the kind cluster shows 3/3 ready.",
            "Delete the kind cluster (kind delete cluster). Keep cp1, w1 and w2: the next section installs Kubernetes on them. Stop them with multipass stop --all between sessions."),
    ],
    "quiz": {"focus": [
        "How CKA tasks are graded",
        "The pass mark and exam length",
        "Which domain carries the most weight",
        "Which documentation sites are allowed",
        "Connecting to the task's own host before working",
        "Returning to the base host after a task",
        "Why a kubeadm cluster rather than kind for administrator practice",
        "Generating YAML with --dry-run=client -o yaml",
        "Finding a field with kubectl explain",
        "Planning study time by domain weight",
    ]},
})

# ------------------------------------------------------------------------------------------------ 2
S.append({
    "title": "The cluster from an administrator's view",
    "lessons": [
        R("k8s-core.01", "Kubernetes architecture: the control plane, nodes and the reconcile loop", [CA]),
        R("k8s-core.04", "Kubernetes objects and manifests: apiVersion, kind, metadata, spec and status", [CA]),
        R("k8s-core.05", "Imperative vs declarative: kubectl create, apply, diff and server-side apply", [CA]),
        R("k8s-core.06", "Namespaces, labels, selectors and annotations", [CA, WS]),
        R("k8s-core.03", "kubectl essentials: contexts, get, describe, explain and logs", [CA, TS]),
    ],
    "labs": [],
    "quiz": {"focus": [
        "What each control plane component does",
        "What the kubelet and kube-proxy do on a node",
        "The reconcile loop: desired and observed state",
        "spec and status in a manifest",
        "kubectl create versus apply",
        "kubectl diff before a change",
        "Selecting objects by label",
        "Namespaced and cluster-scoped resources",
        "Switching and checking the current context",
        "Reading an object with describe and -o yaml",
    ]},
})

# ------------------------------------------------------------------------------------------------ 3
S.append({
    "title": "Installing a cluster with kubeadm",
    "lessons": [
        N("k8s-admin.02", "Preparing nodes for kubeadm: containerd, cgroup v2, kernel modules, sysctls and swap", 7,
          "Prepare an Ubuntu node so kubeadm's preflight checks pass: container runtime, cgroup driver, kernel modules, sysctls and swap.",
          ["requirements: 2 CPUs and 2 GB for a control plane node, unique hostnames, MAC addresses and product_uuid, the needed ports open (6443, 2379-2380, 10250, 10257, 10259, 30000-32767)",
           "load the overlay and br_netfilter modules and make them persistent in /etc/modules-load.d/",
           "sysctls net.ipv4.ip_forward=1 (and the bridge-nf-call settings some CNI plugins need) in /etc/sysctl.d/, applied with sysctl --system",
           "containerd as the CRI runtime: generate config.toml, set SystemdCgroup = true so containerd and the kubelet both use the systemd cgroup driver, restart containerd",
           "cgroup v2 is required by default since v1.35 (the kubelet's failCgroupV1); check with stat -fc %T /sys/fs/cgroup",
           "swap: kubeadm's preflight fails while swap is on unless the kubelet is configured for it; the simple path is swapoff -a and removing it from /etc/fstab",
           "verify with crictl info and by letting kubeadm's preflight checks run"],
          "a node checklist ticking green line by line: modules, sysctls, containerd, systemd cgroup driver, cgroup v2, swap off.", [CA],
          analogy="Preparing a building site: power, water and level ground before the crane arrives."),
        N("k8s-admin.03", "Installing kubeadm, kubelet and kubectl from the pkgs.k8s.io repositories", 6,
          "Install a chosen Kubernetes minor version of kubeadm, kubelet and kubectl from the community package repositories and hold them.",
          ["the community repositories pkgs.k8s.io replaced the old Google-hosted apt and yum repositories; there is one repository per minor version",
           "adding the signing key and the v1.NN repository line on Ubuntu (apt) and the equivalent repo file on RHEL-family systems (dnf)",
           "installing a specific patch version, and apt-mark hold so an ordinary upgrade doesn't move the cluster",
           "the kubelet restarts in a loop until kubeadm init or join gives it a configuration: that's expected",
           "version skew: kubelet may be up to three minor versions older than the API server, never newer; kubectl within one minor version",
           "checking with kubeadm version, kubelet --version and kubectl version --client"],
          "a terminal adding the v1.37 repository, installing the three packages and holding them, then a version skew diagram.", [CA]),
        N("k8s-admin.04", "kubeadm init: the configuration file, control plane static Pods and the admin kubeconfig", 7,
          "Create a control plane with kubeadm init, using flags or a configuration file, and know what it writes to the node.",
          ["kubeadm init phases in order: preflight, certs, kubeconfig, kubelet-start, control-plane, etcd, upload-config, bootstrap-token, addons",
           "common settings: --pod-network-cidr (must match the CNI plugin), --apiserver-advertise-address, --control-plane-endpoint for a later HA cluster, --kubernetes-version",
           "a kubeadm configuration file (InitConfiguration and ClusterConfiguration, kubeadm.k8s.io/v1beta4) and kubeadm config print init-defaults",
           "what it writes: /etc/kubernetes/pki, the kubeconfig files (admin.conf, super-admin.conf, controller-manager.conf, scheduler.conf, kubelet.conf) and the static Pod manifests in /etc/kubernetes/manifests",
           "copying admin.conf to ~/.kube/config so kubectl works, and why super-admin.conf is kept aside",
           "the node stays NotReady and CoreDNS Pending until a CNI plugin is installed",
           "kubeadm reset to start again cleanly"],
          "kubeadm init's phases scrolling past, then a tree of /etc/kubernetes with the pki folder, kubeconfig files and manifests.", [CA]),
        N("k8s-admin.05", "Installing a CNI plugin and joining worker nodes with kubeadm join", 6,
          "Install a CNI plugin so the cluster network comes up, then join worker nodes and check they are Ready.",
          ["choosing a CNI plugin (Calico, Cilium, Flannel): Pod CIDR, NetworkPolicy support, how it's installed (manifest, operator or Helm)",
           "after the plugin's Pods run, nodes turn Ready and CoreDNS starts",
           "kubeadm join: the API server endpoint, a bootstrap token and --discovery-token-ca-cert-hash",
           "tokens expire after 24 hours: kubeadm token create --print-join-command prints a fresh join command",
           "labelling workers (node-role.kubernetes.io/worker) is optional and only cosmetic",
           "checking with kubectl get nodes -o wide and kubectl get pods -n kube-system"],
          "a cluster diagram where nodes turn from NotReady to Ready as the CNI Pods start, then w1 and w2 joining with a token.", [CA]),
        N("k8s-admin.06", "Extension interfaces: the CRI, CNI and CSI and what plugs into each", 6,
          "Explain the three plug-in interfaces Kubernetes uses for runtimes, networking and storage, and find which plug-in a cluster uses.",
          ["the CRI (Container Runtime Interface): the kubelet talks gRPC to containerd or CRI-O over a socket; crictl speaks the same API",
           "the CNI (Container Network Interface): the runtime calls the plug-in binaries in /opt/cni/bin with the configuration in /etc/cni/net.d to wire each Pod",
           "the CSI (Container Storage Interface): a driver (controller plus node plug-in) lets volumes be created, attached and mounted; CSIDriver objects and StorageClass provisioners",
           "why interfaces: Kubernetes core stays small, vendors ship plug-ins on their own schedule",
           "finding them in a cluster: crictl info and the kubelet's --container-runtime-endpoint, ls /etc/cni/net.d, kubectl get csidrivers",
           "other extension points in passing: device plug-ins and DRA, admission webhooks, CRDs and the aggregation layer"],
          "the kubelet in the middle with three sockets labelled CRI, CNI and CSI, and containerd, Calico and a CSI driver plugging in.", [CA],
          analogy="Standard sockets on a wall: any appliance with the right plug works, whoever made it."),
        N("k8s-admin.07", "Static Pods and the kubelet: the manifests directory, kubelet configuration and mirror Pods", 6,
          "Create, change and remove static Pods, and find and edit the kubelet's configuration on a node.",
          ["static Pods are run by the kubelet from files in staticPodPath (default /etc/kubernetes/manifests), not by the scheduler",
           "the API server shows a read-only mirror Pod named <name>-<node>; deleting it with kubectl does nothing lasting",
           "the control plane itself runs as static Pods on kubeadm clusters: editing a manifest restarts that component",
           "the kubelet's configuration: /var/lib/kubelet/config.yaml (KubeletConfiguration), flags in /var/lib/kubelet/kubeadm-flags.env, the systemd drop-in",
           "since v1.37 static Pods can't reference Secrets, ConfigMaps or service accounts",
           "after changing the kubelet configuration: systemctl daemon-reload and restart kubelet, then check systemctl status kubelet"],
          "a file dropped into /etc/kubernetes/manifests and a Pod appearing on the node, then its mirror in kubectl get pods.", [CA, TS]),
    ],
    "labs": [
        LAB("Lab: Build a three-node cluster with kubeadm", 5, 45,
            ["On cp1, w1 and w2: load overlay and br_netfilter, set net.ipv4.ip_forward=1, install containerd with SystemdCgroup = true, and turn swap off persistently.",
             "Add the pkgs.k8s.io repository for v1.36 on all three VMs, install kubeadm, kubelet and kubectl at the same v1.36 patch version and hold them (the upgrade lab moves the cluster to v1.37).",
             "On cp1 run kubeadm init with --pod-network-cidr=192.168.0.0/16 and the VM's address as --apiserver-advertise-address; copy admin.conf to ~/.kube/config.",
             "Install Calico (its operator and custom resources, using the same Pod CIDR) and wait for the calico-system Pods and CoreDNS to run.",
             "Print a join command with kubeadm token create --print-join-command and join w1 and w2.",
             "Run a test Deployment of three nginx Pods and check they spread over w1 and w2."],
            "kubectl get nodes shows cp1, w1 and w2 Ready at v1.36; kubectl get pods -A shows the control plane, Calico and CoreDNS Pods Running; the test Pods run on both workers.",
            "Delete the test Deployment. Keep the cluster: every later lab uses it. Stop the VMs with multipass stop --all between sessions."),
        LAB("Lab: Static Pods and the kubelet's configuration", 6, 20,
            ["On w1, find the kubelet's staticPodPath in /var/lib/kubelet/config.yaml.",
             "Write a static Pod manifest for a busybox Pod named static-web that runs sleep 3600 into that directory.",
             "From cp1, find its mirror Pod, try to delete it with kubectl and watch it come back.",
             "Change the static Pod's image tag in the file and confirm the kubelet recreates it; then remove the file and confirm it's gone."],
            "While the file exists, kubectl get pod static-web-w1 shows Running and survives a kubectl delete; after the file is removed, the Pod is gone within a minute.",
            "Make sure the manifest file is removed from w1."),
    ],
    "quiz": {"focus": [
        "Kernel modules and sysctls kubeadm expects",
        "Matching the cgroup driver of containerd and the kubelet",
        "cgroup v2 on current Kubernetes",
        "Swap and kubeadm's preflight checks",
        "Installing a chosen version from pkgs.k8s.io and holding it",
        "Kubelet and API server version skew",
        "What kubeadm init writes under /etc/kubernetes",
        "Why nodes are NotReady before a CNI plugin",
        "Getting a fresh kubeadm join command",
        "Static Pods and mirror Pods",
    ]},
})

# ------------------------------------------------------------------------------------------------ 4
S.append({
    "title": "Cluster lifecycle: upgrades, etcd, certificates and high availability",
    "lessons": [
        R("k8s-core.34", "Upgrades and deprecated APIs: living with the Kubernetes release cycle", [CA]),
        N("k8s-admin.08", "Upgrading a kubeadm cluster: control plane first, then each node", 8,
          "Upgrade a kubeadm cluster one minor version: the first control plane node, other control plane nodes, then each worker, without losing workloads.",
          ["one minor version at a time (v1.36 to v1.37), never skipping one; read the release notes and check for removed APIs first",
           "switch the package repository to the new minor version, then upgrade the kubeadm package first",
           "kubeadm upgrade plan shows the target versions; kubeadm upgrade apply v1.37.x on the first control plane node; kubeadm upgrade node on the others",
           "drain the node (kubectl drain --ignore-daemonsets), upgrade the kubelet and kubectl packages, systemctl daemon-reload and restart kubelet, then kubectl uncordon",
           "workers: drain from the control plane, kubeadm upgrade node on the worker, upgrade kubelet and kubectl, restart, uncordon",
           "kubeadm renews the control plane certificates during an upgrade",
           "checking: kubectl get nodes shows the new version node by node; the CNI plugin may need its own upgrade"],
          "a cluster diagram where cp1, then w1, then w2 move from v1.36 to v1.37, each drained, upgraded and uncordoned in turn.", [CA],
          analogy="Changing the tyres on a bus one wheel at a time, with the passengers moved to the other side first."),
        N("k8s-admin.09", "Backing up and restoring etcd: etcdctl snapshot save and etcdutl snapshot restore", 8,
          "Take an etcd snapshot on a kubeadm cluster, check it, and restore the cluster's state from it.",
          ["etcd holds every object in the cluster; a snapshot is the backup that matters (with the PKI files)",
           "finding the endpoint and certificates in /etc/kubernetes/manifests/etcd.yaml: --listen-client-urls, --cert-file, --key-file, --trusted-ca-file",
           "etcdctl --endpoints=https://127.0.0.1:2379 --cacert --cert --key snapshot save /path/snap.db",
           "etcdutl snapshot status and snapshot restore --data-dir /var/lib/etcd-restore (etcdctl snapshot restore is deprecated)",
           "pointing the etcd static Pod at the restored directory: change the hostPath volume for the data dir in etcd.yaml and wait for etcd and the API server to come back",
           "stopping writers during a restore, and why the restored cluster forgets everything created after the snapshot",
           "on managed services you don't touch etcd; backups there are a provider or tool feature (such as Velero)"],
          "etcd as a vault in the control plane, a snapshot file copied out, then a restore swapping the data directory under the etcd Pod.", [CA, TS],
          analogy="A save point in a game: you can only go back to where you last saved."),
        N("k8s-admin.10", "Cluster certificates: the kubeadm PKI, checking expiry and renewing", 6,
          "Find the certificates a kubeadm cluster uses, check when they expire and renew them.",
          ["the PKI in /etc/kubernetes/pki: the cluster CA, API server, kubelet client, front-proxy, and etcd's own CA and certificates",
           "client certificates also live inside kubeconfig files (admin.conf, controller-manager.conf, scheduler.conf)",
           "kubeadm certs check-expiration: one year for most certificates, ten years for the CAs",
           "kubeadm certs renew all (or one certificate), then restart the control plane static Pods so they load them",
           "the kubelet rotates its own client certificate automatically; serving certificates need rotateServerCertificates and CSR approval",
           "reading any certificate with openssl x509 -in FILE -noout -text: subject, issuer, SANs and dates"],
          "a list of certificates with expiry bars, one turning red, then kubeadm certs renew resetting it.", [CA, TS]),
        N("k8s-admin.11", "A highly available control plane: stacked or external etcd, a load-balanced endpoint and joining control plane nodes", 7,
          "Design and build a highly available control plane with kubeadm and explain what keeps working when a node fails.",
          ["why HA: one control plane node is a single point of failure for changes, scheduling and self-healing",
           "stacked etcd (an etcd member on each control plane node) versus an external etcd cluster: trade-offs",
           "etcd needs a majority (quorum): three or five members, and what losing one or two means",
           "a stable --control-plane-endpoint (a load balancer or a virtual IP with kube-vip or keepalived and HAProxy) set at kubeadm init",
           "joining control plane nodes: kubeadm init --upload-certs, then kubeadm join ... --control-plane --certificate-key",
           "the scheduler and controller manager use leader election: only one is active; checking Lease objects in kube-system",
           "checking member health with etcdctl member list and endpoint health"],
          "three control plane nodes behind a load balancer, each with an etcd member, one failing while the others keep quorum.", [CA]),
        R("k8s-core.28", "Disruptions and graceful shutdown: PodDisruptionBudgets, drains and termination", [CA, WS]),
    ],
    "labs": [
        LAB("Lab: Upgrade the cluster from v1.36 to v1.37", 2, 40,
            ["Check the current versions with kubectl get nodes and kubeadm version, and run a 3-replica nginx Deployment with a PodDisruptionBudget of minAvailable 2.",
             "On cp1, switch the pkgs.k8s.io repository to v1.37, upgrade kubeadm, run kubeadm upgrade plan and then kubeadm upgrade apply for the latest v1.37 patch.",
             "Drain cp1, upgrade kubelet and kubectl, restart the kubelet and uncordon cp1.",
             "For w1 then w2: drain from cp1, switch the repository and upgrade kubeadm on the worker, run kubeadm upgrade node, upgrade kubelet and kubectl, restart and uncordon."],
            "kubectl get nodes shows all three nodes Ready at v1.37.x; the nginx Deployment kept at least 2 ready Pods throughout (kubectl get pdb shows no violations).",
            "Delete the test Deployment and PodDisruptionBudget. Keep the cluster at v1.37."),
        LAB("Lab: Back up etcd, break the cluster, restore it", 3, 35,
            ["Create a namespace before-backup with a ConfigMap in it.",
             "On cp1, read the etcd endpoint and certificate paths from /etc/kubernetes/manifests/etcd.yaml and save a snapshot to /opt/backup/etcd-snap.db with etcdctl; check it with etcdutl snapshot status.",
             "Create a second namespace after-backup, then restore the snapshot with etcdutl snapshot restore into /var/lib/etcd-restore.",
             "Edit the etcd manifest's data hostPath to /var/lib/etcd-restore and wait for the API server to answer again.",
             "Check kubeadm certs check-expiration and note the date your certificates expire."],
            "/opt/backup/etcd-snap.db exists; after the restore, kubectl get ns shows before-backup but not after-backup, and all nodes are Ready.",
            "Keep the backup file. Leave the cluster on the restored data directory (it is the cluster now)."),
    ],
    "quiz": {"focus": [
        "Upgrade order: kubeadm, control plane, then kubelets",
        "Skipping minor versions",
        "kubeadm upgrade apply versus kubeadm upgrade node",
        "Draining a node with DaemonSets",
        "PodDisruptionBudgets during drains",
        "Finding etcd's certificates for etcdctl",
        "Restoring a snapshot and pointing etcd at it",
        "Checking and renewing certificates with kubeadm",
        "etcd quorum in an HA control plane",
        "The control plane endpoint for HA",
    ]},
})

# ------------------------------------------------------------------------------------------------ 5
S.append({
    "title": "Access control: RBAC, service accounts and admission",
    "lessons": [
        R("k8s-security.14", "RBAC in practice: Roles, ClusterRoles, bindings and kubectl auth can-i", [CA]),
        R("k8s-security.15", "Service accounts with care: default accounts, token automount and bound tokens", [CA]),
        R("k8s-security.17", "Giving a user access with a CertificateSigningRequest and a kubeconfig", [CA]),
        N("k8s-admin.12", "Pod admission: admission controllers and Pod Security Admission", 6,
          "Explain what admission controllers do to a request, and enforce Pod Security Standards on a namespace with Pod Security Admission.",
          ["the path of a request: authentication, authorization, mutating admission, schema validation, validating admission, then etcd",
           "built-in admission plug-ins turned on by default (NamespaceLifecycle, LimitRanger, ServiceAccount, DefaultStorageClass, ResourceQuota, PodSecurity and others) and --enable-admission-plugins in the API server manifest",
           "Pod Security Standards: privileged, baseline and restricted",
           "Pod Security Admission labels on a namespace: pod-security.kubernetes.io/enforce, audit and warn, with an optional version",
           "what a rejected Pod and a warning look like; Deployments are admitted but their Pods are refused",
           "dynamic admission in one line: webhooks and ValidatingAdmissionPolicy with CEL"],
          "a request travelling through the admission chain, then a namespace label set to restricted refusing a privileged Pod.", [CA, WS]),
    ],
    "labs": [
        LAB("Lab: A user, a service account and least-privilege RBAC", 4, 30,
            ["Create a private key and a CertificateSigningRequest for a user jane in group dev, approve it with kubectl certificate approve and extract the signed certificate.",
             "Add jane to a kubeconfig file with a context dev-jane for the namespace dev.",
             "Create a Role that lets jane get, list, create and delete Pods and Deployments in dev, and bind it to jane.",
             "Create a service account reporter in dev with a ClusterRole that can only list nodes, bound with a ClusterRoleBinding.",
             "Label namespace dev with pod-security.kubernetes.io/enforce=baseline and try to run a privileged Pod there."],
            "kubectl auth can-i create deployments -n dev --as jane says yes and kubectl auth can-i delete nodes --as jane says no; kubectl auth can-i list nodes --as system:serviceaccount:dev:reporter says yes; the privileged Pod is refused.",
            "Delete the namespace dev, the ClusterRole and ClusterRoleBinding, the CSR object and jane's files."),
    ],
    "quiz": {"focus": [
        "Role versus ClusterRole",
        "RoleBinding to a ClusterRole",
        "Checking permissions with kubectl auth can-i --as",
        "A service account's username in RBAC",
        "Approving a CertificateSigningRequest",
        "Building a kubeconfig context for a user",
        "Turning off token automount",
        "The order of authentication, authorization and admission",
        "Pod Security Admission enforce and warn labels",
        "What baseline and restricted refuse",
    ]},
})

# ------------------------------------------------------------------------------------------------ 6
S.append({
    "title": "Helm, Kustomize, CRDs and operators",
    "lessons": [
        R("k8s-core.29", "Helm basics: charts, values, releases and rollbacks", [CA]),
        R("k8s-dev.10", "Deploying existing charts with Helm: repositories, values, upgrade, rollback and template", [CA]),
        R("k8s-core.30", "Kustomize basics: bases, overlays and patches", [CA]),
        R("k8s-dev.11", "Kustomize in depth: overlays, patches, image overrides and generators", [CA]),
        R("k8s-core.33", "Extending Kubernetes: CustomResourceDefinitions and operators", [CA]),
    ],
    "labs": [
        LAB("Lab: Install cluster components with Helm and Kustomize, and an operator", 6, 35,
            ["Install Helm on cp1. Add the metrics-server chart repository and install metrics-server into kube-system with a values file that adds --kubelet-insecure-tls (lab clusters only).",
             "Check kubectl top nodes works, then helm upgrade with a changed replica count and helm rollback to revision 1.",
             "Write a Kustomize base for a small nginx Deployment and Service, and a prod overlay that sets 3 replicas, a namePrefix and a label; apply it with kubectl apply -k.",
             "Install cert-manager from its release manifest or Helm chart, list its CRDs with kubectl get crd, and create a self-signed Issuer and a Certificate.",
             "Find the Secret the operator created for the Certificate."],
            "helm list -n kube-system shows metrics-server at revision 3 (after the rollback); kubectl top nodes prints usage; kubectl get deploy shows the prod-prefixed Deployment with 3 replicas; kubectl get certificate shows READY True.",
            "Delete the Kustomize resources (kubectl delete -k) and the test Certificate and Issuer. Keep metrics-server (later labs use it); uninstall cert-manager if memory is short."),
    ],
    "quiz": {"focus": [
        "Chart, release and revision in Helm",
        "Overriding values with -f and --set",
        "Installing into a namespace that doesn't exist yet",
        "helm rollback and helm history",
        "Rendering a chart without installing it",
        "kustomization.yaml resources and patches",
        "kubectl apply -k versus kubectl kustomize",
        "What a CRD adds to the API",
        "How an operator reconciles a custom resource",
        "Finding the custom resources a cluster offers",
    ]},
})

# ------------------------------------------------------------------------------------------------ 7
S.append({
    "title": "Workloads: deployments, configuration and self-healing",
    "lessons": [
        R("k8s-core.12", "ReplicaSets and Deployments: keeping the right number of Pods running", [WS]),
        R("k8s-core.13", "Rolling updates and rollbacks with Deployments", [WS]),
        R("k8s-core.22", "ConfigMaps and Secrets: configuring applications", [WS]),
        R("k8s-dev.15", "ConfigMaps and Secrets in depth: envFrom, keys as files, updates and immutable objects", [WS]),
        R("k8s-core.14", "DaemonSets: one Pod on every node", [WS]),
        R("k8s-core.16", "StatefulSets: stable names and storage for stateful apps", [WS]),
        R("k8s-core.10", "Health checks: liveness, readiness and startup probes", [WS]),
    ],
    "labs": [
        LAB("Lab: Roll out, roll back and configure an application", 5, 30,
            ["Create a Deployment api with image nginx:1.27, 4 replicas, maxSurge 1 and maxUnavailable 0, and record a change cause annotation.",
             "Update the image to nginx:1.28, watch the rollout, then update to a tag that doesn't exist and see the rollout stall.",
             "Roll back with kubectl rollout undo --to-revision and check the history.",
             "Create a ConfigMap from literals and a Secret from a file; give the Deployment one environment variable from each and mount the ConfigMap as a volume.",
             "Add a readiness probe on / port 80 and a DaemonSet that runs a busybox log agent on every node, workers and control plane included (add a toleration for the control plane taint)."],
            "kubectl rollout history deploy/api shows at least 3 revisions and the running image is nginx:1.28; kubectl exec into a Pod shows both variables and the mounted file; the DaemonSet shows 3 desired and 3 ready.",
            "Delete the Deployment, ConfigMap, Secret and DaemonSet."),
    ],
    "quiz": {"focus": [
        "How a Deployment uses ReplicaSets",
        "maxSurge and maxUnavailable",
        "Rolling back to a chosen revision",
        "Spotting a stalled rollout",
        "ConfigMap values as variables versus files",
        "Updating a mounted ConfigMap",
        "Running a DaemonSet Pod on control plane nodes",
        "Stable identities in a StatefulSet",
        "Readiness versus liveness probes",
        "Self-healing when a node fails",
    ]},
})

# ------------------------------------------------------------------------------------------------ 8
S.append({
    "title": "Resources, autoscaling and scheduling",
    "lessons": [
        R("k8s-core.11", "Resource requests, limits and QoS classes", [WS]),
        R("k8s-dev.16", "ResourceQuota and LimitRange: namespace budgets and defaults", [WS]),
        R("k8s-core.27", "Autoscaling: the Metrics API, HorizontalPodAutoscaler, VerticalPodAutoscaler and node autoscaling", [WS]),
        R("k8s-core.25", "How the scheduler places Pods: nodeSelector, node affinity and Pod affinity", [WS]),
        R("k8s-core.26", "Taints, tolerations, topology spread constraints and Pod priority", [WS]),
    ],
    "labs": [
        LAB("Lab: Quotas, an autoscaler and scheduling rules", 6, 35,
            ["Create a namespace team-a with a LimitRange (default request 100m CPU and 128Mi, default limit 250m and 256Mi) and a ResourceQuota of 2 CPU, 2Gi and 10 Pods.",
             "Deploy php-apache (registry.k8s.io/hpa-example) with a CPU request of 200m and an autoscaling/v2 HorizontalPodAutoscaler for 50% CPU between 1 and 5 replicas; generate load with a busybox loop and watch it scale.",
             "Label w1 disktype=ssd and schedule a Deployment only to it with required node affinity.",
             "Taint w2 with dedicated=batch:NoSchedule and run a Pod that tolerates it with a nodeSelector for w2.",
             "Spread a 4-replica Deployment evenly across nodes with a topology spread constraint on kubernetes.io/hostname."],
            "kubectl get hpa shows more than 1 replica under load; kubectl describe quota -n team-a shows usage; the affinity Pods run only on w1, the tolerating Pod on w2, and the spread Deployment has 2 Pods on each worker.",
            "Delete namespace team-a and the test workloads; remove the label from w1 (kubectl label node w1 disktype-) and the taint from w2 (kubectl taint node w2 dedicated-)."),
    ],
    "quiz": {"focus": [
        "Requests versus limits",
        "QoS classes and eviction order",
        "LimitRange defaults",
        "A ResourceQuota blocking new Pods",
        "What an HPA needs to work",
        "autoscaling/v2 metrics and behavior",
        "Required versus preferred node affinity",
        "Taint effects",
        "Topology spread constraints",
        "Priority and preemption",
    ]},
})

# ------------------------------------------------------------------------------------------------ 9
S.append({
    "title": "Pod networking, Services and CoreDNS",
    "lessons": [
        R("k8s-core.17", "The Kubernetes network model: Pod IPs, CNI plugins and kube-proxy", [SN]),
        N("k8s-admin.13", "The Pod network in depth: CNI plugins, routes, overlays and Pod-to-Pod traffic across nodes", 7,
          "Trace a packet from a Pod on one node to a Pod on another, and find where a CNI plugin configures each hop.",
          ["the model again: every Pod gets its own IP and reaches every other Pod without NAT",
           "on the node: the Pod's network namespace, a veth pair to the host, and a route or bridge the CNI plugin sets up",
           "between nodes: routed (BGP with Calico, native routing with Cilium) or an overlay (VXLAN or Geneve encapsulation)",
           "the Pod CIDR per node (kubectl get node -o jsonpath='{.spec.podCIDR}' or the plug-in's IP pools) and why it must not overlap the node or Service ranges",
           "inspecting: ip addr and ip route on the node, crictl inspectp for a Pod's network namespace, the plug-in's own CLI",
           "eBPF data planes can replace kube-proxy entirely (Cilium kube-proxy replacement)"],
          "two nodes, a Pod on each, and a packet travelling Pod → veth → node routing table → tunnel or route → other node → Pod.", [SN, TS]),
        R("k8s-core.18", "Services: ClusterIP, NodePort, LoadBalancer and headless", [SN]),
        N("k8s-admin.14", "Services under the hood: EndpointSlices, kube-proxy modes and ExternalName Services", 7,
          "Explain how a Service's virtual IP reaches Pods: EndpointSlices, kube-proxy's modes and the rules they write, and when a Service has no endpoints.",
          ["selectors fill EndpointSlices with the ready Pods' IPs and ports; a Service with no selector needs EndpointSlices you manage (the old Endpoints API is deprecated)",
           "kube-proxy runs on every node (a DaemonSet on kubeadm clusters) and turns Services into packet rules",
           "modes: iptables (the default), nftables (stable since v1.33), IPVS (deprecated in v1.37), checked in the kube-proxy ConfigMap",
           "the Service CIDR (--service-cluster-ip-range) and NodePort range 30000-32767",
           "externalTrafficPolicy Local versus Cluster, and sessionAffinity",
           "ExternalName Services as DNS aliases, and LoadBalancer Services needing a cloud or MetalLB on bare metal"],
          "a Service IP fanning out to three Pod IPs listed in an EndpointSlice, with kube-proxy writing rules on each node.", [SN, TS]),
        R("k8s-core.19", "DNS and service discovery with CoreDNS", [SN]),
        N("k8s-admin.15", "CoreDNS in depth: DNS names, the Corefile, Pod DNS policies and fixing DNS", 6,
          "Resolve Services and Pods by name, read and change the CoreDNS configuration, and fix common DNS failures.",
          ["names: <service>.<namespace>.svc.cluster.local, headless Service records for each Pod, and Pod A records by dashed IP",
           "a Pod's /etc/resolv.conf: the kube-dns Service IP, the search list and ndots:5",
           "CoreDNS runs as a Deployment behind the kube-dns Service in kube-system; its Corefile lives in the coredns ConfigMap (kubernetes, forward, cache plug-ins)",
           "dnsPolicy (ClusterFirst, Default, None) and dnsConfig on a Pod",
           "testing with a busybox or dnsutils Pod: nslookup kubernetes.default",
           "common failures: CoreDNS Pods not running, a broken Corefile edit, a NetworkPolicy blocking port 53, an upstream forwarder unreachable"],
          "a Pod asking 'web.shop' and the query travelling through resolv.conf's search list to CoreDNS and back with a ClusterIP.", [SN, TS]),
    ],
    "labs": [
        LAB("Lab: Services, EndpointSlices and DNS on your cluster", 6, 30,
            ["Run a 3-replica Deployment web (nginx) and expose it as a ClusterIP Service on port 80, then as a NodePort Service on port 30080.",
             "List the Service's EndpointSlice and scale the Deployment to see the endpoints change; check kube-proxy's mode in its ConfigMap.",
             "Create a headless Service for the same Pods and compare nslookup answers for both Services from a busybox Pod.",
             "Resolve web.default.svc.cluster.local and a Pod's dashed-IP name; read /etc/resolv.conf in the Pod.",
             "Add a log line to the CoreDNS Corefile (the log plug-in), roll out CoreDNS and watch a query appear in its logs."],
            "curl http://<w1-ip>:30080 returns the nginx page; nslookup of the headless Service returns 3 Pod IPs and of the ClusterIP Service one IP; kubectl logs -n kube-system -l k8s-app=kube-dns shows your query.",
            "Delete the Deployment and Services, and remove the log line from the Corefile."),
    ],
    "quiz": {"focus": [
        "Pod-to-Pod traffic across nodes",
        "Overlay versus routed Pod networks",
        "What fills an EndpointSlice",
        "A Service with no endpoints",
        "kube-proxy modes on current Kubernetes",
        "NodePort range and externalTrafficPolicy",
        "Headless Service DNS answers",
        "The full DNS name of a Service",
        "Where the Corefile lives",
        "Testing DNS from inside a Pod",
    ]},
})

# ------------------------------------------------------------------------------------------------ 10
S.append({
    "title": "Ingress, the Gateway API and Network Policies",
    "lessons": [
        R("k8s-core.20", "Ingress and Ingress controllers, and the retirement of Ingress NGINX", [SN]),
        R("k8s-dev.18", "Ingress rules in depth: hosts, paths, pathType, ingressClassName and default backends", [SN]),
        R("k8s-core.21", "Gateway API basics: GatewayClass, Gateway and HTTPRoute", [SN]),
        N("k8s-admin.16", "The Gateway API in practice: installing an implementation, listeners, hostnames and attaching routes", 7,
          "Install the Gateway API CRDs and an implementation, create a Gateway with listeners, and attach HTTPRoutes to it from other namespaces.",
          ["the CRDs come from the Gateway API project (standard channel), separately from Kubernetes; implementations include Envoy Gateway, NGINX Gateway Fabric, Cilium, Istio and cloud gateways",
           "roles: the infrastructure provider owns GatewayClass, the cluster operator owns Gateway, application teams own routes",
           "a Gateway's listeners: name, protocol, port, hostname and allowedRoutes (Same, All, or a namespace selector)",
           "an HTTPRoute's parentRefs (with sectionName for one listener), hostnames and backendRefs to Services",
           "reading status: Accepted and Programmed conditions on the Gateway, Accepted and ResolvedRefs on routes",
           "the Gateway's address: a LoadBalancer Service, or a NodePort in a lab"],
          "a GatewayClass, one Gateway with two listeners, and HTTPRoutes from two namespaces attaching to it, each showing its status conditions.", [SN]),
        N("k8s-admin.17", "Gateway API traffic management: matching, traffic splitting, redirects, TLS and ReferenceGrants", 7,
          "Write HTTPRoute rules that match paths and headers, split traffic by weight, redirect and rewrite, terminate TLS on a Gateway, and allow cross-namespace references.",
          ["matches: path (Exact, PathPrefix, RegularExpression), headers, query parameters and methods; the most specific match wins",
           "weighted backendRefs for canary releases (90 and 10)",
           "filters: RequestRedirect (http to https), URLRewrite, RequestHeaderModifier and RequestMirror",
           "TLS on a listener: protocol HTTPS, tls.mode Terminate and certificateRefs to a Secret of type kubernetes.io/tls",
           "ReferenceGrant: a route or Gateway referring to a Service or Secret in another namespace needs the owner namespace's permission",
           "other route kinds in passing: GRPCRoute (standard), TLSRoute, TCPRoute and UDPRoute"],
          "an HTTPRoute splitting 90/10 between v1 and v2 Services, a redirect from port 80 to 443, and a ReferenceGrant unlocking a Secret in another namespace.", [SN]),
        N("k8s-admin.25", "Moving from Ingress to the Gateway API: ingress2gateway and running both side by side", 6,
          "Plan a move from Ingress resources to the Gateway API: map the fields, convert with ingress2gateway, run both at once and cut over.",
          ["why now: Ingress NGINX was retired in March 2026 (no more releases or security fixes); the Ingress API itself stays",
           "field mapping: IngressClass to GatewayClass, host and path rules to HTTPRoute hostnames and matches, tls to a listener's certificateRefs",
           "controller annotations (rewrites, redirects) become HTTPRoute filters; some have no equivalent and need the implementation's own policy",
           "ingress2gateway print reads Ingress resources from the cluster or a file and prints Gateway API resources",
           "running both: a new Gateway with its own address, test it, then move DNS; keep the old controller until traffic stops",
           "checking: curl with a Host header against each address, and route status conditions"],
          "an Ingress on the left converted field by field into a Gateway and HTTPRoute on the right, then DNS moving from the old address to the new one.", [SN]),
        R("k8s-security.06", "NetworkPolicy fundamentals: default deny, selectors and how policies add up", [SN]),
    ],
    "labs": [
        LAB("Lab: Route traffic with the Gateway API and lock it down with NetworkPolicies", 5, 40,
            ["Install the Gateway API standard-channel CRDs and NGINX Gateway Fabric (or Envoy Gateway) with Helm, exposed with a NodePort.",
             "Create a Gateway named web-gw with an HTTP listener on port 80 for app.example.test, allowing routes from all namespaces.",
             "Deploy two versions of an app (echo v1 and v2) in namespace shop and attach an HTTPRoute that sends 80% to v1 and 20% to v2, and /v2 always to v2.",
             "Write an Ingress for the same app and convert it with ingress2gateway print to compare.",
             "In shop, add a default-deny ingress NetworkPolicy, then a policy that allows traffic to the app only from the gateway's namespace on its port; check that a test Pod in another namespace can't reach the app directly."],
            "curl -H 'Host: app.example.test' http://<w1-ip>:<nodeport>/ returns v1 about 4 times in 5, /v2 always returns v2; kubectl get gateway web-gw shows Programmed True; the test Pod's direct request times out while the gateway still works.",
            "Delete namespace shop, the Gateway and the test Pods. Keep the Gateway API CRDs and controller if you want to practise more; otherwise uninstall them with Helm."),
    ],
    "quiz": {"focus": [
        "Ingress versus IngressClass",
        "pathType Prefix versus Exact",
        "What the Ingress NGINX retirement means",
        "GatewayClass, Gateway and HTTPRoute roles",
        "Attaching a route to one listener",
        "allowedRoutes and cross-namespace routes",
        "Weighted traffic splitting",
        "TLS termination on a Gateway",
        "ReferenceGrant",
        "How NetworkPolicies add up and default deny",
    ]},
})

# ------------------------------------------------------------------------------------------------ 11
S.append({
    "title": "Storage",
    "lessons": [
        R("k8s-core.23", "Volumes: emptyDir, hostPath, configMap, Secret and image volumes", [ST]),
        R("k8s-core.24", "PersistentVolumes, PersistentVolumeClaims and StorageClasses", [ST]),
        N("k8s-admin.18", "StorageClasses in depth: provisioners, the default class, volumeBindingMode and expansion", 6,
          "Create and choose StorageClasses for dynamic provisioning, set the default, and control when and where volumes are created.",
          ["a StorageClass names a provisioner (a CSI driver such as ebs.csi.aws.com, or rancher.io/local-path in a lab) and its parameters",
           "the default class: the storageclass.kubernetes.io/is-default-class annotation; a PVC with no storageClassName uses it, and storageClassName: \"\" asks for no class",
           "volumeBindingMode: Immediate versus WaitForFirstConsumer, which waits for the Pod so the volume lands in the right zone or node",
           "reclaimPolicy on the class (Delete by default for dynamic volumes) and allowVolumeExpansion",
           "expanding a PVC by raising its request, when the class allows it",
           "what a stuck Pending PVC tells you: no default class, a missing provisioner, or a binding mode waiting for a Pod"],
          "a PVC naming a StorageClass, the provisioner creating a PV, and the WaitForFirstConsumer clock waiting until a Pod is scheduled.", [ST]),
        N("k8s-admin.19", "Persistent volumes for administrators: access modes, reclaim policies, binding and static provisioning", 7,
          "Create PersistentVolumes by hand, bind claims to them predictably, and choose access modes and reclaim policies that keep data safe.",
          ["access modes: ReadWriteOnce, ReadOnlyMany, ReadWriteMany and ReadWriteOncePod, and which volume types support which",
           "static provisioning: a PV (hostPath or local for labs, NFS or a CSI volume handle for real use) and a PVC that matches its size, access mode and storageClassName",
           "binding rules: smallest PV that fits, labels with a selector, or claimRef to reserve a PV for one claim",
           "reclaim policies: Retain keeps the data and leaves the PV Released; Delete removes the backing volume; Recycle is gone",
           "reusing a Released PV: clear its claimRef after checking the data",
           "local PVs need nodeAffinity; the PVC's phase (Pending, Bound, Lost) and the PV's (Available, Bound, Released, Failed)"],
          "a PVC choosing between three PVs by size and mode, then a deleted claim leaving its PV Released under Retain.", [ST]),
    ],
    "labs": [
        LAB("Lab: Static and dynamic persistent volumes", 4, 30,
            ["Create a 1Gi hostPath PV named pv-manual with ReadWriteOnce, reclaim policy Retain and storageClassName manual, and a PVC that binds to it; mount it in a Pod and write a file.",
             "Delete the Pod and the PVC and see the PV become Released; clear its claimRef and bind a new claim to it; check the file is still there.",
             "Install the local-path provisioner, make its StorageClass the default, and check its volumeBindingMode.",
             "Create a PVC with no storageClassName and see it stay Pending until a Pod uses it; then see the PV it provisioned.",
             "Run a StatefulSet of 2 replicas with a volumeClaimTemplate and check each Pod got its own PVC."],
            "kubectl get pv shows pv-manual Bound to the new claim and the file survives; the dynamic PVC is Bound to a PV created by rancher.io/local-path; the StatefulSet has two Bound PVCs.",
            "Delete the Pods, StatefulSet, PVCs and PVs (the Retain PV by hand), and remove the hostPath directory on the node."),
    ],
    "quiz": {"focus": [
        "emptyDir versus hostPath",
        "Access modes and ReadWriteOncePod",
        "How a PVC picks a PV",
        "Retain versus Delete",
        "Reusing a Released PV",
        "The default StorageClass",
        "WaitForFirstConsumer",
        "Expanding a PVC",
        "volumeClaimTemplates in StatefulSets",
        "Why a PVC stays Pending",
    ]},
})

# ------------------------------------------------------------------------------------------------ 12
S.append({
    "title": "Troubleshooting applications, logs and resource usage",
    "lessons": [
        N("k8s-admin.20", "A method for troubleshooting Kubernetes: from symptom to cause", 6,
          "Work any broken cluster or app from the symptom to the cause with a fixed order of checks, instead of guessing.",
          ["start wide: kubectl get nodes, kubectl get pods -A, and events sorted by time (kubectl get events -A --sort-by=.lastTimestamp)",
           "then narrow: describe the object, read its events and conditions, then its logs",
           "layers: app (logs, probes), Pod (scheduling, image, resources), Service (selectors, endpoints), node (kubelet, runtime), control plane (static Pods, etcd)",
           "kubectl's own errors tell you a lot: connection refused to the API server points to the control plane, Forbidden to RBAC",
           "change one thing, verify, and write down what you changed",
           "time-boxing a stuck task and moving on, then coming back"],
          "a funnel from wide (cluster) to narrow (one container), with the command for each layer beside it.", [TS],
          analogy="A doctor's routine: temperature and pulse first, the scan only when they point somewhere."),
        R("k8s-core.32", "Troubleshooting workloads: Pending, CrashLoopBackOff, ImagePullBackOff and Services with no endpoints", [TS]),
        R("k8s-dev.12", "Inspecting a running app: kubectl logs, events, top, exec and port-forward", [TS]),
        R("k8s-dev.13", "kubectl debug: ephemeral containers, debugging copies and node shells", [TS]),
        N("k8s-admin.21", "Container output streams on the node: stdout and stderr, kubelet log files, crictl logs and rotation", 6,
          "Find a container's output on the node when kubectl can't help, and know how logs are stored and rotated.",
          ["containers write to stdout and stderr; the runtime saves each stream to a file the kubelet manages",
           "where: /var/log/pods/<namespace>_<pod>_<uid>/<container>/N.log, with symlinks in /var/log/containers",
           "crictl ps -a, crictl logs and crictl logs --previous on the node, for when the API server is down",
           "log rotation by the kubelet: containerLogMaxSize and containerLogMaxFiles in its configuration",
           "kubectl logs reads through the kubelet; a node that's NotReady or a network problem breaks it",
           "the control plane's own logs: static Pods' logs with crictl, and the kubelet's with journalctl -u kubelet",
           "cluster-level logging in one line: a node agent DaemonSet ships these files elsewhere"],
          "a container's stdout and stderr flowing into files under /var/log/pods on the node, with kubectl logs and crictl logs both reading them.", [TS]),
        R("k8s-core.31", "Observing workloads: events, logs, the Metrics API and Prometheus", [TS]),
    ],
    "labs": [
        LAB("Lab: Fix five broken applications", 5, 35,
            ["Apply the five broken workloads given in the lab guide (a wrong image tag, a Pod requesting more memory than any node has, a container that exits, a Pod that is OOMKilled and a Pod with a node selector no node matches).",
             "For each, find the cause with kubectl get, describe, events and logs (including --previous), and write it in /root/answers.txt.",
             "Fix each one by editing or recreating it.",
             "On the node that runs one of them, read its log file under /var/log/pods and with crictl logs.",
             "Use kubectl top pods -A --sort-by=memory to write the name of the Pod using the most memory to /root/top-pod.txt."],
            "All five workloads show Running (or Completed where expected); /root/answers.txt names each cause; /root/top-pod.txt holds one Pod name that matches kubectl top's first line.",
            "Delete the five workloads and the answer files."),
    ],
    "quiz": {"focus": [
        "The order of checks for a broken app",
        "Reading events sorted by time",
        "What Pending means and its usual causes",
        "ImagePullBackOff causes",
        "CrashLoopBackOff and --previous logs",
        "OOMKilled and memory limits",
        "Logs of one container in a multi-container Pod",
        "Where container logs live on a node",
        "crictl logs when the API server is down",
        "kubectl top and the Metrics API",
    ]},
})

# ------------------------------------------------------------------------------------------------ 13
S.append({
    "title": "Troubleshooting clusters, nodes and networking",
    "lessons": [
        N("k8s-admin.22", "Troubleshooting nodes: NotReady, the kubelet, containerd, journalctl, crictl and kubectl debug node", 7,
          "Bring a NotReady node back: read its conditions, check the kubelet and the runtime, read their logs and fix the configuration.",
          ["kubectl describe node: conditions (Ready, MemoryPressure, DiskPressure, PIDPressure, NetworkUnavailable), taints and the last heartbeat",
           "on the node: systemctl status kubelet and containerd, journalctl -u kubelet -f, and the usual causes (stopped service, wrong config file path, bad certificate, swap turned back on, full disk)",
           "the kubelet's configuration files: /var/lib/kubelet/config.yaml, kubeadm-flags.env and the systemd drop-in",
           "crictl ps, crictl pods and crictl info to check the runtime and the CNI",
           "kubectl debug node/<name> -it --image=busybox for a shell with the node's filesystem at /host",
           "after the fix: the node turns Ready and its taints (node.kubernetes.io/not-ready) are removed"],
          "a node marked NotReady, then journalctl showing the kubelet's error, a one-line fix, and the node turning Ready.", [TS]),
        N("k8s-admin.23", "Troubleshooting the control plane: API server, scheduler, controller manager and etcd", 7,
          "Find and fix a broken control plane component on a kubeadm cluster, even when kubectl doesn't answer.",
          ["symptoms map to components: kubectl refused (API server or etcd), Pods stay Pending with no events (scheduler), Deployments don't create Pods (controller manager)",
           "the components are static Pods: their manifests in /etc/kubernetes/manifests, their containers and logs with crictl ps -a and crictl logs",
           "classic breakages: a typo in a flag, a wrong certificate path, a wrong etcd endpoint, a bad volume mount",
           "the kubelet recreates a component after you save the manifest; watch with crictl ps or watch kubectl get pods -n kube-system",
           "/var/log/pods and journalctl -u kubelet when the container doesn't even start",
           "health endpoints: kubectl get --raw='/readyz?verbose' and etcdctl endpoint health"],
          "the four control plane Pods on cp1, one turning red; crictl logs reveals a wrong flag in its manifest, fixed, and it turns green.", [TS]),
        N("k8s-admin.24", "Troubleshooting cluster networking: kube-proxy, the CNI plugin, CoreDNS and NetworkPolicies", 7,
          "Find why Pods or Services can't talk to each other: check the CNI plugin, kube-proxy, CoreDNS and NetworkPolicies in order.",
          ["Pod to Pod by IP fails: the CNI plugin's Pods, its configuration in /etc/cni/net.d, Pod CIDR conflicts",
           "Pod to Service IP fails but Pod IP works: kube-proxy Pods and logs, its ConfigMap, the Service's EndpointSlices and ports (port versus targetPort)",
           "Service names fail but IPs work: CoreDNS Pods, the Corefile, the kube-dns Service and its endpoints",
           "everything correct but traffic still blocked: NetworkPolicies selecting the Pods, including egress to DNS on port 53",
           "tools: a netshoot or busybox Pod with nc, wget, nslookup; kubectl get endpointslices; kubectl logs -n kube-system",
           "write down each test and its result so the pattern shows the broken layer"],
          "a test grid: Pod IP, Service IP, Service name, from inside and outside the namespace, with each failure pointing to one layer.", [SN, TS]),
        R("k8s-dev.17", "Troubleshooting access to an app: Service selectors, ports, EndpointSlices and DNS", [SN, TS]),
    ],
    "labs": [
        LAB("Lab: Repair a broken cluster", 3, 45,
            ["Break the cluster in the ways the lab guide gives, one at a time (stop the kubelet on w2, put a wrong flag in the scheduler's manifest, change the etcd endpoint in the API server's manifest, scale CoreDNS to 0, change a Service's targetPort).",
             "For each, note the symptom you see from kubectl, find the cause on the right node with systemctl, journalctl, crictl or the manifests, and fix it.",
             "Use kubectl debug node/w1 to read /host/etc/kubernetes/kubelet.conf without ssh.",
             "After each fix, prove it: nodes Ready, a new Pod scheduled, DNS resolving and the Service answering."],
            "kubectl get nodes shows 3 Ready; a new Deployment's Pods get scheduled and run; nslookup kubernetes.default works from a Pod; curl to the Service returns the page.",
            "Remove the debug Pods kubectl debug created. Keep the cluster for the final mock exam."),
    ],
    "quiz": {"focus": [
        "Node conditions and what they mean",
        "The kubelet's logs and configuration files",
        "A node NotReady after a reboot",
        "Mapping symptoms to control plane components",
        "Fixing a static Pod manifest when kubectl is down",
        "crictl when the API server is down",
        "kube-proxy and Service IP failures",
        "DNS failures and CoreDNS",
        "NetworkPolicies blocking DNS",
        "kubectl debug node",
    ]},
})

# ------------------------------------------------------------------------------------------------ 14
S.append({
    "title": "Final review and exam strategy",
    "lessons": [
        L("Review: cluster architecture, installation, workloads and scheduling", 7,
          "Recall the tasks of the Cluster Architecture and Workloads and Scheduling domains and the fastest command or doc page for each.",
          ["kubeadm install, join and upgrade in order, and the doc pages to open (Creating a cluster with kubeadm, Upgrading kubeadm clusters)",
           "etcd backup and restore: where the certificates are and the two commands",
           "RBAC in imperative commands: kubectl create role, clusterrole, rolebinding, serviceaccount, and auth can-i",
           "Helm install with values, Kustomize apply -k, finding CRDs",
           "rollouts, ConfigMaps and Secrets, HPA, requests and limits, affinity and taints: the imperative command or snippet for each",
           "a quick self-test list to run before the exam"],
          "a two-column checklist: task on the left, the command or doc page on the right, ticked one by one.", [CA, WS]),
        L("Review: services and networking, storage and troubleshooting", 7,
          "Recall the tasks of the Services and Networking, Storage and Troubleshooting domains and how to check each result.",
          ["Services and EndpointSlices, CoreDNS names, NetworkPolicy allow rules including DNS",
           "Gateway, HTTPRoute and Ingress snippets from the docs, and how to test with curl and a Host header",
           "StorageClass, PV, PVC and access modes, and what Bound proves",
           "troubleshooting order: nodes, kube-system Pods, events, describe, logs, node services",
           "the three places to look on a node: systemctl and journalctl, crictl, the manifests and config files",
           "how to verify every task before moving on"],
          "the same checklist style for the second half of the domains, ending with a verify step after each task.", [SN, ST, TS]),
        L("Working CKA tasks: hosts, time, the docs and checking your answers", 6,
          "Use a repeatable routine for every task in the exam: the right host, fast YAML, the allowed docs, and a check before moving on.",
          ["every task starts with the ssh command in its infobox; kubectl is set up on that host; exit back to the base system afterwards (nested ssh isn't supported)",
           "read the whole task: namespace, names, file paths for output, and the exact thing to create",
           "the fastest way to YAML: imperative commands with --dry-run=client -o yaml, kubectl explain, and copying from kubernetes.io/docs examples",
           "the allowed docs: kubernetes.io/docs, helm.sh/docs and gateway-api.sigs.k8s.io; bookmarks aren't allowed, so practise searching",
           "two passes: quick tasks first, flag the long ones; tasks have different weights",
           "verify: kubectl get and describe the result, test it, and exit back to base"],
          "a task card turning into a short routine: ssh, read, build, verify, exit, with a timer running.", [CA, WS, SN, ST, TS]),
        R("core-exam.06", "Using mock tests well: review, gap list and retake"),
        R("core-exam.07", "Exam day: online proctoring checklist and time management"),
    ],
    "labs": [
        LAB("Lab: Timed mini mock exam (eight tasks, 60 minutes)", 3, 60,
            ["Set a 60-minute timer and do the eight tasks in the lab guide, each in its own namespace: an etcd snapshot, an RBAC role for a service account, a Deployment rollout and rollback, an HPA, a NetworkPolicy, a Gateway and HTTPRoute, a PVC with a StorageClass, and a broken node to fix.",
             "Verify each task before moving on, and flag any you skip.",
             "When the timer ends, run the check commands in the guide and score yourself.",
             "Write down each mistake and the lesson to rewatch."],
            "The check commands pass for at least 6 of the 8 tasks (a score like the exam's 66% pass mark).",
            "Delete the mock namespaces. Stop or delete the VMs when you have finished the course (multipass delete --purge cp1 w1 w2)."),
    ],
    "quiz": {"focus": [
        "Connecting to the task's host at the start of a task",
        "Choosing between imperative commands and YAML",
        "Which docs sites you can use",
        "Order for upgrading a kubeadm cluster",
        "Where etcd certificates are listed",
        "Verifying a NetworkPolicy",
        "Verifying a PVC",
        "First checks on a NotReady node",
        "Time management across tasks",
        "What to do after a failed attempt",
    ]},
})


for s in S:
    s["lessons"] = [l for l in s["lessons"] if l is not None]

OUTLINE = {
    "slug": SLUG,
    "title": "CKA: Certified Kubernetes Administrator Exam Prep",
    "subtitle": "Build, upgrade, secure, network and troubleshoot real Kubernetes clusters with kubeadm, and pass the Certified Kubernetes Administrator (CKA) exam",
    "level": "intermediate",
    "project": "A three-node kubeadm cluster of your own, built from bare Ubuntu VMs, upgraded to Kubernetes v1.37, backed up and "
               "restored from etcd, with RBAC users, Helm and Kustomize components, an operator, autoscaled and scheduled "
               "workloads, Services, CoreDNS, a Gateway API gateway with NetworkPolicies, persistent storage, and a set of "
               "repairs to broken nodes, control plane components and networking",
    "prerequisites": [],
    "exam": {"code": "CKA", "domains": [
        {"tag": CA, "name": "Cluster Architecture, Installation and Configuration", "weight": "25%"},
        {"tag": WS, "name": "Workloads and Scheduling", "weight": "15%"},
        {"tag": SN, "name": "Services and Networking", "weight": "20%"},
        {"tag": ST, "name": "Storage", "weight": "10%"},
        {"tag": TS, "name": "Troubleshooting", "weight": "30%"},
    ]},
    "page": {
        "description": (
            "<p>Prepare for the <strong>Certified Kubernetes Administrator (CKA)</strong> exam with short video lessons "
            "that explain, in plain English, how administrators build and run Kubernetes clusters: preparing nodes, "
            "installing a cluster with kubeadm, upgrading it, backing up and restoring etcd, renewing certificates and "
            "making the control plane highly available. You manage access with RBAC, service accounts and Pod Security "
            "Admission, install components with Helm and Kustomize, and extend the API with CRDs and operators.</p>"
            "<p>The course follows the current CKA curriculum (Kubernetes v1.37) domain by domain: workloads, autoscaling "
            "and scheduling; Pod networking, Services, CoreDNS, Ingress and the Gateway API, and NetworkPolicies; "
            "StorageClasses and persistent volumes; and troubleshooting, the largest domain, from broken Pods to "
            "NotReady nodes, failed control plane components and network faults. Every section ends with a quiz and a "
            "hands-on lab on your own three-node cluster, and the course closes with a timed mini mock exam.</p>"
        ),
        "highlights": [
            "Follows the five domains and weights of the current CKA curriculum (Kubernetes v1.37)",
            "Hands-on labs on your own three-node kubeadm cluster, free on your computer with Multipass",
            "Install, upgrade, back up and repair a real cluster, not only use one",
            "The Gateway API and the move from Ingress NGINX, as the exam now expects",
            "A 10-question quiz with explained answers after every section",
            "A timed mini mock exam and a domain-by-domain review",
        ],
        "who_this_is_for": [
            "Anyone preparing for the CKA exam",
            "Engineers who use Kubernetes and want to run and fix clusters themselves",
            "DevOps, platform, SRE and cloud engineers moving into Kubernetes administration",
        ],
        "prerequisites": [
            "Comfort with the Linux command line and editing files with vim or nano",
            "Basic Kubernetes use helps (our Kubernetes: Zero to Pro course covers it); the course recaps what you need",
            "A computer that can run three small virtual machines (Multipass, free) with about 8 GB of free memory",
        ],
        "learning_outcomes": [
            "Prepare nodes and build a cluster with kubeadm, a CNI plugin and joined workers",
            "Upgrade a cluster, back up and restore etcd, renew certificates and plan a highly available control plane",
            "Control access with RBAC, service accounts, certificates and Pod Security Admission",
            "Install cluster components with Helm and Kustomize, and use CRDs and operators",
            "Run self-healing, autoscaled workloads and control where Pods are scheduled",
            "Connect workloads with Services, CoreDNS, Ingress and the Gateway API, and restrict them with NetworkPolicies",
            "Provision storage with StorageClasses, persistent volumes and claims",
            "Troubleshoot applications, nodes, control plane components and cluster networking",
        ],
        "seo_title": "CKA Exam Prep Course: Certified Kubernetes Administrator",
        "seo_description": "Prepare for the CKA exam (Kubernetes v1.37) with hands-on labs: kubeadm, upgrades, etcd backup, RBAC, Gateway API, storage and troubleshooting.",
        "tools": ["Kubernetes", "kubeadm", "kubectl", "etcd", "containerd", "Helm", "Kustomize", "Calico", "CoreDNS", "Gateway API", "Multipass"],
    },
    "sections": S,
    "notes": [
        "Built from the official CKA curriculum v1.37 (generator/inputs/exam-guides/cka-exam-prep.md, read 23 Dec 2026): Cluster Architecture, Installation and Configuration 25%, Workloads and Scheduling 15%, Services and Networking 20%, Storage 10%, Troubleshooting 30%. The exam is performance-based on Kubernetes v1.37: show the kubectl command, the YAML, where it lives on the node and how to verify it.",
        "Labs run on a three-node kubeadm cluster: Ubuntu 24.04 VMs cp1, w1 and w2 made with Multipass (lab 01-1), built at v1.36 in lab 03-1 and upgraded to v1.37 in lab 04-1, so every later lab uses v1.37. Calico is the CNI plugin; metrics-server, the local-path provisioner and a Gateway API implementation are installed in their labs. Labs build on each other; the final lab is a timed mini mock exam.",
        "New shared lessons k8s-admin.01-.25 (course-neutral; registered in k8s-shared.md). Reused as written: k8s-core.* (CB31), k8s-dev.* (CB34), k8s-security.06/.14/.15/.17 (CB35) and core-exam.03/.05/.06/.07. Course lessons are cka-exam-prep.NN.",
    ],
    "source": "planned in a Claude session from the official CKA curriculum v1.37; content written in Claude sessions",
}


def main() -> int:
    if PENDING:
        print("reused lessons not on main yet (left out; run again once they land): " + ", ".join(PENDING))
    if "--draft" in sys.argv:
        # Before the reused lessons land on main: save only this course's own and new shared lessons (no labs or
        # quizzes), so their prompts can be written. The full run later adds the rest; keys stay by title.
        draft = {**OUTLINE, "sections": []}
        for s in S:
            own = [l for l in s["lessons"] if l["kind"] in ("new", "course")]
            if own:
                draft["sections"].append({"title": s["title"], "lessons": own, "labs": [], "quiz": s["quiz"]})
        save_outline(draft)
        return 0
    errs = validate_outline(OUTLINE)
    if errs:
        print("problems:\n  " + "\n  ".join(errs))
        return 1
    if "--check" in sys.argv:
        n = sum(len(s["lessons"]) for s in S)
        print(f"ok: {len(S)} sections, {n} lessons listed, {sum(len(s['labs']) for s in S)} labs")
        return 0
    save_outline(OUTLINE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
