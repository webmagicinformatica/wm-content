# Securing the AI supply chain: packages, images, models and gateways

A developer runs `pip install --upgrade` on a build machine on a Tuesday. The new version of a popular package installs cleanly, the tests pass, and in the background it copies every cloud credential and API key on the machine to an attacker. Nobody wrote a bug. The attack came in through the supply chain: the code, images and model files you pull from others.

## The AI stack pulls a lot

An LLM application depends on far more third-party code and data than its own repository:

- **packages**: model SDKs, agent frameworks, evaluation tools, gateways;
- **container images**: inference servers, gateways, vector databases;
- **model weights and datasets** from model hubs;
- **services and plugins**: MCP servers, hosted tools.

Each is a way in, and AI components are attractive targets because they sit next to valuable keys.

## Case study: LiteLLM in 2026

LiteLLM is a widely used open-source AI gateway and SDK. In 2026 it was compromised twice through its release pipeline:

- **24 March 2026**: malicious versions **1.82.7 and 1.82.8** were published to PyPI. The attackers got in through a compromised Trivy step in the project's CI. The malicious code was a credential stealer.
- **21 October 2026**: malicious version **1.107.0** was published to PyPI and as Docker images, using stolen maintainer tokens.

In both cases, machines that installed the bad versions had their cloud and API credentials exposed. The lessons apply to every dependency, not just this one:

- **pin** exact versions and image digests, so an upgrade happens only when you choose it;
- **verify** what you install (hashes, signatures) and wait before adopting brand-new releases;
- **limit what a gateway's host can reach and hold**: a gateway is exactly where an attacker wants to be, because it holds the keys to every provider.

## Controls for packages and images

| Control | What it does |
|---|---|
| Pin exact versions and lock files | No surprise upgrades; builds are reproducible |
| Hash checking | Installs fail if a file doesn't match the recorded hash |
| Image digests | `image@sha256:...` refers to one exact image, unlike a tag that can move |
| Private mirror or proxy | You control what enters, and can block a bad version everywhere at once |
| Dependency scanning and SBOMs | Know what you run, and get alerts on known vulnerabilities |
| Signed images and provenance | Verify an image was built by who you think, from the source you expect |
| A delay before adopting new releases | Most malicious releases are found and pulled within days |

Remember that the scanner itself is part of the supply chain: the March LiteLLM compromise came through a security tool in CI. Pin your CI actions and tools too.

```bash
pip-compile --generate-hashes requirements.in        # exact versions plus hashes
pip install --require-hashes -r requirements.txt     # refuses anything that doesn't match
pip-audit -r requirements.txt                        # known vulnerabilities
docker inspect --format '{{index .RepoDigests 0}}' ollama/ollama   # the digest to pin
```

## Model files

- **Prefer safetensors.** Pickle-based formats (common in older PyTorch checkpoints) can run arbitrary code when loaded. Safetensors stores only tensors.
- **Download from trusted sources** and organisations you recognise; beware look-alike names.
- **Pin a revision**, such as a specific Hugging Face commit, not just a model name.
- **Scan** model files where your tooling supports it, and keep a record of what you deployed.

## Keys: assume one host will be compromised

The gateway and model servers hold the most valuable secrets. Design so that a compromised host leaks little:

- **short-lived, scoped credentials** from a secrets manager or workload identity, not long-lived keys in environment files;
- **separate keys** per environment and per team, each with limits, so one leak doesn't expose everything;
- **network egress limits** so the gateway can reach only the providers it needs, which also blocks an exfiltration channel;
- a **rotation plan** you have practised, so a leaked key can be replaced in minutes.

## Worked example

After reading the LiteLLM advisories, the helpdesk team checks its own repository: `requirements.txt` now has exact versions with hashes; the Ollama image and the app's base image are pinned by digest; Dependabot or a similar tool opens pull requests for updates, which wait a week and run the evals before merging; CI actions are pinned to commit SHAs. The lab uses no provider keys at all, but the team writes down where keys would live in production: a secrets manager, injected at runtime, scoped per environment.

## Try it

1. List every package, image and model file your LLM feature pulls in.
2. Check which are pinned exactly and which float on a tag or a version range.
3. Pin one image by digest and one package with a hash.
4. Write down which keys a compromised gateway host could steal today, and how you would shrink that list.

## Common mistakes

- `latest` tags and open version ranges in production.
- Trusting security tools in CI without pinning them.
- Loading pickle checkpoints from unknown sources.
- Long-lived provider keys in plain environment files on the gateway host.
- Adopting a new release the day it appears.

## Key terms

- **Supply chain attack**: compromising the software or data you depend on, rather than your own code.
- **Image digest**: an immutable content hash that identifies one exact container image.
- **SBOM**: a software bill of materials, the list of components in a build.
- **Safetensors**: a model weight format that cannot run code when loaded.
- **Egress limits**: rules on which network destinations a host may reach.
