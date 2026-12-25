# Lab: Build a golden AMI with an EC2 Image Builder pipeline

## Goal

Create an **EC2 Image Builder** pipeline that starts from the latest Amazon Linux 2023 image, installs an AWS-managed component, runs a test, and produces a versioned AMI. Then launch nothing: you read the image's build log and test results, which is what a deployment pipeline consumes.

## Where and cost

- Your own AWS account: the EC2 Image Builder console and AWS CloudShell in us-east-1.
- About 50 minutes, most of it waiting for the build.
- Cost: a few cents. Image Builder itself has no charge; you pay for the build and test instances (a `t3.small` for about 30 minutes in total), the AMI's 8 GiB snapshot while you keep it, and a few log lines. Deregister the AMI and delete the snapshot at the end.

## Before you start

- Watch the lesson "EC2 Image Builder: recipes, components, pipelines and distributing AMIs and container images".
- Sign in as your admin identity in **us-east-1** and open CloudShell. You need the default VPC (`aws ec2 describe-vpcs --filters Name=is-default,Values=true` lists it).

## Step 1: The instance role for builds

```bash
aws iam create-role --role-name dop-imagebuilder-instance --assume-role-policy-document \
  '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"Service":"ec2.amazonaws.com"},"Action":"sts:AssumeRole"}]}' >/dev/null
for P in AmazonSSMManagedInstanceCore EC2InstanceProfileForImageBuilder; do
  aws iam attach-role-policy --role-name dop-imagebuilder-instance --policy-arn arn:aws:iam::aws:policy/$P
done
aws iam create-instance-profile --instance-profile-name dop-imagebuilder-instance >/dev/null
aws iam add-role-to-instance-profile --instance-profile-name dop-imagebuilder-instance --role-name dop-imagebuilder-instance
```

Image Builder drives the build instance through Systems Manager, so the instance needs `AmazonSSMManagedInstanceCore`; the second policy lets it read components and write logs.

## Step 2: Create the pipeline

1. Open **EC2 Image Builder > Image pipelines > Create image pipeline**.
2. Name: `dop-golden-al2023`. Build schedule: **Manual**. Choose **Next**.
3. Recipe: **Create new recipe**, image type **Amazon Machine Image (AMI)**. Name `dop-golden-al2023`, version `1.0.0`.
4. Base image: **Select managed images**, **Amazon Linux**, image origin **Quick start (Amazon-managed)**, image **Amazon Linux 2023 x86**. Keep **Use latest available OS version**.
5. **Build components**: search and select `amazon-cloudwatch-agent-linux` (owned by Amazon). **Test components**: select `simple-boot-test-linux`. Choose **Next**.
6. Workflows: keep the defaults. Choose **Next**.
7. Infrastructure configuration: **Create a new infrastructure configuration**. Name `dop-ib-infra`, IAM role `dop-imagebuilder-instance`, instance type `t3.small`. Leave the VPC empty (Image Builder uses the default VPC). Leave **Terminate instance on failure** selected.
8. Distribution settings: **Create distribution settings using service defaults** (the AMI stays in us-east-1). Choose **Next**, review and **Create pipeline**.

Console labels change from time to time; if yours differ, follow **Create an image pipeline** in the EC2 Image Builder User Guide.

## Step 3: Run it

Select `dop-golden-al2023` and choose **Actions > Run pipeline**. Open **Images**: the new image `dop-golden-al2023 1.0.0/1` moves through **Building**, **Testing**, **Distributing** and **Available** in 25 to 40 minutes. In **EC2 > Instances** you see the build instance, then a separate test instance launched from the new AMI, each terminated automatically.

## Step 4: Read the result

```bash
IMG=$(aws imagebuilder list-image-build-versions \
  --image-version-arn arn:aws:imagebuilder:us-east-1:$(aws sts get-caller-identity --query Account --output text):image/dop-golden-al2023/1.0.0 \
  --query 'imageSummaryList[0].arn' --output text)
aws imagebuilder get-image --image-build-version-arn $IMG \
  --query 'image.[state.status,outputResources.amis[0].image,imageTestsConfiguration.imageTestsEnabled]' --output text
```

Output: `AVAILABLE`, an AMI ID (`ami-...`) and `True`. In the console, open the image and its **Workflow** and **Output resources** tabs, and follow the link to the CloudWatch log stream: each component's steps and the test result are logged. A downstream pipeline would read the new AMI ID (for example from an Image Builder event in EventBridge) and roll it out with an instance refresh.

## Check your work

- The pipeline produced image `1.0.0/1` with status **Available**.
- The test component ran on a separate instance launched from the new AMI.
- You found the AMI ID and the build log.

## Clean up

1. **Image Builder > Images**: select the image version and choose **Delete**. When asked, also deregister the AMI and delete its snapshot (or do it in **EC2 > AMIs** and **EC2 > Snapshots**).
2. Delete the pipeline `dop-golden-al2023`, then the recipe, the infrastructure configuration `dop-ib-infra` and the distribution settings it created.
3. In CloudShell:

```bash
aws iam remove-role-from-instance-profile --instance-profile-name dop-imagebuilder-instance --role-name dop-imagebuilder-instance
aws iam delete-instance-profile --instance-profile-name dop-imagebuilder-instance
for P in AmazonSSMManagedInstanceCore EC2InstanceProfileForImageBuilder; do
  aws iam detach-role-policy --role-name dop-imagebuilder-instance --policy-arn arn:aws:iam::aws:policy/$P
done
aws iam delete-role --role-name dop-imagebuilder-instance
aws logs delete-log-group --log-group-name /aws/imagebuilder/dop-golden-al2023 2>/dev/null
```

4. **EC2 > Instances**: check that no `Build instance for dop-golden-al2023` or test instance is still running.

## Troubleshooting

- **The build fails with `SSM agent ... not online` or a timeout:** the instance could not reach Systems Manager. Use the default VPC (its subnets have internet access) and check the instance profile has `AmazonSSMManagedInstanceCore`.
- **`dop-imagebuilder-instance` is not in the role list:** the instance profile was created a moment ago; reload the page.
- **The image fails at Testing:** open the test log in CloudWatch Logs; the failed step is named there.
