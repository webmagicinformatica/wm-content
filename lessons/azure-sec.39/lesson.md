# Defender for Servers: Plan 1 and Plan 2, and onboarding Azure, hybrid and multicloud servers

Your organisation runs web servers on Azure VMs, a file server in its own data centre, a few EC2 instances in AWS and a test VM in Google Cloud. The security team wants one place that shows endpoint alerts, vulnerabilities and posture for all of them. Defender for Servers, a plan in **Microsoft Defender for Cloud**, is that place, and the work is in two decisions: which plan, and how each server gets connected.

## Plan 1 and Plan 2

Both plans include **Microsoft Defender for Endpoint** for supported server operating systems. Defender for Cloud provisions the Defender for Endpoint sensor automatically, and servers get Defender for Endpoint Plan 2 capabilities. Plan 2 includes everything in Plan 1 and adds more.

| Capability | Plan 1 | Plan 2 |
|---|---|---|
| Defender for Endpoint EDR, attack surface reduction, next-generation protection | Yes | Yes |
| Integrated alerts and incidents in Defender XDR | Yes | Yes |
| Software inventory and agent-based vulnerability scanning (Defender Vulnerability Management) | Yes | Yes |
| Regulatory compliance assessment | Yes | Yes |
| Agentless scanning: vulnerabilities, secrets, malware | No | Yes |
| Defender Vulnerability Management premium features | No | Yes |
| File integrity monitoring | No | Yes |
| Just-in-time VM access | No | Yes |
| Network map, Defender for DNS alerts, Azure network-layer threat detection | No | Yes |
| Free data ingestion benefit of 500 MB per day | No | Yes |

Plan 1 is the endpoint detection and response (EDR) plan. Choose Plan 2 when you need agentless scanning, JIT, file integrity monitoring or the premium vulnerability features. Prices change, so check the current pricing page. A 30-day trial starts when you enable a plan, and it can't be paused or extended.

Defender for Endpoint auto-onboarding now covers server operating systems only. Windows workstation operating systems, including Azure Virtual Desktop session hosts, need a separate onboarding method and licence; check the current documentation.

## Where you enable it

Microsoft recommends enabling Defender for Servers at the **subscription** level, in **Defender for Cloud > Environment settings > your subscription > Defender plans**. You can also work per resource:

| Scope | Plan 1 | Plan 2 |
|---|---|---|
| Enable for a subscription | Yes | Yes |
| Enable for one resource | Yes | No |
| Disable for one resource | Yes | Yes |

So you can switch Plan 1 on for individual servers, but Plan 2 is a subscription decision, with per-resource opt-out. Azure Policy can enforce the plan across subscriptions too, with built-in definitions that configure Defender for Servers.

## Onboarding each kind of server

**Azure VMs** are covered as soon as the plan is on for their subscription. Defender for Cloud deploys the Defender for Endpoint extension, **MDE.Windows** or **MDE.Linux**. On Windows Server 2012 R2 and 2016, it uses the modern **unified solution**, not the old agent.

**On-premises servers** connect through **Azure Arc-enabled servers**. The Arc agent (Azure Connected Machine agent) turns the server into an Azure resource in a subscription, and then the subscription's plan applies to it like any VM.

**AWS EC2 instances and GCP VMs** connect through the **multicloud connectors** in Environment settings. The connector discovers the instances, and **Azure Arc auto-provisioning** installs the Arc agent on them, which is recommended. In AWS, auto-provisioning needs the AWS Systems Manager (SSM) agent on the instances and the Owner role on the Azure subscription.

**Direct onboarding** covers servers that are already onboarded to Defender for Endpoint but aren't in a protected Azure subscription or a connector. You turn it on in **Environment settings > Direct onboarding** and pick a designated subscription. It applies tenant-wide, gives Plan 1 features, and bills per server-hour to that subscription. It doesn't give Azure management features such as Azure Policy or Machine Configuration, because there's no Arc resource.

## The agents story

The Log Analytics agent, also called MMA, retired in August 2024. Defender for Servers no longer uses it, or the Azure Monitor Agent, for most features. **Agentless scanning** and **Defender for Endpoint** replace them. The Azure Monitor Agent remains supported for collecting data under the 500 MB ingestion benefit.

## Worked example

Contoso picks Plan 2 because it wants JIT and agentless scanning.

1. Environment settings > production subscription > Defender plans > Servers **On**, plan **Plan 2**. Endpoint protection and agentless scanning stay on.
2. The Azure VMs get MDE.Windows or MDE.Linux within a few hours.
3. The on-premises file server gets the Arc agent with a script generated in **Azure Arc > Machines > Add**. It appears in the subscription and is covered.
4. An AWS connector with the Servers plan and Arc auto-provisioning brings in the EC2 instances; a GCP connector does the same for the test VM.
5. One older server in a partner data centre runs Defender for Endpoint already. Direct onboarding brings it in with Plan 1.

The CLI equivalent of step 1:

```bash
az security pricing create --name VirtualMachines \
  --tier Standard --subplan P2
```

## Try it

1. In a test subscription, open Defender for Cloud > Environment settings and select the subscription.
2. Turn **Servers** on, open **Change plan** and compare Plan 1 and Plan 2. Note the components under **Settings**.
3. Run `az security pricing show --name VirtualMachines` and read the `subPlan` value.
4. Clean up: set the plan back to **Off** (`az security pricing create --name VirtualMachines --tier Free`) so charges stop.

## Exam tips

- JIT, file integrity monitoring, agentless scanning and the 500 MB benefit point to **Plan 2**.
- Only **Plan 1** can be enabled for a single resource.
- On-premises servers: **Azure Arc**. AWS and GCP: **connector plus Arc auto-provisioning**.
- The Log Analytics agent is retired; features use Defender for Endpoint and agentless scanning.

## Key terms

- **Azure Arc-enabled server**: a non-Azure machine represented as an Azure resource.
- **Multicloud connector**: the link from Defender for Cloud to an AWS account or GCP project.
- **Direct onboarding**: tenant-wide Plan 1 coverage for servers already in Defender for Endpoint.
- **MDE.Windows / MDE.Linux**: the VM extensions that deploy Defender for Endpoint.
