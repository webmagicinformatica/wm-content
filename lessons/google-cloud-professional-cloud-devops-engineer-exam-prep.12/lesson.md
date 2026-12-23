# CI/CD architecture on Google Cloud: Cloud Build, Cloud Deploy, Artifact Registry and third-party tools

A developer merges a small change on a Friday afternoon. Twenty minutes later it is running in production. Nobody copied files to a server, nobody typed a deploy command, and if something goes wrong, the previous version is one click away. That is what a well-designed CI/CD pipeline gives you. Before you write any build file, it helps to see the whole shape of the system and where each Google Cloud service and third-party tool fits.

## The reference flow

Most pipelines on Google Cloud follow the same four stages. Each stage has one job and hands a clear output to the next.

| Stage | Typical tool | Its job | What it hands on |
|---|---|---|---|
| Source | Git (GitHub, GitLab, Bitbucket or Secure Source Manager) | Hold the code and the review history | A commit |
| Continuous integration (CI) | Cloud Build | Test the commit and build an artifact | A container image or package |
| Artifact storage | Artifact Registry | Store artifacts, scan them, control access | An image digest |
| Continuous delivery (CD) | Cloud Deploy | Promote one release through environments | A rollout on a runtime |

The runtime at the end is usually **Cloud Run** or **Google Kubernetes Engine (GKE)**.

A few rules hold this design together:

- **Build once, deploy many times.** The same image, identified by its **digest** (a SHA-256 hash of its content), moves from staging to production. Only configuration changes between environments.
- **Triggers start the work.** A push or pull request in Git fires a Cloud Build trigger. You don't run builds by hand in a working pipeline.
- **CI and CD are separate.** Cloud Build finishes by creating a Cloud Deploy release. Cloud Deploy then owns the promotion, approvals and rollbacks, with its own history.

Cloud Source Repositories, the older Google-hosted Git service, is no longer offered to new customers, so new designs keep code in an external Git host or in Secure Source Manager. Check the current documentation for which repository hosts Cloud Build can connect to.

## Hybrid and multicloud

Many organizations run clusters outside Google Cloud as well: on another cloud, or in their own data centre. Google Cloud handles these through **fleets**. A fleet is a group of clusters you manage together, and a cluster joins it as a fleet member.

- **GKE attached clusters** let you register existing Kubernetes clusters, such as Amazon EKS or Azure AKS clusters, into a fleet.
- **GKE on other clouds** and GKE on your own hardware run Google-managed Kubernetes outside Google Cloud, also as fleet members.
- **Cloud Deploy** can deploy to fleet member clusters, so one delivery pipeline can promote the same release from a GKE staging cluster in Google Cloud to a production cluster somewhere else.

The value is one pipeline, one release history and one approval process, wherever the workload runs.

## Third-party tools in the picture

The exam names several widely used tools. Know what each one does and where it sits.

- **GitHub and GitLab** hold the source. Cloud Build connects to them through its repository connections and runs triggers on their events.
- **Argo CD** and **Flux** are GitOps controllers. They run inside the cluster, watch a Git repository of Kubernetes configuration, and keep the cluster matching it.
- **kpt** packages Kubernetes configuration so teams can fetch, customise and update it as data, rather than through templates.

## Push-based and pull-based deployment

In a **push-based** design, something outside the cluster pushes the change in. Cloud Deploy works this way: it renders the manifests and applies them to the target, using credentials it holds. Pushing suits Cloud Run (which has no cluster to run a controller in), central approvals, and promotion across many environments with one audit trail.

In a **pull-based** design, also called **GitOps**, an agent inside each cluster pulls the desired state from Git and applies it. No outside system needs credentials to the cluster, and the agent corrects drift when someone changes the cluster by hand. Pulling suits large fleets of clusters and teams that want Git to be the single record of what is deployed.

| Question | Push (Cloud Deploy) | Pull (Argo CD, Flux, Config Sync) |
|---|---|---|
| Who applies the change? | The pipeline | An agent in the cluster |
| Who needs cluster credentials? | The pipeline's service account | Only the in-cluster agent |
| Drift from manual changes | Fixed at the next deploy | Corrected continuously |
| Good fit | Cloud Run, approvals, promotion | Many clusters, Git as the record |

The two can work together. CI can build the image and then commit the new digest to a configuration repository, which Argo CD or Flux then pulls.

## Where security controls sit

Security is not one gate at the end. Each stage has its own control:

1. **Source**: protected branches, required reviews and signed commits.
2. **Build**: a dedicated build service account with only the roles it needs, and private pools for builds that must reach private networks.
3. **Artifacts**: automatic vulnerability scanning by Artifact Analysis, and build provenance that records how the image was made.
4. **Deploy**: Binary Authorization to allow only trusted images, approvals on production targets, and separate IAM per environment.
5. **Runtime**: secrets read from Secret Manager by the service's own identity, never baked into the image.

## Worked example

A retail team runs a web service on Cloud Run and a stock service on GKE clusters in Google Cloud and on another cloud. A sensible design:

- Code lives in GitHub. A Cloud Build trigger runs tests on every pull request and builds on every merge to `main`.
- Images go to one regional Artifact Registry repository, are scanned on push and are referenced by digest.
- Cloud Build's last step creates a Cloud Deploy release. The delivery pipeline promotes it from staging to production, with an approval on production.
- The other cloud's cluster is attached to the fleet, so the same release reaches it. If the team later grows to dozens of clusters, they can switch those clusters to Config Sync or Argo CD pulling from a configuration repository.

## Try it

You only read here, so nothing is created and nothing costs money.

1. In Cloud Shell, list your build history: `gcloud builds list --limit 5`.
2. List your registries: `gcloud artifacts repositories list`.
3. List delivery pipelines in a region: `gcloud deploy delivery-pipelines list --region us-central1`.
4. On paper, draw your own flow: source, CI, artifact store, CD and runtimes. Mark one security control at each stage.
5. Clean up: nothing was created, so there is nothing to delete.

## Exam tips

- "Least operational effort" for CI/CD on Google Cloud usually means Cloud Build, Artifact Registry and Cloud Deploy together.
- "Same artifact in every environment" points to deploying by image digest and promoting one Cloud Deploy release.
- "Many clusters, Git as the source of truth, correct drift automatically" points to pull-based GitOps: Config Sync, Argo CD or Flux.
- "Deploy one release to clusters on another cloud" points to attaching them to a fleet and targeting them from Cloud Deploy.
- Match the security control to the stage the question describes; a scanning answer doesn't fix a source-control problem.

## Key terms

- **Continuous integration (CI)**: testing and building every change automatically.
- **Continuous delivery (CD)**: promoting a built artifact through environments in a controlled way.
- **Image digest**: a content hash that identifies one exact image.
- **Fleet**: a group of clusters, inside or outside Google Cloud, managed together.
- **GitOps**: a pull-based model where an agent keeps a cluster matching a Git repository.
- **kpt**: a tool for packaging and customising Kubernetes configuration as data.
