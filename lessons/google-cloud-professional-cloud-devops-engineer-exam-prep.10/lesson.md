# Cloud Workstations and Cloud Shell: secure developer environments

A new developer joins on Monday. By Wednesday they are still installing tools, their Terraform version differs from everyone else's, and a copy of production data has ended up on a personal laptop. Cloud development environments fix all three: the same tools for everyone, ready in minutes, and code that stays inside your cloud.

## Cloud Shell

**Cloud Shell** is a free browser terminal that runs on a temporary Compute Engine VM managed by Google. You open it from the console toolbar.

- It comes with the **Google Cloud CLI** (`gcloud`), `kubectl`, Terraform, Docker, Git, Python, Node.js and other common tools, already signed in as you.
- Your **home directory** sits on **5 GB of persistent storage** and survives between sessions. Everything outside your home directory is reset each time.
- The **Cloud Shell Editor**, a code editor based on Code OSS, opens in the same tab.
- A `$HOME/.customize_environment` script runs as root when the VM starts, which is a handy way to install a tool you always want.

Its limits matter:

- Sessions end after a period of inactivity, there is a weekly usage limit, and a home directory unused for a long time is deleted. Check the current documentation for the exact numbers.
- It runs as **your** identity, on Google's network, not inside your VPC, so it can't reach private resources directly.
- It is for one person's admin tasks and learning, not a team's managed environment.

## Cloud Workstations

**Cloud Workstations** gives each developer a managed development environment that runs in **your** project and **your** VPC. Three resources build on each other:

| Resource | What it holds | Who manages it |
|---|---|---|
| **Workstation cluster** | The region and the VPC network and subnet; optionally a private endpoint | Platform admin |
| **Workstation configuration** | The template: machine type, disk size, container image, timeouts, service account, public IP setting | Platform admin |
| **Workstation** | One developer's environment, created from a configuration | Developer |

A developer starts their workstation and opens it in the browser or connects a local IDE. Supported IDEs include Code OSS and JetBrains IDEs; check the current documentation for the list.

```bash
gcloud workstations configs create team-config \
  --cluster=dev-cluster --region=us-central1 \
  --machine-type=e2-standard-4 \
  --idle-timeout=1800 --running-timeout=43200 \
  --disable-public-ip-addresses \
  --container-custom-image=us-central1-docker.pkg.dev/my-project/tools/workstation:1.0
```

Timeouts are in seconds: this workstation stops after 30 minutes idle and after 12 hours of running, which saves money and closes forgotten sessions.

## Bootstrapping with images

Every workstation runs a **container image**. Google provides **predefined images** with an IDE and common tools. To add your team's tools, build a **custom image** on top of one:

```dockerfile
FROM us-central1-docker.pkg.dev/cloud-workstations-images/predefined/code-oss:latest
RUN apt-get update \
 && apt-get install -y --no-install-recommends jq shellcheck \
 && rm -rf /var/lib/apt/lists/*
COPY 200_team-setup.sh /etc/workstation-startup.d/
```

- Build it with Cloud Build and store it in Artifact Registry.
- Scripts in `/etc/workstation-startup.d/` run when a workstation starts, for setup that must happen each time.
- Rebuild the image regularly so tools and patches stay current, then update the configuration to the new tag. Running workstations pick it up the next time they start.
- The same image for everyone means the same Google Cloud SDK, Terraform and linters for everyone.

Only the home directory is on the workstation's persistent disk. Anything installed elsewhere at run time is lost on restart, which is why tools go in the image.

## Security

Cloud Workstations is built for teams that care where code lives.

- **Private clusters**: turn on a private endpoint so workstations are reached only through your network.
- **No public IPs** on workstation VMs, with Cloud NAT if they need the internet.
- **IAM per workstation**: grant developers `roles/workstations.user` on their own workstation, and the right to create workstations from a configuration with `roles/workstations.workstationCreator`.
- **A service account** on the configuration, with only the roles the tools need.
- **Idle and running timeouts** so nothing runs unattended for long.
- **Cloud Audit Logs** record who created, started and connected to which workstation.
- Organization controls such as VPC Service Controls apply, because the workstations run inside your perimeter.

## Choosing an environment

| Need | Choose |
|---|---|
| Quick admin task, a tutorial, one person | **Cloud Shell** |
| A team needs the same tools, code must stay in your network, access must be audited | **Cloud Workstations** |
| Offline work, heavy local hardware, or a team with mature laptop management | **Managed laptops** |

## Worked example

A regulated team moves off laptops. The platform team creates a private workstation cluster in the team's VPC, and a configuration with an `e2-standard-4`, a custom image with the team's tools, a 30-minute idle timeout and no public IP. Developers get `roles/workstations.workstationCreator` on the configuration. Each creates a workstation, opens it in the browser and clones the repository. Source code never reaches a laptop, every new joiner is coding on day one, and the audit logs show who used which environment.

## Try it

This uses Cloud Shell only and costs nothing.

1. Open Cloud Shell and run `df -h $HOME` to see the size of your persistent home disk.
2. Run `gcloud --version` and `terraform version` to see the preinstalled tools.
3. Create a file outside your home with `sudo touch /opt/try.txt`. After your next Cloud Shell restart it will be gone, while files in `$HOME` remain. Nothing to clean up.

## Exam tips

- Team-wide, consistent, **in-VPC** development environments point to **Cloud Workstations**; quick personal admin points to **Cloud Shell**.
- Tools belong in a **custom container image** in Artifact Registry, referenced by the workstation configuration.
- The **configuration** controls machine type, image, timeouts, service account and public IPs; the **cluster** controls region and network.
- Security answers: **private cluster**, **no public IPs**, **IAM per workstation**, **timeouts**, **audit logs**.
- Cloud Shell keeps only **5 GB in your home directory**; everything else resets.

## Key terms

- **Cloud Shell**: a free, temporary browser terminal with a persistent 5 GB home directory.
- **Workstation cluster**: the regional, networked home of a group of workstations.
- **Workstation configuration**: the template that defines what each workstation gets.
- **Custom image**: a container image built from a predefined one with your team's tools.
- **Idle timeout**: how long a workstation can sit unused before it stops.
