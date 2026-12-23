# EC2 Image Builder: recipes, components, pipelines and distributing AMIs and container images

A security team asks how many of your servers still run last quarter's operating system patches. Each one was built by hand from a base image, then patched by whoever had time, and no two are quite the same. Golden images turn that around: you build one tested, hardened image on a schedule, distribute it everywhere, and replace servers instead of fixing them one by one. EC2 Image Builder automates the whole process.

## The building blocks

| Piece | What it defines |
|---|---|
| **Component** | A YAML document of steps, in the AWS Task Orchestrator and Executor (AWSTOE) format, with `build`, `validate` and `test` phases |
| **Image recipe** | A parent image (for example the latest Amazon Linux 2023 AMI) plus the build and test components to apply |
| **Container recipe** | The same idea for container images, with a Dockerfile template and a target Amazon ECR repository |
| **Infrastructure configuration** | The instance types, subnet, security group, IAM instance profile and log location used while building |
| **Distribution settings** | Which Regions and accounts get the output, launch permissions, and launch templates to update |
| **Image pipeline** | Ties them together and runs on a schedule, on demand, or when a dependency changes |

AWS provides managed components for common tasks, such as updating the operating system, installing the CloudWatch agent, and hardening to CIS or STIG benchmarks. You write your own for application dependencies.

```yaml
name: install-nginx
schemaVersion: 1.0
phases:
  - name: build
    steps:
      - name: Install
        action: ExecuteBash
        inputs:
          commands:
            - dnf install -y nginx
            - systemctl enable nginx
  - name: test
    steps:
      - name: Check
        action: ExecuteBash
        inputs:
          commands:
            - nginx -t
```

## How a pipeline run works

1. Image Builder launches a build instance from the parent image, using the infrastructure configuration.
2. It runs the build phases of each component, then creates the image.
3. It launches a test instance from the new image and runs the test phases. If a test fails, the image is not distributed.
4. With scanning turned on, **Amazon Inspector** scans the new image for vulnerabilities.
5. It distributes the image to the listed Regions and accounts, and can update launch templates to point at it.

Images are versioned semantically (`1.2.0/3`), so you always know which build a server came from.

## Sharing and lifecycle

- **Distribution** copies AMIs to other Regions and shares or copies them to other accounts or whole organizational units.
- **AWS RAM** shares components, recipes and images with other accounts, so a platform team can publish building blocks that application teams reuse.
- **Lifecycle policies** deprecate, disable and delete old images and their snapshots by age or count, so the account doesn't fill with unused AMIs.

## Golden images and immutable infrastructure

A golden image works with immutable deployments:

1. The pipeline builds a new AMI after the monthly patch release, or whenever the parent image changes.
2. Distribution updates the Auto Scaling group's **launch template** to a new version with the new AMI. The group uses it only if it references `$Latest` or `$Default` (and the new version is the default), or if you point it at the new version.
3. An **instance refresh** replaces running instances gradually, with a minimum healthy percentage and automatic rollback.

Nobody patches a running server. You replace it with one built from a tested image.

## Try it

1. In the EC2 Image Builder console, choose **Create image pipeline** and name it `lab-pipeline` with a manual schedule.
2. Choose Amazon Linux 2023 as the parent image and add the managed component `update-linux`.
3. Use default infrastructure settings and distribute only to your current Region.
4. Run the pipeline once, then look at the build log, the test result and the AMI it produced.
5. Clean up: delete the pipeline, recipe and infrastructure configuration, then deregister the AMI and delete its snapshot.

## Exam tips

- "Automate building, testing and distributing hardened AMIs or container images": **EC2 Image Builder**.
- "Make the new AMI available in other Regions and accounts automatically": **distribution settings**.
- "Roll out the new AMI to an Auto Scaling group": update the **launch template**, then run an **instance refresh**.
- "Remove old AMIs and snapshots automatically": **Image Builder lifecycle policies**.

## Key terms

- **Golden image**: a tested, approved base image used to launch all servers of a kind.
- **Component**: a reusable set of build, validate and test steps.
- **Recipe**: the parent image plus the components to apply.
- **Distribution**: copying and sharing the output image to Regions and accounts.
