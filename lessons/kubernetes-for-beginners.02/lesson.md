# Production readiness checklist and where to go next

Before every flight, a pilot works through a checklist. Nothing on it is new or clever; the point is never skipping the basics, even on the hundredth flight. Running an app on Kubernetes in production is the same. You have now seen every piece: containers and images, the cluster and kubectl, Pods, workload controllers, networking, configuration and storage, scheduling and scaling, security, packaging and delivery, and operating in production. This checklist puts them in one place, so you can review any app, including your own, before real users depend on it.

## The checklist

### Runs reliably

| Check | Why |
|---|---|
| **Images pinned and scanned**: a fixed version tag, ideally a digest (`image@sha256:...`), scanned for known vulnerabilities | You know exactly what runs, and a re-pushed tag can't change it |
| **Requests and limits** on every container | The scheduler can place Pods, and one Pod can't starve the node |
| **Readiness, liveness and, where needed, startup probes** | Traffic only reaches ready Pods; stuck ones are restarted |
| **At least two replicas** (three for anything critical), **spread** across nodes and zones, with a **PodDisruptionBudget** that leaves room | A node failure or a drain doesn't take the app down |
| **A HorizontalPodAutoscaler** where load changes | Capacity follows demand |
| **Graceful shutdown** | Deploys and drains don't drop requests |

### Is secure

| Check | Why |
|---|---|
| **Config in ConfigMaps, credentials in Secrets**, nothing baked into the image, no plaintext Secrets in Git | The same image runs everywhere, and credentials stay out of history |
| **Least-privilege RBAC** and a dedicated **service account** per app | A compromised Pod or pipeline can do little |
| The namespace enforces the **restricted Pod Security** level | No root, no privilege escalation, dropped capabilities, seccomp |
| **NetworkPolicies**: default deny, then only the traffic you need | A compromised Pod can't reach everything |
| Traffic enters through a **Gateway** with TLS | One managed, observable way in |

### Can be operated

| Check | Why |
|---|---|
| **Persistent data on PersistentVolumes, with tested backups** | A deleted namespace or a broken disk isn't the end |
| **Observability**: logs collected centrally, metrics, dashboards, and **alerts** on what users feel | You hear about problems before your users tell you |
| **A tested rollback**: you have rolled back under load at least once | Recovery is a routine, not an experiment |
| **Deprecated APIs checked** and an **upgrade plan** | The next cluster upgrade doesn't break you |
| **A runbook or README**: how to deploy, roll back and debug | Anyone on call can act |

## Managed as code

All of this lives in **Git**: manifests, a Helm chart or Kustomize overlays, and the values for each environment. Changes go through **pull requests** with review, and a pipeline or a **GitOps** agent such as Argo CD or Flux applies them. Nobody fixes production with `kubectl edit`; if a live change is ever needed in an emergency, it goes back into Git straight away.

## Several checks in one manifest

Many items on the list are a few lines each:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: api
  template:
    metadata:
      labels:
        app: api
    spec:
      serviceAccountName: api
      automountServiceAccountToken: false
      securityContext:
        runAsNonRoot: true
        seccompProfile:
          type: RuntimeDefault
      topologySpreadConstraints:
      - maxSkew: 1
        topologyKey: kubernetes.io/hostname
        whenUnsatisfiable: ScheduleAnyway
        labelSelector:
          matchLabels:
            app: api
      containers:
      - name: api
        image: registry.example.com/my-app/api:2.1.0
        ports:
        - containerPort: 8080
        envFrom:
        - configMapRef:
            name: api-config
        resources:
          requests:
            cpu: 250m
            memory: 256Mi
          limits:
            memory: 512Mi
        readinessProbe:
          httpGet:
            path: /readyz
            port: 8080
        livenessProbe:
          httpGet:
            path: /healthz
            port: 8080
        securityContext:
          allowPrivilegeEscalation: false
          readOnlyRootFilesystem: true
          capabilities:
            drop: ["ALL"]
---
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: api
spec:
  maxUnavailable: 1
  selector:
    matchLabels:
      app: api
```

In production, replace the tag with a digest. With a read-only root filesystem, mount an emptyDir wherever the app must write, such as `/tmp`.

## The capstone

The capstone lab asks you to take the Tasklist app through this checklist, starting from your Helm chart:

1. Review the app against every item and write down the gaps.
2. Close them: pinned images (a digest for Postgres), requests and limits, probes, three API replicas with spread and a PDB, an HPA, config and Secrets, the restricted Pod Security level, NetworkPolicies and a Gateway route.
3. Install the release into a fresh `tasklist-prod` namespace and run the smoke test.
4. Roll out a new version under load with no failed requests, then roll it back.
5. Write a short README: how to deploy, roll back and debug the app.

## Where to go next

The CNCF and the Linux Foundation offer five Kubernetes certifications; holding all five earns the Kubestronaut title. Each is a good way to structure further study:

| Certification | For | Format |
|---|---|---|
| **KCNA**, Kubernetes and Cloud Native Associate | Cloud native fundamentals | Multiple choice |
| **KCSA**, Kubernetes and Cloud Native Security Associate | Security fundamentals | Multiple choice |
| **CKAD**, Certified Kubernetes Application Developer | Building and running apps on Kubernetes | Hands-on, in a terminal |
| **CKA**, Certified Kubernetes Administrator | Installing, running and fixing clusters | Hands-on, in a terminal |
| **CKS**, Certified Kubernetes Security Specialist | Securing clusters and workloads | Hands-on; requires an active CKA |

Check the current exam pages for the curriculum, price and rules. An exam-prep course for the certification you choose is a sensible next step.

Keep learning in between:

- Read the **Kubernetes release blog** for each new minor version, especially the deprecations.
- Use the **official documentation** at kubernetes.io as your main reference.
- Keep a **practice cluster you can break**, and break it on purpose.

## Try it

1. Pick an app you run, or the sample app from the labs.
2. Copy the three checklist tables into its README and mark each row done, missing or not needed.
3. Fix the two most important gaps first, usually probes and resources, then replicas and a PDB.
4. Nothing was created in a cluster, so there is nothing to clean up.

## Common mistakes

- Treating the checklist as a one-time review instead of part of every change.
- Ticking "backups" without ever restoring one.
- Ticking "rollback" without ever rolling back under load.
- Adding replicas without spreading them, so one node failure still takes them all.

## Key terms

- **Production readiness**: an app that runs reliably, securely and can be operated by others.
- **Runbook**: written steps for deploying, rolling back and debugging.
- **KCNA, KCSA, CKAD, CKA, CKS**: the five Kubernetes certifications from the CNCF and the Linux Foundation.
