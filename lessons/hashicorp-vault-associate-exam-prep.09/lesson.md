# Human and machine auth methods: choosing one for a use case

Your company has forty engineers who already sign in to everything through one identity provider. It also has a payments service running as pods in Kubernetes, a nightly job on a cloud virtual machine and a CI pipeline that deploys on every merge. All of them need Vault. Should they all use the same auth method? No. The first question to ask is simple: is a person logging in, or a machine?

## Two kinds of client

| | Human auth methods | Machine (system) auth methods |
|---|---|---|
| Who logs in | A person, interactively | A workload: an app, a job, a pipeline |
| What they prove | **Who** they are | **What** they are and where they run |
| Typical proof | A password, a directory account, a sign-in at an identity provider | A platform identity, a signed token, a certificate, or a role ID and secret ID |
| Extra protection | Often multi-factor authentication (MFA) at the identity provider | Short TTLs and narrow roles |

The exam calls machine methods "system" auth methods. The idea is the same.

## Human auth methods

- **userpass**: usernames and passwords stored in Vault itself.
- **LDAP**: checks a username and password against a directory such as Active Directory, and can map directory groups to policies.
- **OIDC**: sends the person to an OpenID Connect identity provider in the browser. This is how Vault joins single sign-on (SSO).
- **JWT**: the same plugin as OIDC, but it checks a signed JSON Web Token the client already has, without the browser step.
- **GitHub**: logs in with a GitHub personal access token and maps GitHub organisation teams to policies.
- **Okta** and **RADIUS**: check credentials against an Okta organisation or a RADIUS server.

People sign in interactively. When the login goes through an identity provider, the provider usually enforces MFA, so Vault benefits from it without storing a second set of passwords.

## Machine auth methods

- **AppRole**: a role ID and a secret ID, built for apps and automation that have no platform identity.
- **Kubernetes**: a pod presents its service account token, and Vault checks it with the Kubernetes API.
- **AWS**, **Azure** and **Google Cloud**: a workload proves its cloud identity, such as an AWS IAM role, an Azure managed identity or a Google Cloud service account.
- **JWT/OIDC for CI**: a pipeline presents the OIDC token its CI platform issues for each job; Vault checks the signature and claims such as the repository or branch.
- **TLS certificates** (the `cert` method): the client presents a certificate signed by a CA that Vault trusts.

A workload doesn't prove who it is. It proves what it is: this pod, in this namespace, with this service account, or this pipeline, for this repository.

## How to choose

1. **Is it a person?** Use the identity provider your organisation already has: OIDC for single sign-on, or LDAP for a directory. People then keep one account, and leavers lose Vault access when the directory disables them.
2. **Is it a workload on a platform with its own identity?** Use that platform's method: Kubernetes for pods, AWS, Azure or Google Cloud for cloud workloads, JWT for CI pipelines with OIDC tokens. The platform already proves the workload's identity, so there is no secret for you to hand out.
3. **No platform identity?** Use **AppRole**, for example for an app on a plain server or an older automation tool.

That second point is the reason platform identity wins. Every other option needs a first secret delivered to the workload somehow (the "secret zero" problem). With a platform identity, the platform hands the workload a credential it can prove, and you never copy a password into a config file.

**userpass** is fine for labs, demos and very small teams. For a real team of people, an existing identity provider is better: one place to add and remove people, MFA, and no extra passwords stored in Vault.

## Worked example: matching clue words

Exam questions often hide the answer in one phrase. Look for it:

| Clue in the question | Auth method |
|---|---|
| "an application running on EC2" | AWS |
| "pods in a Kubernetes cluster" | Kubernetes |
| "a pipeline that receives an OIDC token" | JWT |
| "employees use single sign-on" | OIDC |
| "an app on a server with no platform identity" | AppRole |
| "engineers sign in with their directory accounts" | LDAP |

Back to the company in the opening: the engineers use OIDC, the payments pods use Kubernetes, the nightly job on the cloud VM uses that cloud's method, and the CI pipeline uses JWT with the pipeline's OIDC token.

## Try it

You can enable methods on the dev server to see their types, even without configuring them:

1. With `VAULT_ADDR=http://127.0.0.1:8200` and `VAULT_TOKEN=root` set, run `vault auth enable kubernetes`.
2. Run `vault auth enable -path=ci jwt` to mount the JWT method at a custom path.
3. Run `vault auth list` and find `kubernetes/` (type `kubernetes`) and `ci/` (type `jwt`).
4. Clean up: `vault auth disable kubernetes` and `vault auth disable ci`.

## Exam tips

- Human methods prove **who** a person is (userpass, LDAP, OIDC, GitHub, Okta, RADIUS); machine methods prove **what** a workload is (AppRole, Kubernetes, AWS, Azure, Google Cloud, JWT, TLS certificates).
- "Single sign-on" points to **OIDC**; "pods" points to **Kubernetes**; "running on EC2" points to **AWS**; "pipeline with OIDC tokens" points to **JWT**.
- Prefer the platform's own identity, so there is no secret to distribute. **AppRole** is the answer when there is no platform identity.
- userpass works, but for people an existing identity provider is usually the better answer.

## Key terms

- **Human auth method**: a method for people who sign in interactively, such as OIDC or LDAP.
- **Machine (system) auth method**: a method for workloads, such as Kubernetes, AWS or AppRole.
- **Platform identity**: a credential a platform gives a workload, such as a Kubernetes service account token or a cloud role.
- **Single sign-on (SSO)**: one sign-in at an identity provider that gives access to many systems.
- **Secret zero**: the first secret a workload needs before it can get any others.
