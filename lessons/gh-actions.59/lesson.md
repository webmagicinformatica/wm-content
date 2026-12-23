# Larger runners, static IP addresses and Azure private networking

Your integration tests need a database that sits in a private network, behind a firewall that only accepts known IP addresses. The standard GitHub-hosted runners cannot reach it: their addresses change and come from a huge shared range. Do you run your own servers, or is there a hosted option? GitHub offers three hosted options that sit between "standard runner" and "self-hosted": larger runners, larger runners with static IP addresses, and runners joined to your Azure virtual network.

## Larger runners

A **larger runner** is a GitHub-hosted runner that an organization or enterprise administrator creates, with more resources and extra options:

- more CPU cores and memory than the standard runners
- GPU machines and Arm (arm64) machines, where offered
- autoscaling up to a maximum number of concurrent jobs that you set
- membership of a **runner group**, which controls which repositories may use it
- a name that workflows use as a label, for example `runs-on: ubuntu-24-8core`

Larger runners are available on GitHub Team and GitHub Enterprise Cloud. They are billed per minute while jobs run on them, including in public repositories, and creating one that sits unused costs nothing. Machine sizes, prices and any included usage change, so check the current documentation and pricing page.

## Static public IP addresses

You can ask GitHub to give a larger runner **static IP addresses** from a range assigned to you. Every job on that runner then leaves the internet from those addresses, so a firewall, a cloud service's allow list, or your GitHub IP allow list can trust exactly that range.

- Static IPs are available for Linux and Windows larger runners.
- The number of runners that can have static IPs is limited; check the current documentation.
- The runner still sits on the public internet. Your private resource must accept traffic from the internet, filtered by IP.

## Azure private networking

**Azure private networking** takes a different approach. GitHub places the runner's **network interface (NIC)** inside a subnet of your own Azure virtual network (VNet). The runner is still created and managed by GitHub, but its network traffic flows through your VNet:

- it can reach private resources such as databases, storage or internal APIs through private addresses
- your **network security group (NSG)** rules and routes apply to it, including VPN or ExpressRoute paths to on-premises networks
- your existing network monitoring sees its traffic

Points to remember:

- It works with **larger runners** on Linux and Windows, not with the standard runners.
- It does not combine with static public IP addresses. The runner gets an address from your subnet; for stable outbound addresses, use Azure's own options (check Microsoft's guidance).
- It is configured for an enterprise on GitHub Enterprise Cloud; enterprise owners can let organizations create their own network configurations. Check the current documentation for plan availability.
- Only some Azure regions are supported, and the runner runs in the same region as the subnet.
- Block inbound connections to the runners. GitHub never needs them.

## Setting it up, in outline

1. **In Azure:** in the same subscription and region, register the `GitHub.Network` resource provider, create a VNet and a subnet, **delegate** the subnet to `GitHub.Network/networkSettings`, and attach an NSG that allows the outbound traffic GitHub needs.
2. **In Azure:** create a **network settings** resource that links the subnet to your enterprise (it uses the enterprise's ID). Note the resource ID it returns.
3. **In GitHub:** in the enterprise **Settings > Hosted compute networking**, create a **New network configuration**, choose **Azure private network**, and add the network settings resource ID.
4. **In GitHub:** create a **runner group** that uses this network configuration, then add a larger runner to that group.

GitHub's documentation includes a setup script for the Azure part; follow the current documentation, because the details change.

## Choosing

| Need | Choose |
|---|---|
| Faster builds, nothing private | Standard or larger hosted runners |
| A firewall that trusts a fixed public range | Larger runners with static IPs |
| Reach private Azure or on-premises resources, under your network rules | Larger runners with Azure private networking |
| Special hardware, other clouds' private networks, full control of the machine | Self-hosted runners |

Before you choose, check costs (per-minute rates, Azure networking charges), limits (regions, concurrency, number of static IPs) and who will operate it.

## Worked example

A team runs tests against a database with a private address in an Azure VNet in East US.

1. The network team delegates a subnet in that VNet and creates the network settings resource.
2. An enterprise owner creates the network configuration and a runner group `private-azure`, available to the `payments` organization only.
3. An admin adds a Linux larger runner named `linux-private` to the group.
4. The workflow uses it:

```yaml
jobs:
  integration:
    runs-on: linux-private
    steps:
      - uses: actions/checkout@v4
      - run: ./run-integration-tests.sh
```

The job reaches the database through the VNet, and the NSG decides what else it can reach.

## Try it

You need GitHub Team or GitHub Enterprise Cloud (a trial works) to create larger runners.

1. In an organization, open **Settings > Actions > Runners** and select **New runner > New GitHub-hosted runner**.
2. Read the choices for image, size and maximum concurrency, and look for the option to assign static IP addresses.
3. If you are an enterprise owner, open the enterprise **Settings** and find **Hosted compute networking**.
4. Do not create a runner unless you plan to use it. If you did, delete it from the **Runners** page.

## Exam tips

- Standard hosted runners have changing addresses. For a fixed public range, use larger runners with static IPs.
- Azure private networking puts the runner's NIC in your VNet subnet, so NSGs and routes apply; it needs larger runners.
- Static IPs and Azure private networking are two different answers and do not combine.
- Larger runners are assigned to runner groups, which decide which repositories can use them.
- Larger runners are billed per minute, also on public repositories.

## Key terms

- **Larger runner**: a GitHub-hosted runner with more resources and admin-managed options.
- **Static IP address**: a fixed public address range assigned to a larger runner.
- **VNet**: an Azure virtual network.
- **Subnet delegation**: handing a subnet to an Azure service, here `GitHub.Network/networkSettings`.
- **Network configuration**: the GitHub object that links runner groups to your Azure network settings.
- **NSG**: an Azure network security group, a set of traffic rules.
