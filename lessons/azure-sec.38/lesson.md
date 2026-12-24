# Just-in-time VM access: policies, requests and enforcing its use

A scan of your subscription finds a Linux VM with port 22 open to the whole internet. The team says they need SSH a few times a week. Closing the port breaks their work, and leaving it open invites password-guessing bots around the clock. Just-in-time (JIT) VM access solves both problems: the port stays closed until someone with permission asks for it, and then it opens only for their IP address and only for a limited time.

Think of a door buzzer. The door stays locked, and someone who is allowed to approve buzzes you in for a few minutes.

## What JIT is and where it comes from

JIT is a feature of **Microsoft Defender for Cloud** that comes with **Defender for Servers Plan 2**. Plan 1 doesn't include it. It works on Azure VMs deployed through Azure Resource Manager, and AWS EC2 instances are supported in preview through the AWS connector. Classic VMs aren't supported.

When you enable JIT on a VM, Defender for Cloud makes sure *deny all inbound* rules exist for the chosen ports in the VM's **network security group (NSG)** and, where one protects the VM on the same virtual network, in **Azure Firewall**. The VM needs an NSG, a firewall, or both. Two limits matter for Azure Firewall: the firewall must use classic rules, not a firewall policy, and firewalls managed by Azure Firewall Manager aren't supported.

If other rules already exist for the selected ports, those rules keep priority over the new deny rules. If not, the deny rules take top priority.

## The JIT policy for a VM

Each VM has a JIT policy that lists, per port:

| Setting | Meaning |
|---|---|
| **Port and protocol** | Defender recommends 22 (SSH), 3389 (RDP), 5985 and 5986 (WinRM) |
| **Allowed source IPs** | *Any* (the requester's own IP is used), or a fixed range |
| **Maximum request time** | The longest window a single request can open |

When you enable JIT from a VM's **Configuration** page, the defaults are port 3389 for Windows or 22 for Linux, a maximum of 3 hours, and any source IP. You edit the policy, or add ports, from **Defender for Cloud > Workload protections > Just-in-time VM access**, on the **Configured** tab.

## Requesting access

A user can request access in several ways, whichever way JIT was enabled:

- **Defender for Cloud**: Just-in-time VM access, **Configured** tab, **Request access**, then choose ports, source IP and time, and select **Open ports**.
- **The VM's Connect page**: Azure checks for JIT and offers **Request access**.
- **PowerShell**: `Start-AzJitNetworkAccessPolicy`.
- **REST API**: the JIT network access policies API.

Defender for Cloud checks that the user has the right Azure RBAC permissions. If so, it adds an *allow* rule for the requester's IP on that port, above the deny rule, for the requested time. When the time runs out, it restores the NSG and firewall rules. Sessions already established aren't cut off. If the user is behind a proxy, they enter the proxy's address range.

## Who can request

Requesting is an RBAC action, so you can give engineers a narrow custom role instead of Contributor. The key permission is:

- `Microsoft.Security/locations/jitNetworkAccessPolicies/initiate/action`

plus read permissions: `Microsoft.Security/locations/jitNetworkAccessPolicies/*/read`, `Microsoft.Compute/virtualMachines/read`, `Microsoft.Network/networkInterfaces/*/read` and `Microsoft.Network/publicIPAddresses/read`. Configuring a policy needs `Microsoft.Security/locations/jitNetworkAccessPolicies/write` and `Microsoft.Compute/virtualMachines/write`. Viewing JIT status needs Reader and Security Reader. Microsoft publishes a script, Set-JitLeastPrivilegedRole, that builds the request-only role.

## Making JIT the only way in

JIT only helps if nobody leaves another door open. To enforce it:

- Watch the recommendation **Management ports of virtual machines should be protected with just-in-time network access control**. VMs that could use JIT appear as unhealthy resources. The same check exists as an Azure Policy definition, so you can assign it and track compliance.
- Remove permanent allow rules for 22, 3389, 5985 and 5986. An existing allow rule for a port beats the JIT deny rule.
- Combine JIT with **Azure Bastion** and VMs without public IP addresses, so that day-to-day access goes through Bastion, and JIT covers the cases that really need a direct port.

## Auditing requests

Every request is written to the **activity log**. In Just-in-time VM access, on the **Configured** tab, open the ellipsis menu for a VM and select **Activity Log**. You see who asked, when, and for which ports, and you can download the list as CSV. The Configured tab also shows approved requests in the last seven days, the last access time and the last user.

## Worked example

Contoso has `vm-web01`, a Linux VM. The NSG allows port 22 from anywhere.

1. In Defender for Cloud, open **Just-in-time VM access**, **Not configured** tab, select `vm-web01`, then **Enable JIT on VMs**.
2. Keep only port 22, set allowed source IPs to *Any* and the maximum request time to 3 hours. Save.
3. Delete the old NSG rule that allowed 22 from anywhere. The NSG now shows a JIT deny rule for 22.
4. An engineer at 203.0.113.10 opens the VM's **Connect** page, selects **Request access** and asks for 1 hour.
5. A new allow rule appears for 203.0.113.10 on port 22. The engineer connects. An hour later, the rule is gone and the port is closed again.

The same request in PowerShell:

```powershell
$req = @{
  id = "/subscriptions/<sub-id>/resourceGroups/rg-web/providers/Microsoft.Compute/virtualMachines/vm-web01"
  ports = @(@{ number = 22; endTimeUtc = (Get-Date).ToUniversalTime().AddHours(1).ToString("o"); allowedSourceAddressPrefix = @("203.0.113.10") })
}
Start-AzJitNetworkAccessPolicy `
  -ResourceId "/subscriptions/<sub-id>/resourceGroups/rg-web/providers/Microsoft.Security/locations/eastus/jitNetworkAccessPolicies/default" `
  -VirtualMachine @($req)
```

## Try it

1. Make sure Defender for Servers Plan 2 is on for a test subscription (it's a paid plan; check the current pricing page).
2. Create a small Linux VM with an NSG in a test resource group.
3. On the VM's **Configuration** page, select **Enable just-in-time**.
4. Open the NSG and find the new deny rule for port 22.
5. From the **Connect** page, request access, then watch the allow rule appear in the NSG.
6. Check the request in the activity log.
7. Clean up: delete the resource group, and turn Defender for Servers off if you enabled it only for this test.

## Exam tips

- JIT needs **Defender for Servers Plan 2**, and an NSG or Azure Firewall on the VM.
- The permission to request access is `jitNetworkAccessPolicies/initiate/action`; give it with a custom role.
- Existing allow rules for a port take priority over JIT's deny rule: remove them.
- Audit requests in the **activity log**.
- Azure Firewall must use classic rules, and Firewall Manager-controlled firewalls aren't supported.

## Key terms

- **JIT policy**: per-VM list of ports, allowed source IPs and maximum request time.
- **Request access**: a time-limited, IP-limited opening of a port.
- **Management ports**: SSH 22, RDP 3389 and WinRM 5985 and 5986.
