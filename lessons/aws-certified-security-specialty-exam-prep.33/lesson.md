# Responding to a compromised EC2 instance: contain, capture evidence and recover

GuardDuty reports that a web server is talking to a known crypto-mining pool. The first instinct is to terminate it and launch a clean one. That stops the mining, but it also destroys the memory, the disk and every clue about how the attacker got in. Without those, the same hole stays open on the replacement. The right order is: **preserve, contain, capture, then rebuild**.

## First: don't terminate

Before you change anything:

- **Capture the metadata**: `aws ec2 describe-instances --instance-ids i-0abc...` saved to a file. It records the AMI, IPs, security groups, instance profile, tags and launch time.
- **Tag the instance**, for example `Status=Quarantined` and `CaseId=IR-042`, so everyone (and any automation) knows it is part of an incident.
- **Turn on termination protection** and **stop protection**, so nobody, including an Auto Scaling group or a well-meaning colleague, destroys the evidence.

```bash
aws ec2 create-tags --resources i-0abc1234def567890 \
  --tags Key=Status,Value=Quarantined Key=CaseId,Value=IR-042
aws ec2 modify-instance-attribute --instance-id i-0abc1234def567890 --disable-api-termination
aws ec2 modify-instance-attribute --instance-id i-0abc1234def567890 --disable-api-stop
```

## Contain

**Isolate the network.** Replace all the instance's security groups with a **quarantine security group** that has no inbound and no outbound rules. (A new security group comes with an allow-all outbound rule; delete it.)

Security groups are **stateful**: they track connections. When you change the rules, **existing tracked connections are not necessarily cut**; an attacker's open session can carry on. To stop traffic at once, add **network ACL** deny rules on the subnet. NACLs are stateless and are checked for every packet, but they affect every instance in the subnet, so move or account for neighbours.

**Take it out of service.**

- **Detach it from the Auto Scaling group** so the group doesn't terminate it as unhealthy, and so the group launches a clean replacement: `aws autoscaling detach-instances --instance-ids i-0abc... --auto-scaling-group-name web-asg --no-should-decrement-desired-capacity`. Detaching also deregisters it from the group's load balancer target groups.
- If it isn't in a group, **deregister it from the target group** with `aws elbv2 deregister-targets`.

**Cut its credentials.** Anything on the instance can use the role in its instance profile.

- In IAM, choose **Revoke active sessions** on the role. This adds an inline policy (`AWSRevokeOlderSessions`) that denies all actions for credentials issued before now. It affects **every** instance using that role.
- The instance can still fetch **new** credentials from the instance metadata service, so also **remove the instance profile** from it (`aws ec2 disassociate-iam-instance-profile`).

## Capture evidence

Collect the most volatile evidence first.

1. **Memory** goes first, because it is lost when the instance stops. Run a memory capture tool (for example through Systems Manager Run Command, if the agent is still trustworthy) and write the image to the forensics account.
2. **Disks**: take **EBS snapshots** of every volume and tag them with the case ID, time and analyst.
3. **Logs**: copy the relevant CloudTrail, VPC Flow Logs, DNS logs and application logs to the evidence bucket in the forensics account.
4. **Hashes and chain of custody**: compute a SHA-256 hash of every artifact and record who collected it, when and where it is stored.

To analyse a disk, share the snapshot with the forensics account (it must be encrypted with a customer managed key that account can use), create a volume from it, and attach it to an analysis instance in the isolated VPC.

## Eradicate and recover

- **Don't clean in place.** Rebuild from a **known-good AMI** or your image pipeline.
- **Fix the way in**: patch the vulnerability, close the open port, tighten the role.
- **Rotate** every credential and secret the instance could read.
- **Restore data from backups** taken before the compromise, and check they are clean.
- Watch the new instance closely for the same behaviour.

## When many instances are involved

Per-instance security groups don't scale in an outbreak. Use **NACL** deny rules for whole subnets, **AWS Network Firewall** rules to drop traffic to the attacker's addresses or domains, and **Route 53 Resolver DNS Firewall** to block their domains for every VPC at once.

## Worked example

The crypto-mining server above is in an Auto Scaling group behind an ALB. The responder tags it and enables both protections, swaps in `sg-quarantine`, adds a NACL deny for the mining pool's address range, detaches it from the group (a fresh instance takes its place), revokes the role's sessions and removes the instance profile. Then they capture memory, snapshot the root volume with tags `CaseId=IR-042`, hash the artifacts and record them. Analysis of the snapshot shows an unpatched plugin; the AMI pipeline is patched and the case moves to recovery.

## Try it

The lab that follows walks through these steps on a test instance. To preview the commands, run `aws ec2 modify-instance-attribute help` in CloudShell and find the `--disable-api-termination` and `--disable-api-stop` options. Nothing is created.

## Exam tips

- "Preserve evidence" means **don't terminate**: tag, protect, isolate and snapshot first.
- A new quarantine security group **may not cut existing tracked connections**; a **NACL** deny does, for the whole subnet.
- Revoking role sessions doesn't stop the instance getting new credentials; **remove the instance profile** too.
- Capture **memory before stopping** the instance; stopping loses it.
- Detach from the **Auto Scaling group** first, or it may terminate the instance as unhealthy.

## Key terms

- **Quarantine security group**: a security group with no rules, used to isolate an instance.
- **Connection tracking**: how a stateful security group remembers allowed flows.
- **Order of volatility**: collect the evidence that disappears fastest (memory) first.
- **Chain of custody**: who collected each artifact, when, and how it was kept unchanged.
- **Known-good AMI**: a trusted image to rebuild from instead of cleaning in place.
