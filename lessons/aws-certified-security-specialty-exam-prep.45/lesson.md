# Amazon Inspector: vulnerability scanning for EC2, container images and Lambda

A new critical vulnerability is announced in a popular library on a Monday morning. Your manager asks two questions: "Are we affected?" and "Which systems do we fix first?" Answering by hand means logging in to servers and reading package lists. Amazon Inspector answers both continuously, for EC2 instances, container images and Lambda functions.

## What Inspector scans

Amazon Inspector is a vulnerability management service. Once activated, it discovers resources and scans them automatically. There is nothing to schedule.

| Resource | How it is scanned |
|---|---|
| **EC2 instances** | **Agent-based**, through the **SSM Agent** on managed instances, or **agentless**, from snapshots of the EBS volumes, for instances without the agent. The hybrid scan mode uses both. Also **network reachability** for every instance. |
| **ECR container images** | **Enhanced scanning**: on push, and continuously for a re-scan duration you choose, as new vulnerabilities are published. |
| **Lambda functions** | **Standard scanning** of the packages in functions and layers, and **code scanning** of your own code for issues such as injection flaws and hard-coded secrets. |

It finds two main kinds of problem:

- **Package vulnerabilities**: software with a known CVE (Common Vulnerabilities and Exposures) entry, with the fixed version where one exists.
- **Network reachability**: ports on an EC2 instance that can be reached from outside the VPC, with the path.

Inspector rescans when something changes: a new package, a new image push, or a new CVE in its database.

## The Inspector score

Every vulnerability has a **CVSS** base score, a standard severity from 0 to 10 published with the CVE. The base score knows nothing about your environment.

The **Inspector score** starts from the CVSS base score and adjusts it with what Inspector sees:

- **Network reachability**: a vulnerable service on an instance reachable from the internet scores higher than one on an isolated instance.
- **Exploitability**: whether a public exploit is known, and the likelihood of exploitation.

So the same CVE can have a high Inspector score on an internet-facing server and a lower one on an internal batch server. Sort by Inspector score to decide what to fix first.

## More than findings

- **SBOM export**: Inspector can export a software bill of materials (SBOM), the list of every package in your resources, in CycloneDX or SPDX format, to an S3 bucket. It is encrypted with a KMS key you provide.
- **CIS benchmark assessments**: on-demand or scheduled checks of EC2 operating systems against CIS benchmarks, through the SSM Agent.
- **Suppression rules** hide findings that match criteria you choose, for example low severity findings in a sandbox account. Suppressed findings are not deleted.
- **Multiple accounts**: in AWS Organizations, choose a **delegated administrator** account. It can activate Inspector for members, turn it on automatically for new accounts, and see all findings.
- **Integrations**: findings go to AWS Security Hub and to Amazon EventBridge, so you can open tickets or start remediation automatically.

## Inspector in CI/CD

You don't have to wait for an image to reach ECR. Inspector can scan in the pipeline: a build step generates an SBOM of the image with the Inspector SBOM generator, and the Inspector Scan API checks it and returns vulnerabilities. Fail the build when critical findings appear. AWS also provides plugins for some CI tools; check the current documentation.

## Worked example

A team activates Inspector for EC2, ECR and Lambda through the delegated administrator, for all accounts.

1. A CVE is announced in a library used by many images. Within hours, findings appear for the images that contain it, with the fix version.
2. The team sorts by Inspector score. One web server is internet-reachable, so its score is high. A batch server with the same package is internal, so its score is lower. The web server is patched first.
3. An EventBridge rule sends critical findings to the team's ticketing queue.
4. After patching, Inspector rescans and the findings move to **Closed**.

From the CLI:

```bash
aws inspector2 enable --resource-types EC2 ECR LAMBDA

aws inspector2 list-findings \
  --filter-criteria '{"severity":[{"comparison":"EQUALS","value":"CRITICAL"}]}' \
  --sort-criteria '{"field":"INSPECTOR_SCORE","sortOrder":"DESC"}' \
  --max-results 10
```

## Try it

A new account gets a 15-day free trial. Note when it ends.

1. In the console in us-east-1, open **Amazon Inspector** and choose **Get started > Activate Inspector**, or check the **Account management** page if it is already active.
2. Open **Findings > By vulnerability** and **By instance** or **By container image** to see what is there. A new account may have none.
3. Open **Usage** to see what the trial covers.
4. Clean up: if you don't plan to use it, go to **General settings** and choose **Deactivate Inspector** before the trial ends.

## Exam tips

- EC2 agent-based scanning needs the SSM Agent and a managed instance. Agentless scanning covers instances without it.
- Inspector score adjusts CVSS for your environment. Prioritise by Inspector score, not by CVSS alone.
- ECR basic scanning scans on push. Enhanced scanning with Inspector also rescans continuously.
- Use a delegated administrator in AWS Organizations for multi-account Inspector with least effort.
- Inspector finds vulnerabilities. GuardDuty finds threats. Don't mix them up.

## Key terms

- **CVE**: a public identifier for a known vulnerability.
- **CVSS**: a standard 0 to 10 severity score for a vulnerability.
- **Inspector score**: CVSS adjusted for reachability and exploitability in your environment.
- **SBOM**: a software bill of materials, the list of packages in a piece of software.
- **Suppression rule**: a filter that hides matching findings without deleting them.
