# Security in the pipeline: Amazon Q Developer and Amazon CodeGuru Security

A developer hard-codes a database password "just for testing", and a template creates an S3 bucket with no encryption. Both reach production, and the security team finds them weeks later in an audit. Every one of those problems was visible in the code the day it was written. Finding it there is cheaper and safer than finding it in production.

## Shift left

**Shifting left** means moving security checks earlier in the delivery process: into the editor, the pull request and the build, rather than only after deployment. Four kinds of thing get scanned:

| What | Examples of problems | AWS options |
|---|---|---|
| Your own code | Injection flaws, weak crypto, hard-coded secrets | Amazon Q Developer, Amazon Inspector code security (formerly Amazon CodeGuru Security) |
| Dependencies | Libraries with known CVEs | Amazon Inspector, Amazon Q Developer |
| Infrastructure as code (IaC) | Unencrypted buckets, open security groups | AWS CloudFormation Guard (cfn-guard), Amazon Q Developer |
| Container images and functions | Vulnerable OS packages | Amazon Inspector |

Static application security testing (**SAST**) reads source code without running it, looking for patterns that lead to vulnerabilities.

## Amazon Q Developer in the editor

Amazon Q Developer is AWS's generative AI assistant for software development. In supported IDEs it can:

- run **security scans** (code reviews) on a file or a whole project, looking for vulnerabilities, exposed secrets, IaC misconfigurations and code quality issues;
- review code **as you write it**, so issues show up while the change is still small;
- explain each finding and **suggest a code fix** you can review and apply.

It catches problems before a commit. It does not replace a gate in the pipeline, because not everyone's editor runs the same checks.

## Amazon CodeGuru Security

Amazon CodeGuru Security is the SAST service the exam guide names. It scanned code for vulnerabilities, gave findings with severity and suggested fixes, and ran from CI/CD pipelines. AWS ended support for it on 20 November 2025. Its job now belongs to two services:

- **Amazon Inspector code security** connects to GitHub and GitLab repositories and scans them with SAST, dependency (software composition) and IaC checks, on a schedule or on each change.
- **Amazon Q Developer** code reviews, in the IDE and on pull requests.

For the exam, know the job, whatever the name: SAST in the pipeline, with findings and fix suggestions, before code is deployed.

## Amazon Inspector in the pipeline

Amazon Inspector can check container images **before** they reach a registry:

1. A build step generates a software bill of materials (SBOM) for the image with the **Inspector SBOM generator** (`inspector-sbomgen`).
2. The **Inspector Scan API** checks the SBOM and returns vulnerabilities.
3. A script fails the build when critical findings appear.

Once the image is in Amazon ECR, Inspector keeps rescanning it, and it scans Lambda functions after deployment.

## AWS CloudFormation Guard

**cfn-guard** is an open-source policy-as-code tool. You write rules, and it checks CloudFormation templates (and other JSON or YAML) against them. A rule that every S3 bucket must have encryption configured:

```
let buckets = Resources.*[ Type == 'AWS::S3::Bucket' ]

rule s3_bucket_encryption when %buckets !empty {
  %buckets.Properties.BucketEncryption exists
}
```

## Gates and exceptions

A scan that only writes a report changes nothing. A **gate** is a pipeline step that fails the build when a rule is broken.

- **Fail on critical** (and often high) findings. Report the rest without blocking, or the team learns to ignore the gate.
- **Track exceptions**: when a finding is accepted, record who accepted it, why, and an expiry date. Suppression rules or a documented allow list keep accepted findings from blocking every build.
- **Same rules everywhere**: run the gate in the pipeline, not only in editors, so no change can skip it.

## Worked example

A team's pipeline for a container service has three gates between build and deploy:

1. **IaC gate**: `cfn-guard validate -d template.yaml -r s3.guard`. A template with an unencrypted bucket fails here.
2. **Code gate**: a SAST scan of the source. A finding of a hard-coded secret fails the build.
3. **Image gate**:

```bash
inspector-sbomgen container --image my-app:1.4.2 -o sbom.json
aws inspector-scan scan-sbom --sbom file://sbom.json \
  --output-format CYCLONE_DX_1_5 > scan.json
```

A short script reads `scan.json` and exits with an error if any vulnerability is rated critical, which stops the pipeline.

One build stops at the image gate: the base image has a critical vulnerability with a fix available. The developer updates the base image, the scan passes, and the deploy continues. Developers using Amazon Q Developer had already fixed the hard-coded secret in the editor, before the pull request.

## Try it

1. Install cfn-guard in AWS CloudShell, following the installation steps in the AWS CloudFormation Guard documentation.
2. Save the rule above as `s3.guard`, and write a `template.yaml` with one `AWS::S3::Bucket` resource and no `BucketEncryption`.
3. Run `cfn-guard validate -d template.yaml -r s3.guard`. It reports the rule as failing.
4. Add `BucketEncryption` to the bucket and run it again. It passes.
5. Clean up: delete `s3.guard`, `template.yaml` and the cfn-guard files you downloaded. Nothing was deployed.

## Exam tips

- "Find vulnerabilities in code before deployment with least effort" points to SAST in the pipeline (CodeGuru Security in the exam guide, Amazon Inspector code security today) or Amazon Q Developer scans in the IDE.
- Scanning container images in CI/CD before they reach ECR: Inspector SBOM generator plus the Inspector Scan API.
- Policy-as-code checks of CloudFormation templates: cfn-guard.
- A gate must fail the build. A report alone doesn't stop anything.

## Key terms

- **Shift left**: moving security checks earlier in development.
- **SAST**: static application security testing, which reads code without running it.
- **Policy as code**: rules written as code and checked automatically.
- **Gate**: a pipeline step that blocks a release when a rule fails.
- **Exception**: an accepted finding, recorded with an owner, a reason and an expiry.
