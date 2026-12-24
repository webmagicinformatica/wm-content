# Security words that matter: least privilege, zero trust, security by default, posture and SecOps

A new IT manager joins a company and sits in on a security review. In one hour she hears "least privilege", "zero
trust", "posture", "DLP", "MFA" and "threat intel". Each term stands for a decision the business has to make about
risk. Knowing them lets a leader follow the conversation and ask the right questions.

## Access: least privilege and privileged access

- **Least privilege**: give each person, service or AI agent only the access it needs for its job, and nothing more. If
  an account is stolen, the damage is limited to what that account could do.
- **Privileged access**: high-risk administrative access, such as the power to delete projects or change security
  settings. It needs extra control: fewer people, strong sign-in, time-limited grants and careful logging.

## Zero trust

**Zero trust** means never trusting a request just because of where it comes from, such as the office network. Every
request is checked on the user's identity, their device and the context (location, time, sensitivity of the data) every
time. Google developed this approach internally as **BeyondCorp**, so its staff could work securely from any network
without a traditional VPN.

## Security by default and security posture

- **Security by default**: services start in a secure state. Data is encrypted automatically, public access is blocked
  until someone deliberately allows it, and safe settings are the starting point.
- **Security posture**: the overall security state of your environment at any moment: your settings, vulnerabilities,
  exposed resources and how well you could detect and respond to an attack. Teams measure and improve it continuously.

## Cyber resilience and data loss prevention

- **Cyber resilience**: the ability to keep operating during an attack and recover quickly afterwards, with tested
  backups, incident plans and redundant systems. Prevention alone is not enough.
- **Data loss prevention (DLP)**: finding sensitive data, such as card numbers or personal details, and protecting it
  from being exposed or leaving the organisation, for example by masking it.

## Firewalls and encryption

- **Firewall**: rules that allow or deny network traffic based on where it comes from, where it goes and which port or
  protocol it uses.
- **Encryption** turns data into unreadable text that only someone with the right key can use. **Decryption** turns it
  back into readable data with the key.

## Authentication, authorization and auditing

Picture a secure door with three checks:

| Check | Question | Examples |
|---|---|---|
| **Authentication** | Who are you? | Password plus multi-factor authentication (MFA) or 2-step verification (2SV) |
| **Authorization** | What are you allowed to do? | IAM roles that grant specific permissions |
| **Auditing** | What did you do? | Audit logs that record who did what, and when |

MFA and 2SV require a second proof, such as a security key or a code on a phone, so a stolen password alone is not
enough.

## Security operations (SecOps)

**SecOps** is the day-to-day work of protecting an organisation:

- **Threat intelligence**: knowledge about attackers, their tools and their methods, used to prepare defences.
- **Threat response**: detecting incidents, investigating them, containing them and fixing the cause.

## A worked example

A software company reviews its access. A developer had administrator rights on every project; now he has only the role
for his own project (least privilege). Administrator access needs a security key and expires after a few hours
(privileged access). Staff reach internal tools through checks on identity and device, not a VPN (zero trust). Audit logs
record every change, and the security team uses threat intelligence to watch for attacks targeting its industry.

## Try it

1. List the apps you sign in to every week.
2. Mark which ones use a second factor, and turn it on where you can.
3. For one shared account you know of, write who really needs access, and at what level.

## Exam tips

- **Authentication** is who you are; **authorization** is what you may do; **auditing** is what you did.
- **Least privilege** limits the damage of a stolen account.
- **Zero trust** checks every request; it does not trust the network location.
- **Security posture** is the overall state of your security; **cyber resilience** is the ability to keep going and
  recover.

## Key terms

- **Least privilege**: only the access needed, nothing more.
- **Zero trust**: verify identity, device and context on every request.
- **Security by default**: secure settings from the start.
- **DLP**: finding and protecting sensitive data.
- **MFA / 2SV**: a second proof of identity beyond a password.
- **SecOps**: security operations, including threat intelligence and threat response.
