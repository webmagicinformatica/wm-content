# Hardened AMIs and container images with EC2 Image Builder and Systems Manager

Every new instance in a team starts from a public AMI. Then someone logs in, installs agents, changes SSH settings and patches it by hand. No two servers end up the same, and nobody can say which ones were hardened. The fix is to build security in once, in an image, and launch everything from that image.

## Golden images

A **golden image** is an approved, hardened image that every workload starts from: an Amazon Machine Image (AMI) for EC2, or a container image for ECS, EKS or Lambda.

A good golden image:

- **starts small**: a minimal, supported base such as Amazon Linux 2023. Fewer packages mean fewer vulnerabilities;
- **removes what isn't needed**: unused services, compilers, default accounts, password logins;
- **adds what operations and security need**: the **SSM Agent** (for Session Manager, Patch Manager and Inspector's agent-based scanning), the **CloudWatch agent** for logs and metrics, and your own configuration;
- **is tested** before anyone uses it;
- **is rebuilt regularly**, so it never drifts far from the latest patches.

## EC2 Image Builder

EC2 Image Builder automates building, testing and distributing images. Its parts:

| Part | What it does |
|---|---|
| **Image recipe** | The parent image plus an ordered list of components. A **container recipe** does the same for Docker images. |
| **Component** | A YAML document with build, validate and test phases. AWS provides managed components, including **STIG** hardening components; CIS hardening components are available from CIS through AWS Marketplace. |
| **Infrastructure configuration** | The instance type, instance profile, subnet and security group of the temporary build instance, and where logs go. |
| **Distribution settings** | Which Regions get the image, which accounts or organizational units it is shared with, launch permissions, and the KMS key for encrypted copies. |
| **Image pipeline** | Ties it together and runs on a schedule, or when a newer base image or component version is available. |

Image Builder can also run **Amazon Inspector** scans on each new image, so a vulnerable image is caught before it is shared. **Lifecycle policies** deprecate or delete old images after a number of versions or an age that you choose.

Systems Manager complements this: **Automation** runbooks can patch and create an AMI, and **Parameter Store** can hold the latest approved AMI ID so templates always pick the current one.

## Container images

The same ideas apply to containers:

- Use **minimal base images** and multi-stage builds, so compilers and build tools don't ship.
- **Never put secrets in a layer.** Anything in a layer can be read by anyone who pulls the image, even if a later layer deletes the file. Fetch secrets at runtime from Secrets Manager or Parameter Store.
- Run as a **non-root user**.
- In Amazon ECR, turn on **image scanning**. Enhanced scanning uses Amazon Inspector and rescans continuously as new vulnerabilities are published.
- Turn on **tag immutability**, so `v1.4.2` always means the same image and can't be overwritten.
- **Sign images**, for example with AWS Signer and the open-source Notation tool, and verify signatures before deployment.
- Use ECR **lifecycle policies** to remove old images.

## Keeping images fresh and enforced

- Schedule pipelines, for example weekly, and when the base image changes.
- **Deprecate** and then retire old AMIs, so new launches can't pick them.
- Enforce approved images: the EC2 **Allowed AMIs** setting limits which AMI providers accounts can discover and use, and **declarative policies** in AWS Organizations can enforce it across accounts.

## Worked example

A company builds one golden Amazon Linux 2023 AMI every week:

1. The recipe uses the latest Amazon Linux 2023 AMI as its parent, adds an AWS managed STIG component, the CloudWatch agent and this custom component:

```yaml
name: harden-ssh
description: Turn off SSH password logins
schemaVersion: 1.0
phases:
  - name: build
    steps:
      - name: DisablePasswordAuth
        action: ExecuteBash
        inputs:
          commands:
            - sed -i 's/^#\?PasswordAuthentication.*/PasswordAuthentication no/' /etc/ssh/sshd_config
  - name: validate
    steps:
      - name: CheckPasswordAuth
        action: ExecuteBash
        inputs:
          commands:
            - grep -q '^PasswordAuthentication no' /etc/ssh/sshd_config
```

2. The validate phase fails the build if the setting didn't stick. Tests run on a fresh instance launched from the new AMI.
3. Inspector scans the image. Distribution copies it to two Regions, encrypted with a KMS key, and shares it with the workload accounts' organizational unit.
4. Parameter Store gets the new AMI ID. Launch templates read it, so the next deployment uses the new image.
5. A lifecycle policy deprecates images older than the last few versions.

## Try it

Components are free to create.

1. Save the YAML above as `harden-ssh.yaml` in AWS CloudShell (us-east-1).
2. Create the component: `aws imagebuilder create-component --name harden-ssh --semantic-version 1.0.0 --platform Linux --data file://harden-ssh.yaml`. The output includes the component build version ARN.
3. In the console, open **EC2 Image Builder > Components**, switch the owner filter to Amazon managed, and search for `stig` to see the managed hardening components.
4. Clean up: `aws imagebuilder delete-component --component-build-version-arn <arn-from-step-2>`

## Exam tips

- "Consistent, hardened, automatically patched AMIs across accounts and Regions with least operational overhead" points to an EC2 Image Builder pipeline with distribution settings.
- Secrets in a Dockerfile `ENV` or a deleted file in an earlier layer are still exposed. Fetch secrets at runtime.
- ECR tag immutability stops a trusted tag being overwritten by a different image.
- To stop accounts launching unapproved AMIs, think Allowed AMIs, enforced with declarative policies.

## Key terms

- **Golden image**: an approved, hardened base image for all workloads.
- **Component**: an Image Builder YAML document with build, validate and test steps.
- **Distribution settings**: where and with whom Image Builder shares the output image.
- **Tag immutability**: an ECR setting that prevents image tags from being overwritten.
- **Allowed AMIs**: an EC2 account setting that limits which AMIs can be discovered and used.
