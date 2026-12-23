# HashiCorp Certified: Vault Associate (003): exam objectives

Source: HashiCorp, "Exam content list - Vault Associate (003)"
(developer.hashicorp.com/vault/tutorials/associate-cert-003/associate-review-003), the learning path
(developer.hashicorp.com/vault/tutorials/associate-cert-003/associate-study-003), the sample questions
(developer.hashicorp.com/vault/tutorials/associate-cert-003/associate-questions-003) and the certification pages
(developer.hashicorp.com/certifications/vault-associate and developer.hashicorp.com/certifications/security-automation).
Read on 22 Dec 2026. The objectives below are transcribed from the content list. The exam facts come from the
certification pages and change, so lessons must tell learners to check them there.

**Exam facts (22 Dec 2026):** associate level. Exam version 003 (the earlier version was 002). 1 hour. Multiple
choice: the sample questions page lists three question types, true/false, multiple choice (one answer) and multiple
answer (the question says how many to pick). HashiCorp does not publish the number of questions or per-objective
weights (third-party sources say about 57 questions; don't state a number as official). The certification page says
the exam tests **Vault 1.19**; the learning path and content list still link Vault 1.16 documentation. US$70.50 plus
local taxes and fees, free retake not included. English. Online proctored. The credential is valid for 2 years.
Holders of 002 or 003 can renew by passing the current Associate exam again or by passing Vault Operations
Professional (the advanced, lab-based exam; HashiCorp pages call it Vault Operations Professional or Vault Operations
Advanced).

**Who it is for:** cloud engineers specialising in security, development or operations who know the basic concepts,
skills and use cases of HashiCorp Vault, and who can tell which features are in the Community Edition and which need
Vault Enterprise or HCP Vault Dedicated. Prerequisites in the learning path: basic terminal skills, a basic
understanding of on-premises or cloud architecture, and a basic level of security understanding.

**Product names (late 2026):** Vault Community Edition (formerly "open source"), Vault Enterprise, HCP Vault Dedicated
(HashiCorp-managed clusters on the HashiCorp Cloud Platform). Docker image `hashicorp/vault` (the old `vault` image on
Docker Hub is deprecated). HashiCorp is an IBM company. Licence: BSL 1.1 since Vault 1.15; OpenBao is the community
fork, not in scope.

## 1. Authentication methods
- 1a Define the purpose of authentication methods
- 1b Choose an authentication method based on use case
- 1c Explain the difference between human and system authentication methods
- 1d Define the purpose of identities and groups
- 1e Authenticate to Vault using the API, CLI, and UI
- 1f Configure authentication methods using the API, CLI, and UI

## 2. Vault policies
- 2a Explain the value of Vault policies
- 2b Describe Vault policy: `path`
- 2c Describe Vault policy: `capabilities`
- 2d Choose a Vault policy based on requirements
- 2e Configure Vault policies using the UI and CLI

## 3. Vault tokens
- 3a Choose between service and batch tokens based on use case
- 3b Describe root token uses and lifecycle
- 3c Explain the purpose of token accessors
- 3d Explain the impact of time-to-live
- 3e Explain orphaned tokens
- 3f Describe how to create tokens based on need

## 4. Vault leases
- 4a Explain the purpose of a lease ID
- 4b Describe how to renew leases
- 4c Describe how to revoke leases

## 5. Secrets engines
- 5a Choose a secrets engine based on use case
- 5b Compare and contrast dynamic secrets vs. static secrets, know their use cases
- 5c Describe the uses of transit secrets engine
- 5d Describe the purpose of secrets engines
- 5e Describe the use of response wrapping
- 5f Explain the value of short-lived, dynamic secrets
- 5g Enable secrets engines using the API, CLI, and UI (the API was added to 5g and announced to candidates on
  4 Mar 2025)
- 5h Access Vault secrets using the CLI, API, and UI

## 6. Encryption as a Service
- 6a Encrypt and decrypt secrets
- 6b Rotate the encryption key

## 7. Vault architecture fundamentals
- 7a Describe how Vault encrypts data
- 7b Explain how to seal and unseal Vault
- 7c Configure environment variables

## 8. Vault deployment architecture
- 8a Explain cluster strategy for self-managed and HashiCorp-managed clusters
- 8b Explain the uses of storage backends
- 8c Explain the uses of Shamir secret sharing and unsealing
- 8d Explain the uses of disaster recovery and performance replication
- 8e Differentiate between self-managed and HashiCorp-managed Vault clusters

## 9. Access management architecture
- 9a Describe the Vault Agent
- 9b Describe the Vault Secrets Operator (the content list's topics: Vault Secrets Operator, encrypted client cache,
  instant updates, secret transformation)

## Sample questions (style, from HashiCorp's page)
- True/false: a sealed Vault can read its physical storage but cannot decrypt the data (true); batch tokens can be
  renewed (false); sealing Vault needs `sudo` on `sys/seal` (true).
- Multiple choice: which statement is true of an orphan token (it is not revoked when its parent is); which path a
  policy `kv/+/team_*` allows (`+` matches exactly one path segment); which engine protects sensitive data stored in
  a database (transit); which command lists enabled secrets engines (`vault secrets list`); reading `vault token
  lookup` output for `type` and `num_uses`.
- Multiple answer: true statements about tokens; what `vault write transit/decrypt/<key>` returns (base64-encoded
  plaintext); benefits of response wrapping; two ways to give two teams separate KV v2 engines on Community Edition
  (separate mount paths, or separate clusters, since namespaces need Enterprise).
- HashiCorp says the questions "are not intended to trick you".

## Labs for this course
Every lab runs on the learner's own computer or in a free GitHub Codespace, at no cost: a Vault dev server in Docker
(`hashicorp/vault`), the `vault` CLI, the UI at http://127.0.0.1:8200/ui and `curl` for the HTTP API. A dev server
keeps everything in memory, starts unsealed with a known root token and must never be used in production.
