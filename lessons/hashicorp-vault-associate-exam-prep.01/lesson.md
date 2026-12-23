# The Vault Associate (003) exam: nine objectives in one hour

You have one hour, a webcam and a screen of questions about a tool that guards other people's passwords. Before you study a single command, learn what HashiCorp will ask, how the exam is delivered, and how to spread your time across its objectives.

## Who the exam is for

The HashiCorp Certified: Vault Associate exam is an associate-level certification. HashiCorp writes it for cloud engineers who specialise in security, development or operations and who know the basic concepts, skills and use cases of HashiCorp Vault.

You are not expected to run a large production cluster. You are expected to:

- explain what Vault does and how a request flows through it
- use the CLI, the web UI and the HTTP API for everyday tasks
- read policies, tokens and command output and say what they mean
- tell which features are in **Vault Community Edition** and which need **Vault Enterprise** or **HCP Vault Dedicated**

HCP Vault Dedicated is Vault run for you by HashiCorp on the HashiCorp Cloud Platform. Community Edition is the free edition (it used to be called "open source"). Many questions turn on this edition split, so you will see Enterprise-only features marked as you go.

## How the exam is delivered

| Item | What to expect |
|---|---|
| Exam version | 003 (the earlier version was 002) |
| Delivery | Online, with a remote proctor |
| Length | 1 hour |
| Language | English |
| Question types | True/false, multiple choice (one answer), multiple answer (the question says how many to pick) |
| Question count and weights | Not published by HashiCorp |
| Product version | The certification page says the exam tests Vault 1.19 |

Because HashiCorp publishes neither the number of questions nor a weight for each objective, treat the nine objectives evenly. Any of them can carry a cluster of questions. HashiCorp says the questions are not intended to trick you.

The labs use the current `hashicorp/vault` Docker image, which may be newer than 1.19. The concepts the exam tests are the same, but a few screens or messages may look slightly different from older study material.

## The nine objectives

1. **Authentication methods**: how clients prove who they are, human and machine methods, identities and groups.
2. **Vault policies**: paths, capabilities and choosing a policy from requirements.
3. **Vault tokens**: service and batch tokens, the root token, accessors, TTLs and orphan tokens.
4. **Vault leases**: lease IDs, renewal and revocation.
5. **Secrets engines**: static and dynamic secrets, response wrapping, enabling engines and reading secrets.
6. **Encryption as a service**: encrypting and decrypting with transit, and rotating its keys.
7. **Vault architecture fundamentals**: how Vault encrypts data, sealing and unsealing, and CLI environment variables.
8. **Vault deployment architecture**: cluster strategy, storage backends, Shamir unsealing, replication, self-managed versus HashiCorp-managed clusters.
9. **Access management architecture**: Vault Agent and the Vault Secrets Operator.


## How your preparation maps to the objectives

| Part of your preparation | Objectives it covers |
|---|---|
| Start here: the exam and your lab Vault | Orientation, plus a first look at 1, 5 and 7 |
| Architecture fundamentals: encryption, seal and unseal | 7, with parts of 8 |
| Authentication methods and identity | 1 |
| Vault policies | 2 |
| Vault tokens | 3 |
| Secrets engines and the KV store | 5 |
| Dynamic secrets and leases | 4 and 5 |
| Encryption as a service with the transit engine | 5 and 6 |
| Vault deployment architecture | 8 |
| Vault Agent and the Vault Secrets Operator | 9 |
| Exam strategy and final review | All nine |

Every section ends with a 10-question quiz on its own lessons, and most sections have a short guided lab. The labs run on your own computer or in a free GitHub Codespace, with Vault in Docker, so they cost nothing. Across the labs you secure one small sample app, `octo-app`: logins, a least-privilege policy, tokens, secrets, short-lived database credentials and encryption. Two mock exams at the end test all nine objectives together under time pressure.

## Booking, fee and renewal

At the time of writing, the fee is US$70.50 plus local taxes and fees, and a free retake is not included. The credential is valid for two years. To renew, you pass the current Associate exam again, or you pass Vault Operations Professional, HashiCorp's advanced, lab-based Vault exam. These details change, so check the official certification page before you book.

## Try it

1. Open the Vault Associate certification page on developer.hashicorp.com and confirm the current exam version, length, fee and the Vault version it tests.
2. Open the exam content list for Vault Associate (003) and copy the nine objectives into a study document.
3. Next to each objective, rate yourself from 1 (new to me) to 3 (I could teach it).
4. Open HashiCorp's sample questions page and try them without notes. Mark the objective each question belongs to.
5. Spend extra time where your ratings are lowest, but study all nine.

## Common mistakes

- **Studying only the "big" topics.** No weights are published, so a weak objective can cost you several questions.
- **Ignoring the edition split.** Questions often ask whether a feature needs Vault Enterprise; learn the list as you go.
- **Trusting old fees or rules.** Fees, retake rules and renewal options change. Check the official page, not a forum post.
- **Learning only one interface.** Objectives ask for the CLI, the UI and the API, so practise all three in the labs.

## Key terms

- **Vault Associate (003)**: HashiCorp's associate-level Vault certification exam, current version 003.
- **Objective**: one of the nine areas the exam content list says you must know.
- **Vault Community Edition**: the free edition of Vault, formerly called open source.
- **Vault Enterprise**: the paid, self-managed edition with extra features such as namespaces and replication.
- **HCP Vault Dedicated**: Vault clusters that HashiCorp runs for you on the HashiCorp Cloud Platform.
- **Online proctoring**: taking the exam from your own computer while a proctor watches through your webcam.
