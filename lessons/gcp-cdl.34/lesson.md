# Google Threat Intelligence, Security Command Center and Google Security Operations

A security team of five people protects a growing online business. Every day they face thousands of alerts, a cloud
environment that changes by the hour, and news of new attacks they don't have time to read. They can't hire their way
out of it. What they need is to know which threats matter, which of their own weaknesses are most exposed, and a fast
way to detect and respond when something happens. Three Google Cloud offerings cover those three needs.

## Google Threat Intelligence: know the threat

**Google Threat Intelligence** gives organisations proactive insight into attackers: who they are, what they target,
the tools and methods they use, and the signs that they are active. Its analysis draws on three distinctive sources:

- **Google's global visibility**: what Google sees across its own services and networks, used by billions of people.
- **Mandiant's frontline expertise**: Mandiant's incident responders investigate major breaches around the world and
  learn first-hand how attackers operate.
- **VirusTotal's crowd-sourced data**: a large community submits suspicious files and links, building a shared picture
  of malware and malicious sites.

Teams use this intelligence to prioritise defences against the attackers most likely to target their industry, and to
check whether a suspicious file or address is known to be malicious.

## Security Command Center: find your weak points

**Security Command Center** is Google Cloud's security and risk management platform for your Google Cloud environment.
It continuously:

- **discovers** your assets (projects, VMs, storage, databases, AI workloads);
- **finds** misconfigurations (a public bucket, an open firewall rule), vulnerabilities and active threats;
- **prioritises** them by how exposed and how valuable the affected resources are, so you see which risks matter most;
- **helps remediate**, with guidance on how to fix each finding.

## Google Security Operations: detect and respond

**Google Security Operations** (formerly Chronicle) is a unified security operations platform. It:

- **ingests telemetry** (logs and security events) from many sources at large scale: cloud, on-premises systems,
  endpoints, email, network devices and identity providers;
- provides **SIEM** (security information and event management): searching, correlating and detecting threats in that
  data, enriched with threat intelligence;
- provides **SOAR** (security orchestration, automation and response): playbooks that automate response steps such as
  isolating a device or disabling an account.

## How they fit together

| Need | Offering |
|---|---|
| Know which attackers and methods matter | Google Threat Intelligence |
| Find and fix weaknesses in Google Cloud | Security Command Center |
| Detect and respond across the whole organisation | Google Security Operations |

## A worked example

The online business uses Google Threat Intelligence to learn that a group targeting retailers is sending invoices with
malware. Security Command Center shows that one storage bucket holding order exports is public and a VM has a critical
vulnerability; both are ranked top of the list and fixed that morning. A week later, Google Security Operations detects
an employee's laptop connecting to an address that threat intelligence links to that group. A playbook isolates the
laptop and resets the account within minutes, and the analyst reviews a single timeline of what happened.

## The business value

- **Fewer breaches**, because the most important weaknesses are fixed first.
- **Faster response**, because detection and response are automated and data is in one place.
- **Small teams doing more**, because tools prioritise and automate the routine work.

## Try it

1. Write down three alerts or warnings a team you know receives regularly.
2. For each, ask: is this about a threat, a weakness or an active incident?
3. Match each to Google Threat Intelligence, Security Command Center or Google Security Operations.

## Exam tips

- Google Threat Intelligence draws on **Google's visibility, Mandiant and VirusTotal**.
- **Security Command Center** finds and prioritises **misconfigurations, vulnerabilities and threats** in Google Cloud.
- **Google Security Operations** (formerly Chronicle) ingests telemetry for **SIEM detection and SOAR response**.
- Think: intelligence (know), Security Command Center (find and fix), Security Operations (detect and respond).

## Key terms

- **Threat intelligence**: knowledge about attackers, their targets and methods.
- **Misconfiguration**: an insecure setting.
- **Telemetry**: logs and events that systems produce.
- **SIEM**: security information and event management.
- **SOAR**: security orchestration, automation and response.
