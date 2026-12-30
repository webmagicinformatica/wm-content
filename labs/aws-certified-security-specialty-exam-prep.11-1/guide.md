# Lab: Scan a container image with Amazon Inspector

**Goal:** turn on Amazon Inspector scanning for Amazon ECR, push an old container image, and read its vulnerability findings: severities, Inspector scores and the versions that fix them.

**Where and cost:** your own AWS account, in the AWS console and AWS CloudShell in your browser, Region **US East (N. Virginia) us-east-1**. About 20 minutes, plus a wait of a few minutes for the scan. Amazon Inspector has a 15-day free trial for a new account; after the trial, ECR scanning is charged per image scanned and rescanned. ECR storage for one small image costs very little. Check the current pricing pages, and note the trial end date in step 1.

**Before you start:**

- Sign in with permissions for Amazon Inspector, Amazon ECR and AWS CloudShell (an administrator role is fine in a lab account).
- Check the Region selector shows **us-east-1**.
- If you completed earlier labs, nothing from them is needed here.

## Step 1: Activate Amazon Inspector for ECR

1. Open the **Amazon Inspector** console and choose **Get started**, then **Activate Inspector**. If Inspector was activated before, open **Account management** instead.
2. On **Account management**, check that **Amazon ECR** scanning shows as activated. If you only want container scanning for this lab, select your account, choose **Deactivate**, and deactivate **Amazon EC2** and **AWS Lambda** scanning. Exact labels may differ in the current console.
3. Open **Usage** (or **Free trial** in some console versions) and write down the date the trial ends.

CLI fallback, in CloudShell (the terminal icon in the console's top bar):

```bash
aws inspector2 enable --resource-types ECR --region us-east-1
aws inspector2 batch-get-account-status --region us-east-1
```

The second command shows the ECR resource state. Wait until it says `ENABLED`.

## Step 2: Create a private ECR repository

1. Open **Amazon ECR > Private registry > Repositories > Create repository**.
2. Repository name: `scs-lab-images`. Image tag mutability: **Immutable**. Leave encryption as the default (AES-256). Choose **Create**.
3. Open **Private registry > Settings > Scanning** (sometimes labelled **Scanning configuration**). It should now show **Enhanced scanning** provided by Amazon Inspector.

CLI fallback:

```bash
aws ecr create-repository --repository-name scs-lab-images \
  --image-tag-mutability IMMUTABLE --region us-east-1
```

The output shows the repository's `repositoryUri`, which ends in `/scs-lab-images`.

## Step 3: Push an old image from CloudShell

An old image has known vulnerabilities, which is what you want to see. CloudShell has Docker installed.

```bash
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
REGISTRY=$ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com

docker pull public.ecr.aws/docker/library/python:3.11.4-slim-bookworm
docker tag public.ecr.aws/docker/library/python:3.11.4-slim-bookworm $REGISTRY/scs-lab-images:py311-old

aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin $REGISTRY
docker push $REGISTRY/scs-lab-images:py311-old
```

What to expect: the pull downloads a few layers; the login prints `Login Succeeded`; the push uploads the layers and ends with a `digest: sha256:...` line.

If the pull fails because the tag is not found, use the same image from Docker Hub (`docker pull python:3.11.4-slim-bookworm`) and change the `docker tag` line to match. Choose an old build of an operating system that is still supported: Inspector stops reporting package findings for an operating system about a year after its vendor discontinues it (Debian 10 "buster" is one).

## Step 4: Read the findings

Scanning usually finishes within a few minutes of the push.

1. Open **Amazon ECR > Repositories > scs-lab-images**, then the `py311-old` image. Its scan status should change to complete, with a count of findings by severity.
2. In the **Amazon Inspector** console, open **Findings > By container image** and choose the image. You'll see a list of findings with a **Severity** and an **Inspector score**.
3. Sort by **Inspector score**, highest first.
4. Open one **Critical** finding (or the highest one you have). Read:
   - the **vulnerability ID** (a CVE number) and its description;
   - the affected **package** and its **installed version**;
   - the **fixed in** version, under remediation. Some findings say no fix is available yet. In either case the practical fix for an old base image is to rebuild on a current one.
   - the CVSS score next to the Inspector score. For a container image there is no network reachability to adjust for, so the two are often close.

CLI fallback, listing the top critical findings with their fixed versions:

```bash
aws inspector2 list-findings --region us-east-1 \
  --filter-criteria '{"ecrImageRepositoryName":[{"comparison":"EQUALS","value":"scs-lab-images"}],"severity":[{"comparison":"EQUALS","value":"CRITICAL"}]}' \
  --sort-criteria '{"field":"INSPECTOR_SCORE","sortOrder":"DESC"}' \
  --max-results 5 \
  --query 'findings[].[inspectorScore,title,packageVulnerabilityDetails.vulnerablePackages[0].name,packageVulnerabilityDetails.vulnerablePackages[0].fixedInVersion]' \
  --output table
```

The table shows a score, a title with the CVE number, a package name and a fixed version (or `NotAvailable`). If it is empty, there are no critical findings yet: wait a minute, or remove the severity filter.

## Step 5: Look at the image's software bill of materials (optional)

Inspector can export an SBOM, the full list of packages it found.

1. In the Inspector console, open **Export SBOMs** (the page name may differ).
2. Filter by resource type **ECR container image** and repository `scs-lab-images`. Choose the **CycloneDX** format.
3. The export needs an S3 bucket and a KMS key that Inspector is allowed to use. If you don't have them already, skip the export: creating a customer managed KMS key adds a monthly charge. The **Findings** view already lists each affected package and version.

If you do export, open the JSON file in S3 and find one of the packages from step 4.

## Check your work

The pushed image shows Inspector findings with severities and fix versions.

## Clean up

Delete the ECR repository (with the image). Deactivate Amazon Inspector before the trial ends if you don't want to pay; remove the local image in CloudShell.

1. Delete the repository and its image:

   ```bash
   aws ecr delete-repository --repository-name scs-lab-images --force --region us-east-1
   ```

2. Remove the local images from CloudShell:

   ```bash
   docker rmi $REGISTRY/scs-lab-images:py311-old public.ecr.aws/docker/library/python:3.11.4-slim-bookworm
   ```

3. If you don't want to keep Inspector: open **Amazon Inspector > General settings** and choose **Deactivate Inspector**, or run `aws inspector2 disable --resource-types ECR --region us-east-1`. Deactivating deletes the findings. The next lab doesn't need Inspector.
4. If you created an S3 bucket or KMS key for the SBOM export, empty and delete the bucket, and schedule the key for deletion.
