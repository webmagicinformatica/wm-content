# AMIs and container images: EC2 Image Builder, AMI sharing and Amazon ECR

When every new instance installs software at boot, scale-out is slow and two instances launched a day apart can differ. Baking a **golden image** (a tested AMI for EC2, or a container image) makes launches fast and identical. The operator's job is to build images on a schedule, share them safely, keep them patched, and retire old ones.

## Golden AMIs

An **Amazon Machine Image (AMI)** contains the root volume snapshot (and any extra volumes), the architecture, the virtualisation type and launch permissions.

- **Create** one from a configured instance (EC2 > Actions > Image and templates > Create image). By default EC2 reboots the instance for a consistent file system; choosing no reboot is faster but risks inconsistency.
- AMIs are **Regional**. **Copy** an AMI to use it in another Region; the copy gets a **new AMI ID**, so launch templates in each Region need their own ID. Use **Systems Manager parameters** to look up the current AMI ID by name.
- **Share** an AMI with specific accounts, an organization, or an OU by changing its launch permissions. For **encrypted** AMIs, the snapshots' **customer managed KMS key** must also be shared with those accounts; AMIs encrypted with the default EBS key can't be shared (copy them with a customer managed key first).
- **Deprecate** an AMI to hide it from new users while it keeps working, and **deregister** it when it is no longer needed; then delete its snapshots, which aren't removed automatically. **Recycle Bin** rules can protect AMIs from accidental deregistration.
- **Block public access for AMIs** is an account setting that stops anyone making AMIs public.

## EC2 Image Builder

Image Builder automates building, testing and distributing AMIs and container images.

| Part | What it defines |
|---|---|
| **Image recipe** | the base image (for example the latest Amazon Linux 2023) plus **components** to apply |
| **Components** | build steps (install the agent, harden the OS) and test steps, as YAML documents; AWS provides many |
| **Infrastructure configuration** | instance type, subnet, security group, instance profile and logging for the build |
| **Distribution settings** | target Regions and accounts, AMI name, launch permissions, and optionally updating a **launch template** |
| **Image pipeline** | ties them together on a **schedule** (for example weekly) or when the base image changes |

Each build launches an instance, applies the components, creates the image, launches a fresh instance to run the **tests**, then distributes. Image Builder can also scan images with **Amazon Inspector** and run **lifecycle policies** that deprecate and delete old images.

## Rolling out a new AMI

1. Image Builder creates a new launch template version with the new AMI (or you create it).
2. Set the Auto Scaling group to use the new version (or `$Latest`).
3. Start an **instance refresh** with a minimum healthy percentage, checkpoints and auto rollback.

## Amazon ECR

Amazon Elastic Container Registry stores container images and OCI artifacts.

- **Repositories**, private or public, with IAM and repository policies.
- **Lifecycle policies** expire images by age or count, for example "keep the last 20 tagged images, delete untagged images after 7 days".
- **Image scanning**: **basic** scanning on push, or **enhanced scanning** with **Amazon Inspector**, which scans continuously for operating system and language package vulnerabilities.
- **Tag immutability** stops a tag such as `v1.4.0` being overwritten.
- **Replication** to other Regions and accounts.
- **Pull-through cache** rules cache images from public registries such as Docker Hub or ECR Public in your own registry.
- Images are encrypted at rest, with AWS KMS if you choose.

## Troubleshooting

| Symptom | Cause |
|---|---|
| "AMI not found" in another Region | AMIs are Regional; copy it and use the new ID |
| Other account can't launch a shared AMI | the encrypted snapshot's KMS key isn't shared, or the AMI uses the default EBS key |
| Instances launch with an old AMI | the group uses a pinned launch template version |
| Image Builder build fails | instance profile missing `EC2InstanceProfileForImageBuilder` and SSM permissions, or no internet route from the build subnet; check the logs |
| Can't pull from ECR | missing `ecr:GetAuthorizationToken` and pull permissions, or no route to ECR (VPC endpoints `ecr.api`, `ecr.dkr` and S3 for private subnets) |

## Try it

1. In **EC2 Image Builder**, open **Components** and look at the AWS-owned ones.
2. Create an image recipe on Amazon Linux 2023 with the `amazon-cloudwatch-agent-linux` component (no need to run a pipeline).
3. In **Amazon ECR**, create a private repository and open its **Lifecycle policy** editor.

## Exam tips

- Encrypted AMI for another account: share the AMI and the customer managed KMS key.
- AMI in another Region: copy it; the ID changes.
- Scheduled, tested AMI builds: EC2 Image Builder pipeline.
- Continuous container vulnerability scanning: ECR enhanced scanning with Amazon Inspector.
- Too many old images: ECR lifecycle policies; Image Builder lifecycle policies for AMIs.

## Key terms

- **Golden image**: a pre-built, tested image used for all launches.
- **Launch permission**: who may launch an AMI.
- **Image pipeline**: Image Builder's scheduled build, test and distribute process.
- **Pull-through cache**: an ECR copy of images from an upstream registry.
