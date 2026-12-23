# Agents and parallel jobs: Microsoft-hosted, self-hosted, scale set agents and Managed DevOps Pools

Your pipeline has been "Queued" for twelve minutes while the team waits for a hotfix. Nothing is broken: there is simply no free agent, or no free parallel job, to run it. Choosing the right kind of agent, and buying the right number of parallel jobs, is how you avoid that wait without paying for machines that sit idle.

## Agents, pools and parallel jobs

- An **agent** is the software that runs a pipeline job on a machine. One agent runs one job at a time.
- An **agent pool** groups agents. Pools are defined at **organization** level, and each project gets access to them through a project-level pool (sometimes called a queue).
- Each agent reports **capabilities**: system ones, such as the operating system, and user ones you add, such as `docker`. A job can list **demands**, and only an agent whose capabilities match will take it.
- A **parallel job** is permission to run one job at a time in your organization. Two parallel jobs means two jobs can run at once, however many agents you have.

```yaml
pool:
  name: my-pool
  demands:
  - Agent.OS -equals Linux
  - docker
```

## Four ways to run agents

| Option | Who runs the machines | Network | Scaling |
|---|---|---|---|
| **Microsoft-hosted** | Microsoft | Public internet | Automatic, a fresh VM per job |
| **Self-hosted** | You | Your network | You add machines |
| **Azure Virtual Machine Scale Set agents** | You, in your subscription | Your virtual network | Azure DevOps scales your scale set |
| **Managed DevOps Pools** | Microsoft runs the VMs for you | Optional VNet injection | Managed, with standby schedules |

### Microsoft-hosted agents

You set `vmImage: ubuntu-latest` (or a Windows or macOS image) and get a **fresh virtual machine for every job**, with common tools already installed, thrown away when the job ends. There is nothing to patch, but you can't keep caches on the disk or reach private networks directly. A new organization must **request the free grant** before it gets its free Microsoft-hosted parallel job; check the current pricing page for minutes and limits.

### Self-hosted agents

You install the agent on your own Linux, Windows or macOS machine, a VM or a container. You get full control of tools, caches and network access, and you take on patching and security.

```bash
mkdir myagent && cd myagent
tar zxf ~/Downloads/vsts-agent-linux-x64-*.tar.gz
./config.sh --unattended --url https://dev.azure.com/my-org \
  --auth pat --token "$AZP_TOKEN" --pool my-pool --agent build-01
sudo ./svc.sh install
sudo ./svc.sh start
```

`config.sh` (or `config.cmd` on Windows) registers the agent in a pool. A personal access token with the **Agent Pools (Read & manage)** scope is the common choice; other options, such as a service principal or device code sign-in, are listed in the agent documentation. Running it as a service keeps it alive after reboots. Every organization gets **one free self-hosted parallel job**; each Visual Studio Enterprise subscriber adds one more, and you can buy others.

### Azure Virtual Machine Scale Set agents

You create a scale set in your own Azure subscription, then point an agent pool at it. **Azure DevOps scales the VMs up and down** with demand, can keep some on standby, and can delete a VM after each job for a clean machine every time. You manage the image and pay for the VMs.

### Managed DevOps Pools

**Managed DevOps Pools** is generally available and is an Azure resource that you create in your subscription, while the agent VMs run in a **Microsoft-owned subscription**. You choose:

- images: the same Azure Pipelines images as Microsoft-hosted agents, Marketplace images or your own from Azure Compute Gallery, with several images in one pool;
- networking: **VNet injection** into your virtual network, or an isolated network;
- **stateless** agents (a fresh VM per job) or **stateful** agents that keep caches between jobs;
- **standby agents**, on a schedule or automatic, to cut queue time.

Microsoft recommends Managed DevOps Pools for new auto-scaling self-hosted pools. Agents in it still count as self-hosted, so you still need self-hosted parallel jobs.

## Sizing parallel jobs

Count how many jobs your teams need at the same moment: pull request builds, main branch builds and deployments. Then watch the evidence. The agent pool's analytics show how long jobs wait in the queue and how many run at once. Long queue times at busy hours mean you need more parallel jobs or more agents; idle capacity means you can cut back.

## Worked example

A team builds an open web app and a service that talks to a database on a private network. The web app builds on Microsoft-hosted agents. The service needs network access and large caches, so the platform team creates a Managed DevOps Pool with VNet injection, a stateful agent and a standby schedule for working hours. Queue time reports show jobs waiting every morning, so they add one self-hosted parallel job.

## Try it

1. Open **Organization settings > Agent pools** and look at the **Azure Pipelines** pool and its capabilities.
2. Create a pool named `my-pool`, and follow **New agent** to install an agent on a Linux VM or WSL.
3. Run a pipeline with `pool: name: my-pool` and watch it appear in the agent's **Jobs** tab.
4. Open **Organization settings > Parallel jobs** to see what you have.
5. Clean up: run `./config.sh remove`, delete the pool and revoke the token.

## Exam tips

- Fresh VM, no maintenance, public network: Microsoft-hosted.
- Private network access, custom tools or caches: self-hosted, scale set or Managed DevOps Pools.
- New auto-scaling self-hosted pool: Managed DevOps Pools.
- Demands route a job to agents with matching capabilities.
- Parallel jobs limit concurrency; long queue times mean you need more.

## Key terms

- **Agent pool**: an organization-level group of agents.
- **Capability / demand**: what an agent offers, and what a job requires.
- **Parallel job**: one job running at a time in the organization.
- **Standby agents**: agents kept ready to cut queue time.
- **VNet injection**: placing agents in your own virtual network.
