"""The planned outline of CKAD: Certified Kubernetes Application Developer Exam Prep (wm-lms BLUEPRINT, CB34-03).

Planned in a Claude session from the CNCF CKAD curriculum v1.37 (github.com/cncf/curriculum, read 23 Dec 2026;
generator/inputs/exam-guides/<slug>.md). Written in Claude sessions (no API key, owner 22 Dec) against the generator's
dry-run prompts and saved with tools/ingest_answers.py. Shared Kubernetes lessons are registered in
generator/inputs/k8s-shared.md: this course writes the k8s-dev.* family and reuses CB31's k8s-core.* introductions and
CB35's k8s-security.* lessons. Run once to write courses/<slug>.yaml and the lesson and lab meta files (re-running keeps
keys by title; written work is never retitled):

    python3 generator/inputs/outlines/ckad-exam-prep.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from tools.curriculum.core import validate_outline  # noqa: E402
from tools.curriculum.library import save_outline  # noqa: E402

SLUG = "ckad-exam-prep"

WHERE = "your own computer: a kind cluster (Kubernetes in Docker or Podman) with kubectl, set up in lab 01-1"


def L(title, minutes, after, covers, show, exam, *, kind="course", ref=None, analogy=""):
    item = {"ref": ref, "kind": kind, "title": title, "minutes": minutes, "after": after, "covers": covers, "show": show, "exam": exam}
    if analogy:
        item["analogy"] = analogy
    return item


def N(ref, title, minutes, after, covers, show, exam, analogy=""):
    """A new shared k8s-dev lesson (generator/inputs/k8s-shared.md): written course-neutral."""
    return L(title, minutes, after, covers, show, exam, kind="new", ref=ref, analogy=analogy)


# Shared lessons other wave-7 sessions write (generator/inputs/k8s-shared.md): k8s-core.* by CB31, k8s-security.* by
# CB35. Listed with the registered title and length until they are on main; this course is imported only once every
# one of them exists there.
PLANNED = {
    "k8s-core.01": ("Kubernetes architecture: the control plane, nodes and the reconcile loop", 7),
    "k8s-core.02": ("Kubernetes versions and where clusters run: kind, minikube and managed services", 6),
    "k8s-core.03": ("kubectl essentials: contexts, get, describe, explain and logs", 7),
    "k8s-core.04": ("Kubernetes objects and manifests: apiVersion, kind, metadata, spec and status", 6),
    "k8s-core.05": ("Imperative vs declarative: kubectl create, apply, diff and server-side apply", 6),
    "k8s-core.06": ("Namespaces, labels, selectors and annotations", 6),
    "k8s-core.07": ("Pods: the smallest unit you deploy", 6),
    "k8s-core.08": ("Multi-container Pods: init containers and sidecar containers", 6),
    "k8s-core.09": ("The Pod lifecycle: phases, container states and restart policies", 6),
    "k8s-core.10": ("Health checks: liveness, readiness and startup probes", 7),
    "k8s-core.11": ("Resource requests, limits and QoS classes", 7),
    "k8s-core.12": ("ReplicaSets and Deployments: keeping the right number of Pods running", 6),
    "k8s-core.13": ("Rolling updates and rollbacks with Deployments", 6),
    "k8s-core.14": ("DaemonSets: one Pod on every node", 5),
    "k8s-core.15": ("Jobs and CronJobs: run-to-completion and scheduled work", 6),
    "k8s-core.16": ("StatefulSets: stable names and storage for stateful apps", 7),
    "k8s-core.17": ("The Kubernetes network model: Pod IPs, CNI plugins and kube-proxy", 7),
    "k8s-core.18": ("Services: ClusterIP, NodePort, LoadBalancer and headless", 7),
    "k8s-core.19": ("DNS and service discovery with CoreDNS", 5),
    "k8s-core.20": ("Ingress and Ingress controllers, and the retirement of Ingress NGINX", 6),
    "k8s-core.21": ("Gateway API basics: GatewayClass, Gateway and HTTPRoute", 7),
    "k8s-core.22": ("ConfigMaps and Secrets: configuring applications", 7),
    "k8s-core.23": ("Volumes: emptyDir, hostPath, configMap, Secret and image volumes", 6),
    "k8s-core.24": ("PersistentVolumes, PersistentVolumeClaims and StorageClasses", 7),
    "k8s-core.29": ("Helm basics: charts, values, releases and rollbacks", 7),
    "k8s-core.30": ("Kustomize basics: bases, overlays and patches", 6),
    "k8s-core.31": ("Observing workloads: events, logs, the Metrics API and Prometheus", 6),
    "k8s-core.32": ("Troubleshooting workloads: Pending, CrashLoopBackOff, ImagePullBackOff and Services with no endpoints", 8),
    "k8s-core.33": ("Extending Kubernetes: CustomResourceDefinitions and operators", 6),
    "k8s-core.34": ("Upgrades and deprecated APIs: living with the Kubernetes release cycle", 6),
    "k8s-security.06": ("NetworkPolicy fundamentals: default deny, selectors and how policies add up", 7),
    "k8s-security.07": ("Egress NetworkPolicies: DNS, CIDR blocks and blocking the metadata endpoint", 6),
    "k8s-security.14": ("RBAC in practice: Roles, ClusterRoles, bindings and kubectl auth can-i", 7),
    "k8s-security.15": ("Service accounts with care: default accounts, token automount and bound tokens", 6),
    "k8s-security.16": ("Restricting access to the Kubernetes API: authentication, anonymous access and admission", 7),
    "k8s-security.23": ("securityContext in depth: non-root, capabilities, read-only root filesystem and privilege escalation", 7),
    "k8s-security.26": ("Kubernetes Secrets: where they live, who can read them, and what base64 is not", 6),
}


def R(ref, exam=()):
    """A shared lesson reused as written: its title, length and brief are the library's; only the exam tags are this
    course's. It keeps its one video (which must name no course: wm-lms P10-41)."""
    p = ROOT / "lessons" / ref / "meta.json"
    if not p.exists():
        t, m = PLANNED[ref]
        return {"ref": ref, "kind": "reuse", "title": t, "minutes": m, "after": t, "covers": [], "show": "", "exam": list(exam)}
    meta = json.loads(p.read_text(encoding="utf-8"))
    if ref in PLANNED:
        assert meta["title"] == PLANNED[ref][0], (ref, meta["title"])
    brief = meta.get("brief") or {}
    item = {"ref": ref, "kind": "reuse", "title": meta["title"], "minutes": meta["minutes"],
            **{k: brief[k] for k in ("after", "covers", "show", "analogy") if k in brief}, "exam": list(exam)}
    item.setdefault("after", meta["title"])
    return item


def LAB(title, after_lesson, minutes, steps, done_when, cleanup, *, where=WHERE, ui="10%", env="local"):
    return {"title": title, "env": env, "where": where, "ui_share": ui, "minutes": minutes, "after_lesson": after_lesson,
            "steps": steps, "done_when": done_when, "cleanup": cleanup}


S = []

# ------------------------------------------------------------------------------------------------ 1
S.append({
    "title": "Start here: the CKAD exam and your practice cluster",
    "lessons": [
        L("The CKAD exam: five domains, 15 to 20 hands-on tasks, two hours", 6,
          "Explain how the CKAD exam is delivered, scored and weighted, and how the course maps to its five domains.",
          ["a performance-based exam: 15 to 20 tasks solved with kubectl on live clusters, graded by the end state; passing score 66%",
           "the five domains and weights of curriculum v1.37: Application Design and Build 20%, Application Deployment 20%, Application Observability and Maintenance 15%, Application Environment, Configuration and Security 25%, Services and Networking 20%",
           "the exam runs Kubernetes v1.37 and follows each new minor release within about 4 to 8 weeks",
           "allowed resources: kubernetes.io/docs, kubernetes.io/blog and helm.sh/docs in one Firefox tab, plus links in a task's Quick Reference box",
           "the price (US$445 at the time of writing) includes a retake and two Killer.sh simulator sessions; valid for 2 years; check the official page for current details",
           "how the sections, labs, quizzes and the two timed drills map to the domains"],
          "the five domains as a bar chart of weights, then the course path with each section lighting up its domain.", ["D1", "D2", "D3", "D4", "D5"]),
        R("core-exam.05"),
        R("k8s-core.02"),
        N("k8s-dev.01", "kubectl at speed: imperative commands, dry-run YAML, kubectl explain and aliases", 7,
          "Create and change Kubernetes objects fast from the command line, and generate correct YAML instead of typing it.",
          ["the k alias and Bash completion (preset in the exam), export do='--dry-run=client -o yaml' and now='--force --grace-period 0' as personal shortcuts",
           "imperative generators: kubectl run, create deployment, create job, create cronjob, create configmap, create secret generic, create service, expose, create ingress, create role, create rolebinding, create serviceaccount, create quota",
           "generate then edit: kubectl create deployment web --image=nginx:1.27 --replicas=3 $do > web.yaml, edit in vim, kubectl apply -f",
           "kubectl explain pod.spec.containers.livenessProbe --recursive to find field names without the browser",
           "quick changes: kubectl set image, set env, set resources, scale, label, annotate, edit, patch, and kubectl replace --force for fields that can't change",
           "namespaces and contexts: -n on every command or kubectl config set-context --current --namespace; always switch to the context a task names",
           "vim settings for YAML (set expandtab tabstop=2 shiftwidth=2) and checking your work with kubectl get -o yaml and kubectl describe"],
          "a terminal racing a stopwatch: the generator command, the YAML it writes, two edits, apply, then the check.", ["D1", "D2", "D3", "D4", "D5"],
          analogy="Dry-run YAML is a printed form you fill in, not a blank page you write from memory."),
        R("core-exam.03"),
    ],
    "labs": [
        LAB("Lab: Build a kind practice cluster and set up exam-speed kubectl", 4, 20,
            ["Install Docker (or Podman), kubectl and kind, and create a cluster with one control-plane node and two worker nodes from a kind config file.",
             "Set up the k alias, Bash completion for k and the do and now variables, and vim settings for YAML in ~/.vimrc.",
             "Create the namespace ckad-lab, set it as the current context's namespace, and generate a Deployment, a Service and a ConfigMap with --dry-run=client -o yaml into files.",
             "Apply the files, then change the image with kubectl set image and the replica count with kubectl scale."],
            "kubectl get nodes shows three Ready nodes, k get deploy -n ckad-lab shows the Deployment with the new replica count and image, and the three YAML files exist.",
            "Keep the cluster: every lab uses it. kind delete cluster --name ckad removes it when you finish the course."),
    ],
    "quiz": {"focus": [
        "How CKAD tasks are graded",
        "The passing score and the number of tasks",
        "Which domain carries the most weight",
        "Which websites are allowed during the exam",
        "Switching to the context a task names",
        "Generating YAML with --dry-run=client -o yaml",
        "Finding a field name with kubectl explain",
        "Changing an image imperatively with kubectl set image",
        "Fields that need kubectl replace --force",
        "What a kind cluster is and why it suits practice",
    ]},
})

# ------------------------------------------------------------------------------------------------ 2
S.append({
    "title": "Kubernetes essentials for application developers",
    "lessons": [
        R("k8s-core.01"),
        R("k8s-core.03", ["D3"]),
        R("k8s-core.04", ["D1"]),
        R("k8s-core.05", ["D2"]),
        R("k8s-core.06", ["D1"]),
        R("k8s-core.07", ["D1"]),
        R("k8s-core.09", ["D3"]),
    ],
    "labs": [
        LAB("Lab: Pods, labels and namespaces the exam way", 6, 15,
            ["Create the namespace team-a and run a Pod web with the image nginx:1.27, the labels app=web and tier=frontend, and port 80 declared.",
             "Run a second Pod api with the label app=api from generated YAML that you edit to add the annotation owner=team-a.",
             "List Pods with a label selector, add the label env=dev to both Pods with one command, and remove the tier label from web.",
             "Change web's image by exporting its YAML, editing it and using kubectl replace --force."],
            "k get pods -n team-a -l env=dev lists both Pods, web has no tier label and runs the new image, and api carries the owner annotation.",
            "kubectl delete namespace team-a."),
    ],
    "quiz": {"focus": [
        "What the control plane and the kubelet each do",
        "The four top-level fields of a manifest",
        "spec versus status",
        "kubectl create versus kubectl apply",
        "Label selectors with equality and set operators",
        "What annotations are for",
        "Namespaced and cluster-scoped resources",
        "Pod phases and container states",
        "restartPolicy values for Pods",
        "Reading kubectl describe events",
    ]},
})

# ------------------------------------------------------------------------------------------------ 3
S.append({
    "title": "Container images: define, build and modify",
    "lessons": [
        R("core-containers.03", ["D1"]),
        N("k8s-dev.02", "Container images for Kubernetes: Dockerfiles, multi-stage builds and non-root images", 7,
          "Write and change a Dockerfile that builds a small, non-root image that runs well on Kubernetes.",
          ["Dockerfile instructions that matter: FROM, WORKDIR, COPY, RUN, ENV, EXPOSE, USER, ENTRYPOINT and CMD, and how ENTRYPOINT and CMD combine",
           "how Kubernetes overrides them: command replaces ENTRYPOINT, args replaces CMD",
           "multi-stage builds: compile in a builder stage, copy only the binary or the built files into a slim or distroless final stage",
           "run as a non-root user (USER 10001) so runAsNonRoot and the restricted Pod Security Standard pass",
           "layer caching: copy dependency files and install before copying the source; a .dockerignore keeps the context small",
           "tags and digests: never rely on latest; an image pinned by digest never changes",
           "modifying an existing image: a new Dockerfile FROM it, or changing a given Dockerfile as an exam task asks"],
          "a Dockerfile on the left with a builder stage and a final stage; arrows show only the binary crossing into the final image, and the image size dropping from 900 MB to 20 MB.", ["D1"],
          analogy="A multi-stage build is cooking in a full kitchen and serving only the plate."),
        N("k8s-dev.03", "Building, tagging, saving and loading images with Docker and Podman", 6,
          "Build, tag, inspect, export and import images with Docker or Podman, and get a local image into a cluster.",
          ["docker build -t app:1.0 . and podman build -t app:1.0 . do the same job; Podman is daemonless and rootless by default",
           "tagging for a registry: docker tag app:1.0 registry.example.com/team/app:1.0, then push; podman uses the same commands",
           "listing and inspecting: images, image inspect, history to see the layers",
           "saving to a file the way exam tasks ask: docker save app:1.0 -o app.tar, podman save --format oci-archive -o app.tar app:1.0, and load to import",
           "getting a local image into a test cluster: kind load docker-image app:1.0, or kind load image-archive app.tar",
           "imagePullPolicy: IfNotPresent for local images, Always for moving tags; why an image tagged latest defaults to Always"],
          "two terminals side by side, Docker and Podman, running the same build, tag, save and load commands, then the tar file going into a kind node.", ["D1"]),
        R("core-containers.06", ["D1", "D4"]),
    ],
    "labs": [
        LAB("Lab: Build a multi-stage non-root image and run it on kind", 3, 20,
            ["Write a two-stage Dockerfile for a small Go or Python web app that listens on port 8080 and runs as user 10001.",
             "Build it as app:1.0 with Docker or Podman, check its size and layers, and save it to ~/app-1.0.tar.",
             "Change the Dockerfile to set an environment variable APP_COLOR=blue, rebuild as app:1.1 and load it into the kind cluster.",
             "Run a Pod from app:1.1 with imagePullPolicy IfNotPresent and curl it through kubectl port-forward."],
            "~/app-1.0.tar exists, kubectl get pod app shows Running with image app:1.1, and curl localhost:8080 answers with the blue colour.",
            "kubectl delete pod app; keep the images for later labs."),
    ],
    "quiz": {"focus": [
        "ENTRYPOINT versus CMD and how command and args override them",
        "Why multi-stage builds give smaller images",
        "Setting a non-root user in a Dockerfile",
        "Ordering instructions for layer caching",
        "Tag versus digest",
        "docker save versus docker export",
        "Saving an image in OCI archive format with Podman",
        "Getting a local image into a kind cluster",
        "imagePullPolicy defaults",
        "What .dockerignore is for",
    ]},
})

# ------------------------------------------------------------------------------------------------ 4
S.append({
    "title": "Workloads: choose and use the right resource",
    "lessons": [
        R("k8s-core.12", ["D1", "D2"]),
        R("k8s-core.14", ["D1"]),
        R("k8s-core.16", ["D1"]),
        R("k8s-core.15", ["D1"]),
        N("k8s-dev.04", "Choosing the right workload: Deployment, StatefulSet, DaemonSet, Job or CronJob", 5,
          "Pick the right workload resource from a requirement and say why the others don't fit.",
          ["Deployment: stateless replicas that can be replaced and rolled out; the default for web apps and APIs",
           "StatefulSet: stable names (web-0, web-1), ordered start and a volume per replica from volumeClaimTemplates",
           "DaemonSet: one Pod per node (or per selected node) for agents such as log shippers and node exporters",
           "Job: run to completion, with retries; CronJob: a Job on a schedule",
           "a bare Pod: only for one-off debugging; nothing recreates it",
           "clue words: 'every node', 'stable identity', 'once', 'every night at 2', 'scale to five replicas'"],
          "a decision tree from five requirement cards to the five workload icons.", ["D1"]),
        N("k8s-dev.05", "Jobs in depth: completions, parallelism, backoff limits, deadlines and clean-up", 7,
          "Write Jobs that run work in parallel, retry the right number of times, stop on time and clean up after themselves.",
          ["completions and parallelism: run 6 successful Pods, 2 at a time; parallelism alone for a work queue",
           "completionMode Indexed: each Pod gets JOB_COMPLETION_INDEX for its share of the work",
           "backoffLimit (default 6) counts failed Pods; backoffLimitPerIndex for indexed Jobs; podFailurePolicy to fail fast on a known exit code",
           "restartPolicy must be Never or OnFailure in a Job's Pod template, and what each means for retries",
           "activeDeadlineSeconds stops the whole Job after a time; ttlSecondsAfterFinished deletes it afterwards",
           "kubectl create job pi --image=perl -- perl -Mbignum=bpi -wle 'print bpi(200)', then kubectl wait --for=condition=complete job/pi and kubectl logs job/pi"],
          "a Job timeline with six completion slots filling two at a time, one failed Pod retried, and a deadline line at the end.", ["D1"]),
        N("k8s-dev.06", "CronJobs in depth: schedules, time zones, concurrency policy and history limits", 6,
          "Schedule work with a CronJob and control overlaps, missed runs, time zones and how much history is kept.",
          ["the five-field cron schedule and macros such as @hourly; kubectl create cronjob backup --image=busybox --schedule='0 2 * * *' -- sh -c 'date'",
           "timeZone: 'Asia/Kolkata' instead of the controller's default time zone",
           "concurrencyPolicy Allow, Forbid and Replace when a run is still going at the next slot",
           "startingDeadlineSeconds for runs missed while the controller was down; suspend: true to pause",
           "successfulJobsHistoryLimit (3) and failedJobsHistoryLimit (1), and jobTemplate settings such as backoffLimit and ttlSecondsAfterFinished",
           "testing now: kubectl create job manual-1 --from=cronjob/backup"],
          "a clock face with runs firing; one long run overlaps the next slot and the three concurrency policies show three outcomes.", ["D1"]),
    ],
    "labs": [
        LAB("Lab: Pick and build the right workload for four requirements", 6, 20,
            ["Run a log agent on every worker node with a DaemonSet that tolerates nothing extra and uses busybox to print the node name.",
             "Create an indexed Job with 6 completions and parallelism 2 that prints its JOB_COMPLETION_INDEX, a backoffLimit of 2 and ttlSecondsAfterFinished 120.",
             "Create a CronJob that runs every 5 minutes in the Asia/Kolkata time zone with concurrencyPolicy Forbid and keeps 2 successful Jobs.",
             "Start one run of the CronJob now with kubectl create job --from and read its logs."],
            "The DaemonSet has one Pod per worker node, the Job shows 6/6 completions with logs for indexes 0 to 5, and the manual Job from the CronJob completed.",
            "Delete the DaemonSet, Job and CronJob."),
    ],
    "quiz": {"focus": [
        "Choosing between Deployment, StatefulSet and DaemonSet",
        "What a bare Pod lacks",
        "completions and parallelism",
        "Indexed Jobs and JOB_COMPLETION_INDEX",
        "backoffLimit and restartPolicy in Jobs",
        "activeDeadlineSeconds versus ttlSecondsAfterFinished",
        "concurrencyPolicy Forbid and Replace",
        "Setting a CronJob's time zone",
        "Running a CronJob once on demand",
        "History limits of a CronJob",
    ]},
})

# ------------------------------------------------------------------------------------------------ 5
S.append({
    "title": "Multi-container Pods and volumes",
    "lessons": [
        R("k8s-core.08", ["D1"]),
        N("k8s-dev.07", "Multi-container patterns in practice: sidecar, ambassador and adapter", 7,
          "Build Pods where helper containers share the network and a volume with the app, using the right pattern for each job.",
          ["containers in one Pod share the network namespace (localhost) and can share volumes; each has its own image, resources and probes",
           "init containers run in order to completion before the app; native sidecars are init containers with restartPolicy: Always that keep running, start before the app and stop after it",
           "sidecar: a log shipper tailing a file in a shared emptyDir, or a proxy",
           "ambassador: the app talks to localhost and a helper forwards to the real backend (a database proxy)",
           "adapter: a helper converts the app's output into a standard format (metrics or logs)",
           "reading one container: kubectl logs pod -c sidecar, kubectl exec -it pod -c app -- sh"],
          "one Pod box holding an app container and three helper roles in turn, with a shared volume and localhost arrows between them.", ["D1"],
          analogy="A sidecar is a co-driver: same car, same road, a different job."),
        R("k8s-core.23", ["D1"]),
        R("k8s-core.24", ["D1"]),
    ],
    "labs": [
        LAB("Lab: An init container, a native sidecar and a persistent volume", 2, 25,
            ["Create a PersistentVolumeClaim data-pvc of 100Mi using the kind cluster's default StorageClass.",
             "Write a Pod with an init container that writes an index.html into a shared emptyDir, an nginx app container that serves it, and a native sidecar (restartPolicy: Always) that appends access logs from a second shared emptyDir to the PVC.",
             "Check the start order with kubectl get pod -w and kubectl describe, and read each container's logs with -c.",
             "Delete and recreate the Pod and show the log file on the PVC survived."],
            "curl through port-forward returns the init container's page, kubectl get pod shows 2/2 ready with the sidecar running, and the log file on the PVC keeps lines from before the Pod was recreated.",
            "Delete the Pod and the PVC."),
    ],
    "quiz": {"focus": [
        "What containers in one Pod share",
        "Init containers' order and completion",
        "Native sidecars and restartPolicy Always",
        "Choosing sidecar, ambassador or adapter",
        "Reading logs from one container of many",
        "emptyDir lifetime",
        "PersistentVolumeClaim binding and access modes",
        "StorageClass and dynamic provisioning",
        "Mounting a ConfigMap as a volume",
        "Persistent versus ephemeral volumes",
    ]},
})

# ------------------------------------------------------------------------------------------------ 6
S.append({
    "title": "Deployments, rolling updates and release strategies",
    "lessons": [
        R("k8s-core.13", ["D2"]),
        N("k8s-dev.08", "Blue/green deployments with two Deployments and a Service selector switch", 6,
          "Release a new version with blue/green on plain Kubernetes: run both, test green, switch the Service, and roll back instantly.",
          ["two Deployments, web-blue and web-green, with labels app=web and version=blue or version=green",
           "the Service selects app=web,version=blue; green runs at full size but gets no traffic",
           "test green through its own test Service or kubectl port-forward before the switch",
           "the switch: kubectl patch service web -p '{\"spec\":{\"selector\":{\"app\":\"web\",\"version\":\"green\"}}}' or edit the selector",
           "rollback is switching the selector back; delete blue only when green is proven",
           "the cost: twice the Pods during the release; the gain: an instant, all-at-once switch"],
          "two stacks of Pods, blue and green, with a Service arrow pointing at blue, then swinging to green.", ["D2"],
          analogy="Blue/green is a railway switch: both tracks are ready, you only move the points."),
        N("k8s-dev.09", "Canary releases with labels, replica ratios and a shared Service", 6,
          "Send a small share of traffic to a new version with two Deployments behind one Service, then promote or roll back.",
          ["a stable Deployment (9 replicas) and a canary Deployment (1 replica) that share the label app=web, with different track labels",
           "the Service selects only app=web, so traffic splits roughly by the number of ready Pods: about 10% to the canary",
           "watch the canary: logs, errors and readiness; then scale it up and the stable one down, or delete the canary",
           "the limits of the plain approach: the split follows Pod counts, not exact percentages or user groups; Gateway API weights, service meshes or Argo Rollouts do finer splits",
           "how this differs from a Deployment's rolling update, which replaces every Pod in one go"],
          "nine grey Pods and one orange canary Pod behind one Service, with request arrows landing on the canary one time in ten.", ["D2"]),
    ],
    "labs": [
        LAB("Lab: Rolling update, rollback, blue/green and canary", 3, 25,
            ["Create the Deployment web with 4 replicas of nginx:1.26, maxSurge 1 and maxUnavailable 0, and record a change-cause annotation.",
             "Update it to nginx:1.27, watch kubectl rollout status, then roll out a broken image tag and undo to revision 2.",
             "Build blue/green: web-blue (nginx:1.26) and web-green (nginx:1.27) behind the Service web, then switch the selector to green.",
             "Build a canary: a second Deployment of 1 replica with the shared app label, and count which version answers 20 curl requests from a test Pod."],
            "kubectl rollout history shows the revisions with change causes, the Service web selects version=green, and about one request in five answers from the canary.",
            "Delete the Deployments and Services."),
    ],
    "quiz": {"focus": [
        "maxSurge and maxUnavailable",
        "kubectl rollout status, history and undo",
        "Pausing and resuming a rollout",
        "What triggers a new ReplicaSet",
        "Switching traffic in blue/green",
        "Rolling back a blue/green release",
        "How a plain-Kubernetes canary splits traffic",
        "Promoting or aborting a canary",
        "Recreate versus RollingUpdate",
        "The cost of blue/green",
    ]},
})

# ------------------------------------------------------------------------------------------------ 7
S.append({
    "title": "Helm and Kustomize",
    "lessons": [
        R("k8s-core.29", ["D2"]),
        N("k8s-dev.10", "Deploying existing charts with Helm: repositories, values, upgrade, rollback and template", 7,
          "Install, configure, upgrade, roll back and remove an existing Helm chart from a repository or an OCI registry.",
          ["Helm 4 is current (Nov 2025); the install, upgrade, rollback and uninstall workflow is the same as Helm 3; Helm 3 gets security fixes only until Feb 2027",
           "repositories: helm repo add, helm repo update, helm search repo; OCI charts: helm install web oci://ghcr.io/stefanprodan/charts/podinfo",
           "finding settings: helm show values chart > values.yaml; override with -f values.yaml or --set replicaCount=3",
           "helm install name chart -n ns --create-namespace --version, helm list -A, helm status, helm get values",
           "helm upgrade --install, helm history and helm rollback name 1; helm uninstall",
           "helm template to see the YAML without installing; --dry-run=server to check against the cluster"],
          "a chart box plus a values file going into helm install, producing a release with revision 1, 2, 3 on a timeline, and rollback jumping back.", ["D2"]),
        R("k8s-core.30", ["D2"]),
        N("k8s-dev.11", "Kustomize in depth: overlays, patches, image overrides and generators", 7,
          "Shape one set of manifests for several environments with Kustomize overlays, patches, image overrides and generators.",
          ["kustomization.yaml lists resources; kubectl kustomize dir prints the result, kubectl apply -k dir applies it",
           "a base and overlays (dev, prod) that point at it with resources: ../../base",
           "namespace, namePrefix, nameSuffix, labels and commonAnnotations set on everything",
           "images: newName and newTag to change an image without editing the Deployment; replicas to change counts",
           "patches: strategic merge patches and JSON 6902 patches with a target",
           "configMapGenerator and secretGenerator create objects with a hash suffix so Pods roll when the data changes"],
          "a base folder with two overlay folders; each overlay's changes light up on the rendered YAML.", ["D2"]),
    ],
    "labs": [
        LAB("Lab: Install a chart with Helm and build dev and prod overlays with Kustomize", 4, 25,
            ["Install the podinfo chart from its OCI registry as release web in the namespace helm-lab with replicaCount 2, using a values file.",
             "Upgrade the release to set the UI message, check helm history, then roll back to revision 1.",
             "Create a Kustomize base with a Deployment and Service, and dev and prod overlays: prod adds the prefix prod-, 3 replicas and a newer image tag.",
             "Add a configMapGenerator to prod, apply both overlays with kubectl apply -k, and compare them with kubectl kustomize."],
            "helm history web shows a rollback revision, and kubectl get deploy shows dev's Deployment and prod-'s with 3 replicas, the new tag and a ConfigMap with a hash suffix.",
            "helm uninstall web -n helm-lab; kubectl delete -k for both overlays; delete the namespaces."),
    ],
    "quiz": {"focus": [
        "Chart, release and revision",
        "Finding a chart's settings with helm show values",
        "--set versus -f values files",
        "helm upgrade --install",
        "helm rollback and helm history",
        "Installing a chart from an OCI registry",
        "kubectl apply -k and kubectl kustomize",
        "Changing an image tag with Kustomize",
        "Generators and the hash suffix",
        "Strategic merge versus JSON 6902 patches",
    ]},
})

# ------------------------------------------------------------------------------------------------ 8
S.append({
    "title": "Probes, logs and monitoring",
    "lessons": [
        R("k8s-core.10", ["D3"]),
        R("k8s-core.31", ["D3"]),
        N("k8s-dev.12", "Inspecting a running app: kubectl logs, events, top, exec and port-forward", 6,
          "Find out what an application is doing with the built-in kubectl tools, quickly and without guessing.",
          ["kubectl logs with -c, --previous (the crashed instance), -f, --tail, --since, -l app=web --all-containers and deploy/web",
           "kubectl get events --sort-by=.lastTimestamp and --field-selector involvedObject.name=web-abc, and kubectl events --for pod/web-abc",
           "kubectl top pods --containers and kubectl top nodes need the Metrics API (metrics-server); sort with --sort-by=memory",
           "kubectl exec -it pod -c app -- sh to look inside; env, cat config files, wget or curl localhost",
           "kubectl port-forward pod/web 8080:80 or svc/web 8080:80 to test from your machine",
           "kubectl get pods -o wide and -o custom-columns to see nodes, IPs and restarts at a glance"],
          "a dashboard of five terminal panes, each answering one question: what did it print, what happened, how much is it using, what's inside, does it answer.", ["D3"]),
    ],
    "labs": [
        LAB("Lab: Add probes and find a broken app with kubectl", 3, 20,
            ["Install metrics-server in the kind cluster (with --kubelet-insecure-tls for kind) and check kubectl top nodes.",
             "Deploy an app with a startup probe, an HTTP readiness probe on /ready and a liveness probe on /healthz with sensible thresholds.",
             "Break the readiness endpoint path and watch the Pod leave the Service's endpoints without restarting; break liveness and watch restarts.",
             "Use logs --previous, events sorted by time and top --containers to write down what failed and when, then fix both probes."],
            "kubectl top pods shows usage, the Deployment is ready with 0 restarts after the fix, and your notes name the event that showed each failure.",
            "Delete the Deployment; keep metrics-server."),
    ],
    "quiz": {"focus": [
        "Startup, liveness and readiness probes",
        "What happens when readiness fails",
        "What happens when liveness fails",
        "initialDelaySeconds, periodSeconds and failureThreshold",
        "Exec, HTTP, TCP and gRPC probes",
        "kubectl logs --previous",
        "Logs from every Pod of a Deployment",
        "Sorting events by time",
        "What kubectl top needs",
        "kubectl port-forward to a Service",
    ]},
})

# ------------------------------------------------------------------------------------------------ 9
S.append({
    "title": "Debugging and API deprecations",
    "lessons": [
        R("k8s-core.32", ["D3"]),
        N("k8s-dev.13", "kubectl debug: ephemeral containers, debugging copies and node shells", 6,
          "Debug Pods that have no shell or keep crashing, and look at a node, with kubectl debug.",
          ["why: distroless and minimal images have no shell or tools, and kubectl exec can't enter a crashed container",
           "an ephemeral container: kubectl debug -it pod/web --image=busybox:1.37 --target=app shares the app's process namespace",
           "a debugging copy: kubectl debug pod/web -it --copy-to=web-debug --container=app -- sh, or --set-image to swap an image, leaving the original untouched",
           "a node shell: kubectl debug node/worker-1 -it --image=busybox, with the node's filesystem under /host",
           "profiles: --profile=general, baseline, restricted, netadmin and sysadmin",
           "clean up debugging copies and node debugger Pods afterwards; ephemeral containers stay until the Pod is deleted"],
          "a sealed Pod box; an ephemeral container slides in beside the app, then a copy of the Pod appears with a shell, then a node with /host mounted.", ["D3"]),
        R("k8s-core.34", ["D3"]),
        N("k8s-dev.14", "Fixing deprecated manifests: api-resources, explain and kubectl convert", 6,
          "Find which API versions a cluster serves and update an old manifest to a supported version.",
          ["the deprecation policy: GA APIs are not removed within a major version; beta APIs are deprecated with notice and removed releases later",
           "an apply of a removed version fails with 'no matches for kind ... in version'",
           "kubectl api-resources (with the APIVERSION column) and kubectl api-versions show what this cluster serves; kubectl explain deployment shows the version",
           "warnings in kubectl output when you use a deprecated version",
           "kubectl convert -f old.yaml --output-version apps/v1 (the kubectl-convert plugin) or edit by hand using the Deprecated API Migration Guide",
           "common fixes: extensions/v1beta1 and apps/v1beta2 Deployments to apps/v1 (add the required selector), networking.k8s.io/v1beta1 Ingress to v1 (pathType and backend.service), batch/v1beta1 CronJob to batch/v1"],
          "an old manifest with a red apiVersion line, the cluster rejecting it, then api-resources and kubectl convert turning it green.", ["D3"]),
    ],
    "labs": [
        LAB("Lab: Fix four broken workloads and an old manifest", 4, 25,
            ["Apply the four broken Deployments from the lab guide (a wrong image tag, a crashing command, a too-large memory request and a missing ConfigMap) and find each cause from get, describe, events and logs.",
             "Fix each one with the fastest kubectl command.",
             "Debug a distroless Pod with an ephemeral busybox container that targets the app container, and look at its processes.",
             "Install the kubectl-convert plugin and convert an old networking.k8s.io/v1beta1 Ingress and apps/v1beta1 Deployment to current versions, then apply them."],
            "All four Deployments are fully available, kubectl describe pod shows the ephemeral container, and the converted Ingress and Deployment apply without errors.",
            "Delete the lab namespace."),
    ],
    "quiz": {"focus": [
        "Reading ImagePullBackOff and ErrImagePull",
        "CrashLoopBackOff and the previous container's logs",
        "Pending Pods and scheduling events",
        "OOMKilled and exit code 137",
        "Ephemeral containers and --target",
        "kubectl debug --copy-to",
        "Debugging a node with kubectl debug",
        "The API deprecation policy",
        "Finding served API versions",
        "Converting a manifest to a current API version",
    ]},
})

# ------------------------------------------------------------------------------------------------ 10
S.append({
    "title": "Configuration: ConfigMaps and Secrets",
    "lessons": [
        R("k8s-core.22", ["D4"]),
        N("k8s-dev.15", "ConfigMaps and Secrets in depth: envFrom, keys as files, updates and immutable objects", 7,
          "Create ConfigMaps and Secrets every way the exam asks and consume them as variables and files, knowing what updates and what doesn't.",
          ["create from literals, files and env files: kubectl create configmap app --from-literal=MODE=prod --from-file=app.conf --from-env-file=app.env",
           "Secrets: kubectl create secret generic db --from-literal=password=..., secret tls --cert --key, secret docker-registry for imagePullSecrets",
           "consume as variables: env with valueFrom configMapKeyRef or secretKeyRef, or envFrom with an optional prefix",
           "consume as files: a configMap or secret volume, items to pick keys and paths, defaultMode for permissions",
           "updates: mounted files update after a short delay (not with subPath); environment variables never change until the Pod restarts, so kubectl rollout restart",
           "immutable: true protects config from changes and lightens the API server's load; optional: true for keys that may be missing"],
          "a ConfigMap and a Secret card splitting into two paths: environment variables into the container, and files into a mounted folder, with a clock showing which update.", ["D4"]),
        R("k8s-security.26", ["D4"]),
    ],
    "labs": [
        LAB("Lab: Configure an app with ConfigMaps and Secrets every way", 2, 20,
            ["Create a ConfigMap from a literal, a file and an env file, and a generic Secret with a database password.",
             "Run a Pod that gets MODE from a configMapKeyRef, every key of the env file with envFrom and the prefix CFG_, and the password from a secretKeyRef.",
             "Mount the ConfigMap's app.conf at /etc/app/app.conf with items, and the Secret as a read-only volume with defaultMode 0400.",
             "Change the ConfigMap, show the mounted file updates but the variable doesn't, then restart the Deployment version so both match."],
            "kubectl exec shows the variables and the files, the mounted file changes after the edit, and after the restart the variable shows the new value.",
            "Delete the Pod, ConfigMap and Secret."),
    ],
    "quiz": {"focus": [
        "--from-literal, --from-file and --from-env-file",
        "env with configMapKeyRef versus envFrom",
        "Mounting selected keys with items",
        "What updates when a ConfigMap changes",
        "subPath and updates",
        "Secret types: generic, tls and docker-registry",
        "base64 is encoding, not encryption",
        "Who can read Secrets",
        "Immutable ConfigMaps and Secrets",
        "Restarting Pods to pick up new variables",
    ]},
})

# ------------------------------------------------------------------------------------------------ 11
S.append({
    "title": "Resources, quotas and extending Kubernetes",
    "lessons": [
        R("k8s-core.11", ["D4"]),
        N("k8s-dev.16", "ResourceQuota and LimitRange: namespace budgets and defaults", 6,
          "Set a namespace's total budget with a ResourceQuota and per-container defaults and limits with a LimitRange, and fix Pods they reject.",
          ["ResourceQuota caps the namespace total: requests.cpu, requests.memory, limits.cpu, limits.memory, pods, services, persistentvolumeclaims and object counts",
           "kubectl create quota team-quota --hard=requests.cpu=2,requests.memory=2Gi,pods=10 -n team-a and kubectl describe quota to see used and hard",
           "once a quota covers CPU or memory, every new Pod must set those requests or limits or it is rejected with 'must specify'",
           "LimitRange sets default and defaultRequest for containers that set nothing, and min, max and maxLimitRequestRatio",
           "the order: LimitRange defaults are applied at admission, then the quota counts the result",
           "reading the error from a ReplicaSet: kubectl describe rs shows 'exceeded quota' when a Deployment makes no Pods"],
          "a namespace as a budget jar with a quota line, Pods dropping in with request labels, a LimitRange stamping defaults on unlabelled ones, and a rejected Pod bouncing off.", ["D4"]),
        R("k8s-core.33", ["D4"]),
    ],
    "labs": [
        LAB("Lab: A namespace with a quota, defaults and a custom resource", 3, 20,
            ["Create the namespace team-a with a ResourceQuota of requests.cpu 1, requests.memory 1Gi, limits.memory 2Gi and 5 Pods.",
             "Create a Deployment with no resources set, find why it has no Pods, then add a LimitRange with default requests and limits and watch the Pods appear.",
             "Scale the Deployment until the quota stops it and read the error in the ReplicaSet's events.",
             "Apply the CronTab CustomResourceDefinition from the lab guide, find it with kubectl api-resources and explain, and create a CronTab object."],
            "kubectl describe quota shows used values at or under hard, kubectl describe rs shows an 'exceeded quota' event, and kubectl get crontabs lists your object.",
            "Delete the namespace and the CRD."),
    ],
    "quiz": {"focus": [
        "Requests versus limits",
        "QoS classes Guaranteed, Burstable and BestEffort",
        "What exceeding a memory limit does",
        "What a ResourceQuota counts",
        "Why Pods are rejected once a quota covers CPU",
        "LimitRange default and defaultRequest",
        "Finding quota errors in ReplicaSet events",
        "What a CustomResourceDefinition adds",
        "What an operator does",
        "Finding custom resources with api-resources",
    ]},
})

# ------------------------------------------------------------------------------------------------ 12
S.append({
    "title": "Security for applications: access, service accounts and securityContext",
    "lessons": [
        R("k8s-security.16", ["D4"]),
        R("k8s-security.14", ["D4"]),
        R("k8s-security.15", ["D4"]),
        R("k8s-security.23", ["D4"]),
        R("k8s-security.01", ["D4"]),
    ],
    "labs": [
        LAB("Lab: A least-privilege service account and a hardened Pod", 5, 25,
            ["Create the ServiceAccount reader in the namespace app, a Role that can get, list and watch Pods, and a RoleBinding to the ServiceAccount.",
             "Check with kubectl auth can-i list pods --as=system:serviceaccount:app:reader -n app, and that it can't delete Pods.",
             "Run a Pod as reader that uses kubectl in a container to list Pods with its projected token, and set automountServiceAccountToken: false on a second Pod that needs no API access.",
             "Harden the first Pod: runAsNonRoot, runAsUser 1000, readOnlyRootFilesystem, allowPrivilegeEscalation false, drop ALL capabilities and add NET_BIND_SERVICE; label the namespace for the restricted Pod Security Standard and fix what it rejects."],
            "auth can-i answers yes for list and no for delete, the reader Pod lists Pods, the second Pod has no token mounted, and the hardened Pod runs in the restricted namespace.",
            "Delete the namespace app."),
    ],
    "quiz": {"focus": [
        "Authentication, authorization and admission in order",
        "Role versus ClusterRole",
        "RoleBinding to a ServiceAccount",
        "kubectl auth can-i with --as",
        "Bound ServiceAccount tokens and kubectl create token",
        "Turning off token automount",
        "runAsNonRoot and runAsUser",
        "Dropping and adding Linux capabilities",
        "readOnlyRootFilesystem and allowPrivilegeEscalation",
        "Pod Security Admission labels",
    ]},
})

# ------------------------------------------------------------------------------------------------ 13
S.append({
    "title": "Services and network policies",
    "lessons": [
        R("k8s-core.17", ["D5"]),
        R("k8s-core.18", ["D5"]),
        R("k8s-core.19", ["D5"]),
        N("k8s-dev.17", "Troubleshooting access to an app: Service selectors, ports, EndpointSlices and DNS", 7,
          "Find and fix why a Service doesn't reach its Pods, step by step from DNS to the container port.",
          ["the path: client, DNS name, Service port, EndpointSlice, Pod IP, targetPort, container process",
           "no endpoints: the selector doesn't match the Pod labels, or the Pods aren't ready; kubectl get endpointslices -l kubernetes.io/service-name=web",
           "wrong ports: port is what clients use, targetPort must match the container's listening port (or a named port)",
           "DNS: web, web.ns, web.ns.svc.cluster.local; test with kubectl run tmp --rm -it --image=busybox:1.37 -- nslookup web.ns",
           "test from inside: wget -qO- http://web.ns:80 from a temporary Pod; from outside with port-forward or a NodePort",
           "the Endpoints API is deprecated since v1.33: read EndpointSlices; a NetworkPolicy can also be the reason traffic stops"],
          "a request travelling a pipeline of six checkpoints; each checkpoint flashes red for one common fault and the fix turns it green.", ["D5"]),
        R("k8s-security.06", ["D5"]),
        R("k8s-security.07", ["D5"]),
    ],
    "labs": [
        LAB("Lab: Fix a broken Service and lock traffic down with NetworkPolicies", 4, 25,
            ["Install Calico in a new kind cluster created with the default CNI disabled (lab guide config), so NetworkPolicies are enforced.",
             "Apply the lab's frontend, backend and db Deployments and the backend Service, find why the Service has no endpoints and fix both the selector and the targetPort.",
             "Add a default-deny ingress policy to the namespace, then allow frontend to backend on port 8080 and backend to db on 5432 only.",
             "Add an egress policy for backend that allows DNS on port 53 and db only, and prove each allowed and blocked path from temporary Pods."],
            "wget from frontend to backend works, wget from frontend to db times out, and backend can still resolve names and reach db.",
            "Delete the namespace; delete this second kind cluster when done, or keep it for the next lab."),
    ],
    "quiz": {"focus": [
        "ClusterIP, NodePort and LoadBalancer",
        "port, targetPort and nodePort",
        "A Service with no endpoints",
        "Reading EndpointSlices",
        "Service DNS names across namespaces",
        "Testing a Service from a temporary Pod",
        "Default deny for ingress",
        "podSelector and namespaceSelector together or separately",
        "Allowing DNS in an egress policy",
        "Why a NetworkPolicy needs a CNI that enforces it",
    ]},
})

# ------------------------------------------------------------------------------------------------ 14
S.append({
    "title": "Ingress and the Gateway API",
    "lessons": [
        R("k8s-core.20", ["D5"]),
        N("k8s-dev.18", "Ingress rules in depth: hosts, paths, pathType, ingressClassName and default backends", 7,
          "Write Ingress rules that route hosts and paths to the right Services, and troubleshoot one that doesn't.",
          ["an Ingress only works with an Ingress controller; ingressClassName picks it; kubectl get ingressclass",
           "kubectl create ingress web --class=nginx --rule='shop.example.com/api*=api:8080' --rule='shop.example.com/=web:80' $do",
           "pathType Prefix, Exact and ImplementationSpecific, and which rule wins",
           "host rules and a defaultBackend for everything else; TLS with a Secret of type kubernetes.io/tls",
           "testing with curl -H 'Host: shop.example.com' http://<controller-address>/api, and reading kubectl describe ingress for backends",
           "the community Ingress NGINX controller was retired in March 2026; the Ingress API stays and other controllers implement it, and Gateway API HTTPRoute is the successor"],
          "one entry door with a signpost: host and path rules send arrows to three Services, and unmatched traffic goes to a default backend.", ["D5"]),
        R("k8s-core.21", ["D5"]),
    ],
    "labs": [
        LAB("Lab: Route two hosts and three paths with Ingress", 2, 20,
            ["Install an Ingress controller that is still maintained (Traefik, or the controller the lab guide names) in the kind cluster with ports 80 and 443 mapped to your computer.",
             "Deploy web, api and docs Deployments with Services, and create one Ingress with the host shop.local for / and /api, and docs.local for /, using pathType Prefix and the controller's ingressClassName.",
             "Add a defaultBackend and a TLS section with a self-signed certificate Secret for shop.local.",
             "Test every route with curl -H Host and curl -k --resolve, then fix a deliberately wrong service port in the lab's broken Ingress."],
            "curl to shop.local/api reaches api, shop.local/ reaches web, docs.local reaches docs, an unknown host reaches the default backend, and HTTPS answers for shop.local.",
            "Delete the Ingress, Services and Deployments; keep the controller or delete the cluster."),
    ],
    "quiz": {"focus": [
        "Why an Ingress needs a controller",
        "ingressClassName",
        "pathType Prefix versus Exact",
        "Host-based and path-based rules",
        "The default backend",
        "TLS Secrets for Ingress",
        "kubectl create ingress rule syntax",
        "Testing with a Host header",
        "What the Ingress NGINX retirement means",
        "HTTPRoute as the successor to Ingress",
    ]},
})

# ------------------------------------------------------------------------------------------------ 15
S.append({
    "title": "Exam strategy and timed practice",
    "lessons": [
        L("Timed drill 1: design, build and deploy tasks under exam conditions", 7,
          "Work five exam-style tasks against the clock with the habits that save minutes: context first, generate YAML, verify, move on.",
          ["the routine for every task: read the whole task, ssh to the named host, set the context and namespace, solve, verify, exit",
           "task 1: a multi-container Pod with a native sidecar and a shared emptyDir",
           "task 2: a CronJob with a time zone, Forbid and history limits from a generated YAML",
           "task 3: build and save an image as an OCI archive with Podman from a given Dockerfile you must change",
           "task 4: a rolling update with maxSurge and a rollback to a named revision",
           "task 5: a Helm install with values and a Kustomize overlay that changes an image tag",
           "time budget: weight times 120 minutes; flag and skip a task that passes its share"],
          "a split screen: the task text on the left, the terminal on the right, and a countdown with a check mark after each verified task.", ["D1", "D2"]),
        L("Timed drill 2: configuration, security, observability and networking tasks", 7,
          "Work five more exam-style tasks covering the other domains, including two that need careful troubleshooting.",
          ["task 1: a ConfigMap and Secret consumed as env and files, with a restart to pick up a change",
           "task 2: a ServiceAccount, Role and RoleBinding checked with auth can-i, and a securityContext with dropped capabilities",
           "task 3: a ResourceQuota that blocks a Deployment, fixed with requests and limits",
           "task 4: probes added to a Deployment and a crashing Pod diagnosed with logs --previous and events",
           "task 5: a Service with no endpoints and a NetworkPolicy that allows only one client, then an Ingress rule",
           "after the drill: write a gap list by domain and practise the slowest commands again; use both Killer.sh sessions in the last two weeks"],
          "a domain scorecard filling in as each task is verified, with two red cells turning into a short gap list.", ["D3", "D4", "D5"]),
        R("core-exam.06"),
        R("core-exam.07"),
        R("core-exam.08"),
    ],
    "labs": [
        LAB("Lab: A 40-minute mini mock exam", 2, 40,
            ["Set a 40-minute timer and work the eight tasks in the lab guide in the order you choose, one domain each and three from D4.",
             "For every task, set the namespace first, generate YAML where you can and verify before moving on.",
             "Skip and flag any task that takes more than 6 minutes; come back at the end.",
             "Score yourself with the guide's checks and write a gap list by domain."],
            "Every task you finished passes its check command from the guide, and you have a written gap list by domain.",
            "Delete the namespaces mock-1 to mock-8."),
    ],
    "quiz": {"focus": [
        "The routine at the start of every task",
        "Budgeting time by task weight",
        "When to skip and flag a task",
        "Verifying before moving on",
        "Using the allowed documentation quickly",
        "Copy and paste in the exam terminal",
        "Generating YAML for speed",
        "Using Killer.sh sessions well",
        "Turning a mock result into a gap list",
        "What to do on exam day before you start",
    ]},
})


OUTLINE = {
    "slug": SLUG,
    "title": "CKAD: Certified Kubernetes Application Developer Exam Prep",
    "subtitle": "Hands-on preparation for the CKAD exam on Kubernetes v1.37: build, deploy, configure, secure, observe and expose applications from the command line, with exam-style labs on your own cluster",
    "level": "intermediate",
    "project": "A kind practice cluster on your own computer where you build an image, ship it with rolling updates, "
               "blue/green, canary, Helm and Kustomize, configure and secure it, observe and debug it, and expose it "
               "through Services, NetworkPolicies and Ingress, ending in a timed mini mock exam",
    "prerequisites": [],
    "exam": {"code": "CKAD", "domains": [
        {"tag": "D1", "name": "Application Design and Build", "weight": "20%"},
        {"tag": "D2", "name": "Application Deployment", "weight": "20%"},
        {"tag": "D3", "name": "Application Observability and Maintenance", "weight": "15%"},
        {"tag": "D4", "name": "Application Environment, Configuration and Security", "weight": "25%"},
        {"tag": "D5", "name": "Services and Networking", "weight": "20%"},
    ]},
    "page": {
        "description": (
            "<p>Pass the Certified Kubernetes Application Developer (CKAD) exam by doing what it tests: solving "
            "application tasks on a live Kubernetes cluster with kubectl, against the clock. The course follows the "
            "CNCF curriculum v1.37 and its five domains: Application Design and Build, Application Deployment, "
            "Application Observability and Maintenance, Application Environment, Configuration and Security, and "
            "Services and Networking.</p>"
            "<p>You practise on your own free kind cluster from the first section. You build and save images with "
            "Docker and Podman, choose the right workload, write multi-container Pods with native sidecars, ship "
            "with rolling updates, blue/green and canary releases, Helm 4 and Kustomize, add probes and debug with "
            "kubectl debug, configure apps with ConfigMaps and Secrets, set quotas, lock them down with service "
            "accounts, RBAC and securityContext, and expose them with Services, NetworkPolicies and Ingress. The "
            "course ends with two timed drills and a mini mock exam.</p>"
        ),
        "highlights": [
            "Follows the five domains and weights of the current CKAD curriculum (v1.37)",
            "Exam-speed kubectl from the first lesson: imperative commands and generated YAML",
            "Hands-on labs on a free kind cluster on your own computer",
            "A 10-question quiz with explained answers after every section",
            "Current Kubernetes: native sidecars, EndpointSlices, Helm 4 and the Ingress NGINX retirement",
            "Two timed drills and a mini mock exam, plus two full practice exams",
        ],
        "who_this_is_for": [
            "Developers and DevOps engineers preparing for the CKAD exam",
            "Anyone who deploys applications to Kubernetes and wants to do it fluently",
            "CKA candidates who want the application side in depth",
        ],
        "prerequisites": [
            "Comfort with the Linux command line and a text editor such as vim",
            "Basic container knowledge: what an image and a container are",
            "A computer with Docker or Podman and about 8 GB of memory for a three-node kind cluster",
        ],
        "learning_outcomes": [
            "Build, modify and save container images with Docker and Podman",
            "Choose and configure Deployments, DaemonSets, StatefulSets, Jobs and CronJobs",
            "Design multi-container Pods with init containers and native sidecars, and use volumes",
            "Release with rolling updates, blue/green and canary, and deploy with Helm and Kustomize",
            "Add probes, read logs and events, monitor with kubectl top and debug with kubectl debug",
            "Configure apps with ConfigMaps, Secrets, requests, limits, quotas and custom resources",
            "Secure apps with ServiceAccounts, RBAC, securityContext and Pod Security Admission",
            "Expose and troubleshoot apps with Services, NetworkPolicies and Ingress",
        ],
        "seo_title": "CKAD Exam Prep Course: Certified Kubernetes Application Developer",
        "seo_description": "Prepare for the CKAD exam on Kubernetes v1.37 with hands-on kind labs: images, workloads, Helm, Kustomize, probes, debugging, config, security, Services and Ingress.",
        "tools": ["Kubernetes", "kubectl", "Docker", "Podman", "kind", "Helm", "Kustomize"],
    },
    "sections": S,
    "notes": [
        "Built from the CNCF CKAD curriculum v1.37 (generator/inputs/exam-guides/ckad-exam-prep.md, read 23 Dec 2026): Application Design and Build 20%, Application Deployment 20%, Application Observability and Maintenance 15%, Application Environment, Configuration and Security 25%, Services and Networking 20%. The exam is performance-based on Kubernetes v1.37: show the kubectl command, the YAML it generates and how to verify it.",
        "Labs run on a kind cluster on the learner's computer (lab 01-1), one control plane and two workers; the NetworkPolicy lab uses a second kind cluster with Calico. Every lab is an exam-style task with a check; the final lab is a timed mini mock exam.",
        "Shared lessons (generator/inputs/k8s-shared.md): this course writes k8s-dev.01-.18 and reuses CB31's k8s-core.* and CB35's k8s-security.* lessons, plus core-exam.03, .05-.08 and core-containers.03, .06. Course lessons are ckad-exam-prep.NN.",
    ],
    "source": "planned in a Claude session from the CNCF CKAD curriculum v1.37; content written in Claude Code sessions (owner, 22 Dec)",
}


def main() -> int:
    errs = validate_outline(OUTLINE)
    if errs:
        print("problems:\n  " + "\n  ".join(errs))
        return 1
    save_outline(OUTLINE)
    return 0


if __name__ == "__main__":
    sys.exit(main())
