# Security scans in the pipeline: Amazon Inspector, SBOMs, secret scanning and quality gates

A container image goes to production with a library that has a published critical vulnerability. The team finds out three weeks later, from a security report. The image was scanned, but only after it was already running, and nothing in the pipeline was allowed to say no. Security scans earn their place when they run early, produce evidence and can stop a release.

## What to scan, and when

| When | Scan | Finds |
|---|---|---|
| Commit and pull request | **Secret scanning** | Access keys, passwords and tokens in code |
| Commit and pull request | **Static analysis (SAST)** | Insecure code patterns such as injection |
| Build | **Dependency scanning (SCA)** and **SBOM** | Known vulnerabilities in libraries |
| Build | **Image scanning** | Vulnerable operating system and language packages in containers |
| Build | **Infrastructure as code checks** | Unencrypted buckets, open security groups in templates |
| Test environment | **Dynamic testing (DAST)** | Problems visible only in the running application |

## Amazon Inspector in the pipeline

**Amazon Inspector** scans continuously for software vulnerabilities and unintended network exposure across Amazon EC2 instances, container images in Amazon ECR, AWS Lambda functions and, with **Inspector code security**, source code repositories (static analysis, dependency and infrastructure as code checks). Amazon CodeGuru Security was discontinued on 20 November 2025, and AWS points to Inspector code security instead.

For pipelines, Inspector has a CI/CD integration:

1. **`inspector-sbomgen`** creates a **software bill of materials (SBOM)** from a container image, a directory or an archive, in CycloneDX or SPDX format. An SBOM is a list of every component and version in your software.
2. The **Inspector Scan API** takes that SBOM and returns known vulnerabilities with severities.
3. Your build step counts findings by severity and **exits non-zero** if anything is above your threshold.

```bash
./inspector-sbomgen container --image orders-api:candidate -o sbom.json
aws inspector-scan scan-sbom --sbom file://sbom.json --output-format CYCLONE_DX_1_5 > findings.json
python3 scripts/gate.py findings.json --fail-on CRITICAL,HIGH
```

Keep the SBOM as a build artifact: it is evidence of what shipped, and it lets you answer "are we affected?" the day a new vulnerability is announced.

## Amazon ECR scanning

- **Basic scanning**: scans an image for operating system vulnerabilities on push or on demand.
- **Enhanced scanning**: Amazon Inspector scans operating system and programming language packages, and **rescans continuously** as new vulnerabilities are published, not only on push.

## Secrets and infrastructure checks

- Catch secrets before they reach the repository with pre-commit hooks and the Git provider's secret scanning and push protection. Never put credentials in buildspecs or plain-text environment variables; read them from AWS Secrets Manager or Parameter Store at build time.
- Check templates before deployment with **cfn-lint**, **AWS CloudFormation Guard** rules and **cdk-nag** for AWS CDK apps. Each exits non-zero on a violation, so it works as a gate.

## Acting on findings

Inspector can also **export SBOMs** for the resources it already scans (such as ECR images) to an S3 bucket, in CycloneDX or SPDX format. It sends findings to **AWS Security Hub** (the older product is now called Security Hub CSPM) and **Amazon EventBridge**, so you can notify owners or open tickets automatically. **Suppression rules** hide findings you have reviewed and accepted, so the gate doesn't fail forever on a risk you've decided to carry.

## Try it

1. In the Amazon ECR console, open **Private registry > Settings > Scanning** and look at whether basic or enhanced scanning is set.
2. Push or pick an image in a test repository and open its vulnerability findings.
3. Note the most severe finding and the package that causes it.
4. Clean up: delete the test repository if you created one, and turn enhanced scanning off if you turned it on only for this exercise.

## Exam tips

- "Fail the build if the image has critical vulnerabilities, before pushing to production": **inspector-sbomgen** plus the **Inspector Scan API** in a CodeBuild step with a severity gate.
- "Rescan images already in the registry when new CVEs appear": **ECR enhanced scanning** with Amazon Inspector.
- Answers that name **CodeGuru Security** are out of date; scanning code is now **Inspector code security**.
- Template checks before deployment: **cfn-lint**, **CloudFormation Guard**, **cdk-nag**.

## Key terms

- **SBOM**: a software bill of materials, the list of components and versions in a piece of software.
- **SAST / DAST**: static testing of code, and dynamic testing of a running application.
- **SCA**: software composition analysis, checking third-party dependencies.
- **Suppression rule**: a rule that hides accepted findings.
