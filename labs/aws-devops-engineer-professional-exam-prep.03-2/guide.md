# Lab: A security gate: an SBOM from Amazon Inspector SBOM Generator and a vulnerability scan that fails the build

## Goal

Build the security step of a pipeline by hand: generate a software bill of materials (SBOM) for an application with the **Amazon Inspector SBOM Generator** (`inspector-sbomgen`), send it to the **Amazon Inspector Scan API**, and turn the result into a pass or fail exit code that a CodeBuild stage could use as a quality gate.

## Where and cost

- Your own AWS account: AWS CloudShell in us-east-1. Amazon Inspector does not need to be activated for the Scan API.
- About 25 minutes.
- Cost: a few cents at most. Inspector charges a small amount per CI/CD scan (see the Amazon Inspector pricing page); you run three or four.

## Before you start

- Watch the lessons "Security scans in the pipeline: Amazon Inspector, SBOMs, secret scanning and quality gates" and "Testing in the pipeline: unit, integration and quality gates".
- Sign in as your admin identity in **us-east-1** and open CloudShell.

## Step 1: Install the SBOM generator

```bash
mkdir -p ~/dop-sbom && cd ~/dop-sbom
curl -sSLo sbomgen.zip https://amazon-inspector-sbomgen.s3.amazonaws.com/latest/linux/amd64/inspector-sbomgen.zip
unzip -q -o sbomgen.zip
SBOMGEN=$(find . -name inspector-sbomgen -type f | head -1); chmod +x $SBOMGEN
$SBOMGEN --version
```

A version number prints. If the download address has changed, use the one in **Amazon Inspector SBOM Generator** in the Amazon Inspector User Guide.

## Step 2: An application with old dependencies

```bash
mkdir -p app
cat > app/requirements.txt <<'TXT'
django==2.2.0
requests==2.19.0
TXT
$SBOMGEN directory --path ./app -o sbom.json
jq '.components[] | {name, version}' sbom.json
```

The SBOM is a CycloneDX JSON document that lists `django 2.2.0` and `requests 2.19.0` as components. An SBOM is a record of what is inside an artifact; you can store it with the artifact and rescan it later when new CVEs are published, without rebuilding.

## Step 3: Scan the SBOM

```bash
aws inspector-scan scan-sbom --sbom file://sbom.json --output-format CYCLONE_DX_1_5 > scan.json
jq '[.sbom.vulnerabilities[]?.ratings[]?.severity] | group_by(.) | map({(.[0]): length}) | add' scan.json
```

The result counts ratings by severity (a vulnerability can carry more than one rating, from different sources, so the totals can be higher than the number of vulnerabilities), for example `{"critical": 2, "high": 5, "medium": 7, ...}` (numbers vary as new CVEs are published). If your output has the vulnerabilities at the top level instead of under `.sbom`, use `.vulnerabilities[]?` in the `jq` filter.

## Step 4: Turn the scan into a gate

A pipeline stage fails when its command exits with a non-zero code. Write the gate as a script:

```bash
cat > gate.sh <<'SH'
#!/bin/bash
# Fail when the scan has any critical or high finding.
COUNT=$(jq '[(.sbom.vulnerabilities // .vulnerabilities // [])[] | select(any(.ratings[]?; .severity=="critical" or .severity=="high"))] | length' "$1")
echo "critical or high findings: $COUNT"
[ "$COUNT" -eq 0 ]
SH
chmod +x gate.sh
./gate.sh scan.json; echo "exit code: $?"
```

These versions were current when the lab was written. New CVEs are published all the time, so if the gate still finds a critical or high issue in them, look up the newest releases with `pip index versions django` and `pip index versions requests` (the first line shows the latest), put those versions in `requirements.txt`, and run the three commands again. That loop is exactly what the gate is for.

Output: a count above zero and `exit code: 1`. In CodeBuild, these commands go in the `build` phase of the buildspec, and the non-zero exit code fails the build and stops the pipeline.

## Step 5: Fix the dependencies and pass the gate

```bash
cat > app/requirements.txt <<'TXT'
django==5.2.9
requests==2.32.5
TXT
$SBOMGEN directory --path ./app -o sbom.json
aws inspector-scan scan-sbom --sbom file://sbom.json --output-format CYCLONE_DX_1_5 > scan.json
./gate.sh scan.json; echo "exit code: $?"
```

These versions were current when the lab was written. New CVEs are published all the time, so if the gate still finds a critical or high issue in them, look up the newest releases with `pip index versions django` and `pip index versions requests` (the first line shows the latest), put those versions in `requirements.txt`, and run the three commands again. That loop is exactly what the gate is for.

With current versions the gate passes (`critical or high findings: 0`, `exit code: 0`). If a new CVE has been published for these exact versions since this lab was written, upgrade to the newest version on PyPI and scan again: that is the gate doing its job.

## Check your work

- `sbom.json` lists the two dependencies.
- The scan of the old versions found critical or high vulnerabilities and the gate exited with 1.
- After upgrading, the gate exited with 0.

## Clean up

```bash
cd ~ && rm -rf ~/dop-sbom
```

Nothing runs in your account after the lab.

## Troubleshooting

- **`AccessDeniedException` from `scan-sbom`:** your identity needs `inspector-scan:ScanSbom`; the admin identity has it.
- **`ValidationException`:** the file is not valid CycloneDX; check that `sbom.json` starts with `"bomFormat": "CycloneDX"`.
- **The gate always prints 0:** look at `jq 'keys' scan.json` to see where the vulnerabilities are in your output and adjust the path.
