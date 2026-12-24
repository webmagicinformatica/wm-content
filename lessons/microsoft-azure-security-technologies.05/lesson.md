# Scenario review: security posture, Sentinel and Security Copilot

"Manage and monitor security posture" is worth 20–25% of SC-500. Its questions move between three consoles that now share one home, the **Microsoft Defender portal**: Defender for Cloud posture and workload protection, Microsoft Sentinel, and Microsoft Security Copilot. The traps are usually about **which plan**, **which connector**, **which table** or **which role**. This review maps the clue words, works through five scenarios, and ends with a plan for your last week.

## Clue words and what they point to

| Clue in the question | Points to |
|---|---|
| "attack paths", "cloud security explorer", "risk level blurred" | **Defender CSPM** (Foundational CSPM is free but lacks them) |
| "add a regulatory standard such as PCI DSS" | a paid Defender plan, plus **Owner** or **Resource Policy Contributor** |
| "every current and future AWS account" | AWS **management account** connector with a **CloudFormation StackSet** |
| "connect a GCP organization" | **gcloud script** creating **workload identity federation** |
| "unknown internet-facing assets", "forgotten subdomains" | **Defender EASM**, starting from **seeds** |
| "vulnerability findings on Azure VMs" | **Defender Vulnerability Management** in Defender for Servers |
| "firewall sends CEF" | **Linux log forwarder** with **CEF via AMA**, port 514, **CommonSecurityLog** |
| "Windows events already on a WEF collector" | **Windows Forwarded Events** connector, **WindowsEvent** table |
| "Windows security events at lower cost" | **Windows Security Events via AMA** with the **Minimal** or **Custom (XPath)** set |
| "verbose logs, rarely queried, cheapest" | **data lake / Auxiliary** tier |
| "keep for seven years" | **total retention** (up to 12 years) |
| "query last year's archived data" | a **search job** (results in a `_SRCH` table) |
| "analyst manages incidents, can't edit rules" | **Microsoft Sentinel Responder** |
| "playbook greyed out in an automation rule" | Sentinel needs **Microsoft Sentinel Automation Contributor** on the playbook's resource group |
| "close noisy incidents during a pen test" | an automation rule with an **expiration date** |
| "who set up mailbox forwarding" in advanced hunting | **CloudAppEvents** (needs the Defender for Cloud Apps Microsoft 365 connector) |
| "Copilot capacity ran out mid-month" | **overage SCUs** |
| "Copilot returns no Sentinel data for a user" | the user lacks a **Sentinel role**; access is **on behalf of the user** |
| "EU data must stay in the EU" for Copilot | a **workspace** with an EU **data storage location** (fixed at creation) |

Remember that Sentinel's Azure portal experience is supported only until **31 March 2027**; questions now assume the Defender portal.

## Five worked scenarios

**1. Posture priorities.** A CISO wants to see which internet-exposed VMs could reach a storage account holding card data, and to rank recommendations by real risk.
- Right: **Defender CSPM**, using **attack path analysis** and the **cloud security explorer**, with sensitive data discovery on.
- Wrong: Foundational CSPM (no graph, no risk levels); Defender for Servers alone (protects machines, doesn't map paths); a regulatory standard (shows compliance, not attack paths).

**2. Multicloud and the outside view.** The company must cover its whole AWS organization, including new accounts, and find subdomains nobody remembers.
- Right: an AWS **management account** connector deployed with a **CloudFormation StackSet**, and **Defender EASM** seeded with the company's domains and IP blocks.
- Wrong: single-account connectors (miss new accounts); a delegated administrator account (not supported); agentless scanning (scans known VMs only).

**3. Getting data into Sentinel.** Two firewalls send CEF, and a branch office already forwards Windows events to a WEF collector.
- Right: a **Linux forwarder** with a **CEF via AMA** data collection rule, and AMA on the collector with the **Windows Forwarded Events** connector.
- Wrong: installing AMA on the firewall (not possible); the legacy Log Analytics agent (retired 31 August 2024); Syslog via AMA for the firewalls (lands in Syslog, not CommonSecurityLog, and risks duplicates if facilities overlap).

**4. Cost, retention and automation.** Proxy logs (200 GB a day) must be kept a year at the lowest cost; sign-ins must be kept seven years; a containment playbook appears greyed out in an automation rule.
- Right: proxy logs in the **data lake (Auxiliary) tier**; **total retention** of seven years on sign-ins; grant Sentinel **Automation Contributor** on the playbook's resource group.
- Wrong: Analytics tier for proxy logs (expensive for data no rule uses); extending **analytics** retention to seven years (maximum two years); giving the playbook's identity Responder (needed too, but it doesn't un-grey the playbook).

**5. Audit and Copilot.** An investigator's `CloudAppEvents` query returns nothing; a Copilot contributor gets no Sentinel data; Copilot stops working on the 20th of the month.
- Right: turn on **Microsoft 365 activities** in the Defender for Cloud Apps **app connector**; give the user a **Sentinel role** such as Microsoft Sentinel Reader; configure **overage SCUs** (or more provisioned capacity).
- Wrong: Audit Premium (retention, not this table); making the user a Copilot owner (platform rights, not data).

## Your last week

1. **Day 1**: take the first practice exam under exam conditions: 120 minutes, no notes.
2. **Day 2**: build a **gap list per skill area**, weighted by the exam (D1 20–25%, D2 25–30%, D3 20–25%, D4 20–25%). Note the clue word you missed for each wrong answer.
3. **Days 3–4**: re-read the lessons on your gaps and **repeat two or three labs**: for example the Sentinel connector, Key Vault access and JIT labs.
4. **Day 5**: take the second practice exam, then Microsoft's free **Practice Assessment** and the **exam sandbox** to learn the interface.
5. **Day 6**: review the clue-word tables from all four scenario reviews.
6. **Day 7**: rest. Check the exam page for current details; the passing score is 700.

## Try it

1. Turn the clue-word table into flash cards.
2. Put the practice exams in your calendar now.

Nothing is created, so there is nothing to clean up.

## Exam tips

- Attack paths, the cloud security explorer and risk levels need **Defender CSPM**.
- CEF goes through a **Linux forwarder** into **CommonSecurityLog**; WEF collectors use **Windows Forwarded Events**.
- Cheap verbose data: **data lake / Auxiliary**; long keeping: **total retention**; old data: **search job**.
- Greyed-out playbook: **Automation Contributor** for Sentinel on the playbook's resource group.
- Copilot works **on behalf of the user**; a workspace's **data location** is fixed.

## Key terms

- **Gap list**: your wrong answers grouped by skill area, with the clue word you missed.
- **Practice Assessment**: Microsoft's free practice questions for the exam.
