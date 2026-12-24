# Cyber threats and their business impact: from DDoS to attacks on LLMs

On a Monday morning, an online shop's website won't load. The servers are working, but they are buried under millions
of fake requests. By lunchtime, customers have gone to competitors. Security is often described in technical terms, but
leaders meet it as lost revenue, fines and damaged trust. To protect a business, you first need to recognise the threats
it faces.

## Threats to availability

**Distributed denial of service (DDoS)** attacks flood a service with traffic from many machines, often hijacked
devices, until real customers can't reach it. Nothing is stolen, but every minute of downtime costs sales and
reputation.

## Malicious software

- **Malware** is any harmful software. A **virus** is one kind: it attaches to other files or programs and spreads when
  they run.
- **Ransomware** encrypts an organisation's data, or steals it, and demands payment to restore it or to keep it private.
  It can stop a business completely until systems are recovered.
- **Cryptomining** (cryptojacking) hijacks your computing resources to mine cryptocurrency. You pay the cloud bill; the
  attacker keeps the coins. A sudden jump in compute costs can be the first sign.

## Threats through people and settings

- **Phishing** tricks people into giving away passwords or running malware, usually through emails, messages or fake
  login pages that look genuine.
- **Misconfiguration** means a setting is wrong: a storage bucket left open to the public, a firewall rule that allows
  everyone, or an administrator account without multi-factor authentication. It is one of the most common causes of
  cloud breaches, and it needs no clever attacker, just someone who finds the mistake.

## Threats from outside your walls

- **Unsecured third-party systems**: a supplier, partner or software library with weak security can become a way into
  your systems. Attacks that come through suppliers are called **supply chain attacks**.
- **Physical damage**: fire, flood, power loss or theft can destroy equipment and data. This is one reason to keep
  backups in more than one location.

## Attacks on large language models

Organisations now run AI applications and agents built on large language models (LLMs). They bring new threats:

- **Prompt injection**: crafted instructions, typed by a user or hidden in a document or web page the model reads, try
  to make the model ignore its rules or take unwanted actions.
- **Data leakage**: the model reveals sensitive data in its answers, such as customer details it was given access to.
- **Data poisoning**: attackers tamper with training data or the documents used to ground answers, so the model learns
  or repeats false information.

## The business impact

| Threat | Typical business cost |
|---|---|
| DDoS | Downtime and lost sales |
| Ransomware | Stopped operations, recovery costs, possible data exposure |
| Cryptomining | Unexpected cloud bills |
| Phishing | Stolen accounts leading to fraud or breaches |
| Misconfiguration | Data exposure, fines, lost trust |
| Third-party weakness | Breaches you didn't cause but must answer for |
| Physical damage | Lost equipment and data |
| LLM attacks | Leaked data, harmful answers, unwanted agent actions |

Across all of them, the costs fall into four groups: **downtime and lost revenue**, **fines and legal costs**,
**recovery costs**, and **lost customer trust**, which is often the slowest to win back.

## A worked example

A regional insurer reviews its risks. Its customer portal could be hit by DDoS, so it plans protection at the network
edge. Staff receive phishing emails every week, so it adds multi-factor authentication and training. A review finds a
storage bucket of claim documents open to the internet, a misconfiguration fixed the same day. Its new claims assistant,
built on an LLM, gets screening for prompt injection and sensitive data in answers.

## Try it

1. List three digital services a business you know depends on.
2. For each, pick the threat from the table that would hurt it most.
3. Write one sentence on the business cost if that threat succeeded.

## Exam tips

- **DDoS** attacks availability with traffic floods; **ransomware** encrypts or steals data for payment.
- **Misconfiguration** is one of the most common causes of cloud breaches.
- **Cryptomining** shows up as unexpected compute costs.
- **Prompt injection, data leakage and data poisoning** are attacks on LLM applications.

## Key terms

- **DDoS**: distributed denial of service.
- **Malware**: harmful software, including viruses and ransomware.
- **Phishing**: tricking people into revealing credentials or running malware.
- **Misconfiguration**: a wrong security setting that exposes resources.
- **Supply chain attack**: an attack that enters through a supplier or third party.
- **Prompt injection**: instructions crafted to make an AI model break its rules.
