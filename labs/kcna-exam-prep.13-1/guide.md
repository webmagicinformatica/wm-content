# Lab: Find your way around the CNCF and the Kubernetes project

**Goal:** use the real community sites the way a contributor would: find a project's maturity level on the CNCF landscape, follow a Kubernetes feature from its KEP to the SIG that owns it and the release it reached, read the release cycle, and find a good first issue.

**Where and cost:** a browser. The pages are public; a GitHub account helps but isn't needed. No cost. About 20 minutes.

## Before you start

- Watch the lessons "The CNCF: governance, the TOC and project maturity", "How Kubernetes is built: SIGs, KEPs, the release cycle and how to contribute" and "A map of the CNCF landscape" first.
- Open a text file or a notes app to write down your answers; the "Check your work" list asks for them.

## 1. Project maturity on the CNCF landscape

1. Open landscape.cncf.io. The landscape groups projects and products by category: Provisioning, Runtime, Orchestration & Management, App Definition and Development, Observability and Analysis, and more.
2. Open the filters and choose **Project: CNCF projects** (the wording may differ slightly), then filter by maturity **Graduated**. Count roughly how many there are. Then switch the filter to **Incubating** and to **Sandbox**.
3. Find the maturity of five projects you met in this course: **Kubernetes**, **Prometheus**, **Argo**, **Knative** and **OpenTelemetry**. Select a project card to see its maturity, the date it joined the CNCF and links to its repository. Write the five levels down.
4. Open cncf.io/projects and compare: the same three levels. Projects enter as **sandbox** (early, experimental), move to **incubating** after showing adoption and a healthy community, and **graduate** after a security audit and a vote of the Technical Oversight Committee (TOC). The TOC decides on project maturity; the Governing Board handles budget and business matters.

## 2. From a feature to its KEP and SIG

5. Go to github.com/kubernetes/enhancements and open the `keps` folder. Each folder is a SIG (`sig-node`, `sig-network`, `sig-apps` and so on) and holds that SIG's Kubernetes Enhancement Proposals.
6. Find the KEP for **sidecar containers**: search the repository's issues for `Sidecar Containers`, or open `keps/sig-node` and look for the folder whose name starts with `753-`. Open its `kep.yaml` and note:
   - `owning-sig` (which SIG owns it);
   - `stage` and `latest-milestone` (how far it has got and in which release);
   - the `milestone` block (the releases where it reached alpha, beta and stable).
   You used this feature in the StatefulSet and sidecar lab (`restartPolicy: Always` on an init container).
7. Open github.com/kubernetes/community and the file `sig-list.md`. Find **SIG Node**: its chairs' GitHub names, its Slack channel and its regular meeting. Anyone can join a SIG meeting.

## 3. The release cycle

8. Open kubernetes.io/releases. Note the newest minor version, the versions still supported and the end-of-life date of the oldest one. Kubernetes ships about three minor releases a year and supports the three newest, each for about 14 months. That is why the course's upgrade lesson matters: clusters must move forward regularly.
9. On the same site, open the release notes or the release blog post for the newest version and find one feature that graduated to stable (GA). Write its name down.

## 4. A first contribution

10. Open github.com/kubernetes/website/issues and filter by the label `good first issue` (select **Labels**, type `good first issue`). Documentation is a common first contribution. Open one issue and read what it asks.
11. Read the contributor guide at kubernetes.dev/docs/guide. Note the two things every first pull request to Kubernetes needs: a signed CNCF Contributor License Agreement (CLA), and an `/lgtm` and `/approve` from reviewers listed in the `OWNERS` files (the Prow bot reads these commands from comments).

## Check your work

You can answer, from your notes:

- The maturity of Kubernetes, Prometheus, Argo, Knative and OpenTelemetry.
- The SIG that owns KEP 753 (sidecar containers) and the release where it reached stable.
- The newest Kubernetes minor version and the oldest one still supported.
- What a first pull request to Kubernetes needs before it can merge.

## Clean up

Nothing to clean up. Keep your notes for the exam review: community and governance questions are part of the Cloud Native Architecture domain.

## Troubleshooting

- **The landscape filters look different.** The site changes its layout from time to time. Use the search box to find each project by name instead; its card still shows the maturity.
- **You can't find KEP 753's folder.** Folder names are `<number>-<short-name>`. Search the repository for `753-` or open issue #753 in kubernetes/enhancements, which links to the KEP.
- **No open `good first issue` issues.** Try the label `help wanted`, or another repository such as kubernetes/kubectl.
