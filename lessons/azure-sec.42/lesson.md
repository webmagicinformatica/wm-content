# Defender for Containers: posture, vulnerability assessment, runtime protection and gated deployment

A developer pushes a new image to a registry on Friday afternoon. It has a critical vulnerability in an old library, and by Monday it's running in production with a privileged security context. Somewhere in that path, someone should have noticed. **Defender for Containers**, a plan in **Microsoft Defender for Cloud**, puts a check at each step: in the registry, at the cluster's door and inside the running pod.

## The plan's components

When you enable Defender for Containers on a subscription (Environment settings > Defender plans > Containers), you choose its components under **Settings**:

| Component | What it gives you | Agent? |
|---|---|---|
| **Agentless discovery for Kubernetes** | API-based inventory of clusters, configurations and deployments | No |
| **Kubernetes API access** | Lets Defender read the cluster's API and audit data | No |
| **Registry access** | Lets Defender pull and scan images in registries | No |
| **Defender sensor** | A DaemonSet on every node that collects runtime events | Yes |
| **Azure Policy for Kubernetes** | Admission-time checks of workloads against best practices (data plane hardening) | Add-on |

The sensor and the Azure Policy add-on can be deployed automatically, or with built-in Azure Policy definitions, or per cluster (for example with Helm). Check the current documentation for the exact options on each cluster type.

## Vulnerability assessment

Defender for Containers scans images **agentlessly**, using **Microsoft Defender Vulnerability Management**. It covers:

- Images in **Azure Container Registry**, **Amazon ECR**, **Google Artifact Registry** and other supported registries.
- **Running containers**, refreshed daily (registry-agnostic scanning of running containers is in preview in multicloud environments).
- Supported Kubernetes nodes.

New images are scanned quickly after push, results are refreshed daily, and findings cover OS packages and language packages. The findings are also associated with the image in the registry, which is what gated deployment uses. Look for recommendations such as **Container images in Azure registry should have vulnerability findings resolved** and the equivalent for running images.

## Posture

Defender continuously compares cluster configuration with best practice and raises **Kubernetes recommendations**: control plane settings, privileged containers, containers running as root, missing resource limits. With **Defender CSPM**, the same data feeds the cloud security graph, so you get **attack paths** (for example an internet-exposed pod with a critical vulnerability that can reach a storage account) and can hunt with the **cloud security explorer**.

## Runtime threat protection

Detections come from two sources: the **Defender sensor** on each node, and agentless analysis of the **Kubernetes audit logs**. Examples:

- A container running crypto-mining software, or a suspicious process starting inside a container.
- A privileged container or a sensitive host path mount being created.
- Anomalous Kubernetes API activity, such as creation of a high-privileged role or an exposed Kubernetes dashboard.

Sensor-based features also include antimalware, suspicious DNS detection, and **binary drift** detection and blocking (a process that wasn't in the original image). Alerts are mapped to MITRE ATT&CK and are investigated in **Microsoft Defender XDR**. Alerts only cover activity after you enabled the plan.

## Gated deployment

Gated deployment uses an **admission controller** in the cluster to check an image before Kubernetes admits it:

1. Defender scans the image and attaches its findings.
2. Someone, or a pipeline, deploys the image.
3. The admission controller evaluates the image against **gated deployment rules**.
4. If a rule matches, the action runs: **Audit** lets it in and records an event; **Deny** blocks it.

After the prerequisites are met, a default **audit** rule flags images with high or critical vulnerabilities. You add custom rules with a scope (cloud, cluster, namespace), the vulnerability conditions, and exemptions. Start in audit, review events, then switch to deny.

## Supported clusters

- **AKS**: sensor deployed as an AKS add-on.
- **Amazon EKS** and **Google GKE**: through the AWS and GCP connectors.
- **Arc-enabled Kubernetes** (on-premises or other clouds): through Arc extensions.

## Worked example

Contoso enables Defender for Containers on its production subscription, with all components on.

1. A developer pushes `orders:2.4` to Azure Container Registry. Within minutes, Defender reports a critical CVE in an OpenSSL package.
2. Contoso has a gated deployment rule: **Deny** critical vulnerabilities in the `prod` namespace. The deployment of `orders:2.4` is blocked and an event is logged.
3. The developer rebuilds on a patched base image; `orders:2.5` is clean and admitted.
4. A week later, the sensor raises an alert: a process not in the image started in an `orders` pod and connected to a mining pool. The SOC isolates the workload and investigates in Defender XDR.

## Try it

1. In a test subscription, open Environment settings > Defender plans and select **Settings** for Containers. Read each component's description.
2. If you have a small AKS cluster, enable the plan and wait for the sensor pods (`kubectl get ds -n kube-system`).
3. Push a test image to a registry and check the vulnerability recommendation after scanning.
4. Clean up: turn the Containers plan off and delete any test cluster and registry.

## Exam tips

- Image scanning, runtime alerts and admission gating are all **Defender for Containers**.
- Runtime detections need the **Defender sensor** (a DaemonSet); discovery and image scanning are agentless.
- **Gated deployment** uses an admission controller with **Audit** or **Deny** rules.
- Attack paths for containers need **Defender CSPM**.

## Key terms

- **DaemonSet**: a Kubernetes object that runs one pod on every node.
- **Admission controller**: code that approves or rejects requests to the Kubernetes API before objects are created.
- **Binary drift**: a process running in a container that wasn't in its original image.
