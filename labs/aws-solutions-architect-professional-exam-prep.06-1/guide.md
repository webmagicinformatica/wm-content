# Lab: Amazon ECR scanning and lifecycle policies

## Goal

Create a private repository with scan on push and immutable tags, push two images, preview a lifecycle policy, and see immutability block an overwrite.

## Where and cost

- Your own AWS account: the AWS console and AWS CloudShell in us-east-1.
- About 25 minutes.
- Cost: a few MB of image storage, a fraction of a cent. Basic scanning has no charge.

## Before you start

Sign in as your admin identity in **us-east-1** and open CloudShell, which includes Docker.

## Step 1: Create the repository

1. Open **Amazon ECR > Private registry > Repositories > Create repository**.
2. Repository name: `sap-images`.
3. Image tag mutability: **Immutable**.
4. Under image scanning, turn on **Scan on push** (in newer consoles this is under **Private registry > Settings > Scanning**, with **Basic scanning** and a filter `sap-images` for scan on push).
5. Choose **Create**.

## Step 2: Build and push two images

In CloudShell:

```bash
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)
REPO=$ACCOUNT.dkr.ecr.us-east-1.amazonaws.com/sap-images
aws ecr get-login-password | docker login --username AWS --password-stdin $ACCOUNT.dkr.ecr.us-east-1.amazonaws.com
mkdir -p img && cd img
printf 'FROM public.ecr.aws/docker/library/alpine:3\nRUN echo v1 > /version\n' > Dockerfile
docker build -t $REPO:v1 . && docker push $REPO:v1
printf 'FROM public.ecr.aws/docker/library/alpine:3\nRUN echo v2 > /version\n' > Dockerfile
docker build -t $REPO:v2 . && docker push $REPO:v2
```

You should see `Login Succeeded`, then each push ends with a line showing the tag and a `digest: sha256:...`.

## Step 3: Read the scan findings

1. Open the repository in the console and choose each image.
2. Under **Vulnerabilities** (or **Scan status**), wait until the scan shows **Complete**, then read the findings. A fresh Alpine image often has none or only a few low ones.

Or in CloudShell:

```bash
aws ecr describe-image-scan-findings --repository-name sap-images --image-id imageTag=v1 \
  --query imageScanFindings.findingSeverityCounts
```

An empty result means no findings.

## Step 4: Preview a lifecycle policy

```bash
cat > lifecycle.json <<'EOF'
{"rules":[{"rulePriority":1,"description":"keep newest tagged image",
 "selection":{"tagStatus":"tagged","tagPatternList":["v*"],
 "countType":"imageCountMoreThan","countNumber":1},
 "action":{"type":"expire"}}]}
EOF
aws ecr start-lifecycle-policy-preview --repository-name sap-images --lifecycle-policy-text file://lifecycle.json
sleep 10
aws ecr get-lifecycle-policy-preview --repository-name sap-images --query 'previewResults[].imageTags'
```

The preview lists `["v1"]`: the older image would expire, and `v2` stays. A preview changes nothing; you could apply the rule with `put-lifecycle-policy`.

## Step 5: Try to overwrite a tag

```bash
printf 'FROM public.ecr.aws/docker/library/alpine:3\nRUN echo changed > /version\n' > Dockerfile
docker build -t $REPO:v2 . && docker push $REPO:v2
```

The push fails with an error that the tag `v2` already exists and cannot be overwritten because the repository is immutable. That's the protection: a tag always means the same image.

## Check your work

- Both images show a completed scan.
- The lifecycle preview marks `v1` for expiry.
- Pushing different content as `v2` fails.

## Clean up

```bash
cd ~ && aws ecr delete-repository --repository-name sap-images --force
```

`--force` deletes the repository with its images.
