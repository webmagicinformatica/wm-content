import sys; sys.path.insert(0, "/tmp/claude-0/s/322869351738/scratchpad")
from mk import build
KEY = "llmops-running-ai-in-production.30"
TITLE = "Securing the AI supply chain: packages, images, models and gateways"
notes = r'''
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
'''
lines = [
 ("t1","title","A build machine runs a routine package upgrade. It installs cleanly, the tests pass, and in the background it sends every cloud credential and API key on the machine to an attacker."),
 ("t2","title","Nobody wrote a bug. The attack came through the supply chain: the code, images and model files you pull from others. AI stacks pull a lot of them."),
 ("p1","pulls","Think about what an LLM app depends on. Packages, such as model SDKs, agent frameworks, eval tools and gateways. Container images for inference servers and vector databases."),
 ("p2","pulls","Model weights and datasets from model hubs, and services such as MCP servers. Each one is a way in, and AI components sit right next to valuable keys."),
 ("c1","case","Here's a real case. LiteLLM, a widely used open-source AI gateway, was compromised twice in twenty twenty-six through its release pipeline.", {"cap":"Here's a real case. LiteLLM, a widely used open-source AI gateway, was compromised twice in 2026 through its release pipeline."}),
 ("c2","case","On the twenty-fourth of March, malicious versions one point eight two point seven and one point eight two point eight reached PyPI, through a compromised Trivy step in the project's CI. They carried a credential stealer.", {"cap":"On 24 March, malicious versions 1.82.7 and 1.82.8 reached PyPI, through a compromised Trivy step in the project's CI. They carried a credential stealer."}),
 ("c3","case","On the twenty-first of October, version one point one oh seven point oh was published to PyPI and as Docker images, using stolen maintainer tokens.", {"cap":"On 21 October, version 1.107.0 was published to PyPI and as Docker images, using stolen maintainer tokens."}),
 ("c4","case","Machines that installed them had cloud and API credentials exposed. The lessons are pinning, verification, and limiting what a gateway's host can reach and hold."),
 ("k1","controls","So, the controls. Pin exact versions with lock files and hashes, so installs fail if a file doesn't match."),
 ("k2","controls","Pin container images by digest, an immutable hash, instead of a tag that can move. Use a private mirror, scan dependencies and keep SBOMs, so you know what you run."),
 ("k3","controls","Verify signed images, and wait before adopting brand-new releases; most malicious versions are found and pulled within days."),
 ("k4","controls","And remember that security tools are dependencies too. The March compromise came through a scanner in CI, so pin your CI actions and tools as well."),
 ("b1","bash","In practice, a lock file tool generates exact versions plus hashes, and pip installs only with matching hashes."),
 ("b2","bash","An audit tool checks for known vulnerabilities, and docker inspect gives you the digest to pin for an image such as Ollama."),
 ("b3","bash","The helpdesk team did exactly this after reading the advisories. Updates now arrive as pull requests that wait a week and run the evals before anyone merges them."),
 ("m1","models","Model files need care too. Prefer safetensors. Older pickle-based checkpoints can run arbitrary code when loaded; safetensors stores only tensors."),
 ("m2","models","Download from organisations you recognise, beware look-alike names, pin a revision such as a specific commit, and scan model files where your tools support it."),
 ("s1","keys","Finally, assume one host will be compromised. The gateway holds the keys to every provider, so give it short-lived, scoped credentials from a secrets manager, never long-lived keys in environment files."),
 ("s2","keys","Use separate keys per environment and team, limit network egress so the gateway reaches only the providers it needs, and practise rotating a key in minutes."),
 ("s3","keys","The goal is simple: if an attacker does get onto the gateway host, they find little worth stealing, and what they find stops working soon."),
 ("q1","quiz","Quick question. Your gateway's deployment uses the image tag latest and installs packages without version pins. What does an attacker's malicious release need to reach you?"),
 ("q2","quiz","Only your next restart or rebuild. Pinning versions and digests means a new release reaches you only when you choose it, after review."),
 ("r1","recap","So, packages, images, model files and services are all ways into an AI stack, as the twenty twenty-six LiteLLM compromises showed.", {"cap":"So, packages, images, model files and services are all ways into an AI stack, as the 2026 LiteLLM compromises showed."}),
 ("r2","recap","Pin versions and digests, verify hashes and signatures, scan, and wait before adopting new releases."),
 ("r3","recap","Prefer safetensors with pinned revisions, and give gateways short-lived, scoped keys with limited egress."),
 ("o1","outro","Next, we'll look at governance: model inventory, audit trails and the EU AI Act timeline."),
]
scenes = [
 {"id":"title","template":"title","title":TITLE,"items":["Everything you pull is a way in"]},
 {"id":"pulls","template":"diagram","title":"What an AI stack pulls in",
  "items":["Package registry -> Gateway","Container registry -> Gateway","Model hub -> Inference server","MCP servers -> Agent"],
  "cues":[("p1","packages"),("p1","container"),("p2","model"),("p2","MCP")]},
 {"id":"case","template":"bullets","title":"Case study: LiteLLM in 2026",
  "items":["**24 March**: 1.82.7 and 1.82.8 on PyPI","Via a compromised **Trivy** step in CI","**21 October**: 1.107.0, PyPI and Docker","Stolen **cloud and API credentials**"],
  "cues":[("c2","March"),("c2","Trivy"),("c3","October"),("c4","credentials")]},
 {"id":"controls","template":"bullets","title":"Controls for packages and images",
  "items":["**Pin** versions, lock files, **hashes**","Images by **digest**; mirrors, SBOMs","**Signatures**; wait before adopting","Pin **CI tools** too"],
  "cues":[("k1","pin"),("k2","digest"),("k3","signed"),("k4","CI")]},
 {"id":"bash","template":"code","title":"Pinning in practice","language":"bash",
  "code":"pip-compile --generate-hashes requirements.in\npip install --require-hashes -r requirements.txt\n\npip-audit -r requirements.txt\ndocker inspect --format '{{index .RepoDigests 0}}' ollama/ollama",
  "items":["**Hashes** make installs exact","Deploy as `image@sha256:...`"],
  "cues":[("b1","lock"),("b2","audit")]},
 {"id":"models","template":"compare","title":"Model files",
  "items":["Safer | Riskier","safetensors | Pickle-based checkpoints","Pinned revision | Floating model name","Known publisher | Look-alike names"],
  "cues":[("m1","safetensors"),("m2","pin"),("m2","look-alike")]},
 {"id":"keys","template":"bullets","title":"Assume one host is compromised",
  "items":["**Short-lived**, scoped credentials","**Separate keys** per environment","**Egress limits** on the gateway","Practised **rotation**"],
  "cues":[("s1","short-lived"),("s2","separate"),("s2","egress"),("s2","rotating")]},
 {"id":"quiz","template":"quiz","title":"The gateway uses the latest tag and unpinned packages. What does a malicious release need to reach you?",
  "items":["A zero-day in the Linux kernel","Only your next restart or rebuild","Your provider API keys first","A user to click a phishing link"],"answer":"B",
  "cues":[("q2","restart")]},
 {"id":"recap","template":"recap","title":"Quick recap",
  "items":["Packages, images, models, services: **ways in**","**Pin**, verify, scan, **wait**","**Safetensors**; scoped keys, limited egress"],
  "cues":[("r1","packages"),("r2","pin"),("r3","safetensors")]},
 {"id":"outro","template":"outro","title":"Thanks for learning with us","items":["Next: governance and the EU AI Act timeline"]},
]
yt = {"summary":"AI applications pull in packages, container images, model weights and services, and each is a way in. Using the two 2026 LiteLLM supply-chain compromises as a case study, this lesson covers pinning versions and image digests, hash checking, scanning, signatures, safe model file formats, and keeping gateway keys short-lived and scoped.",
      "hashtags":["LLMOps","SupplyChainSecurity"],
      "tags":["AI supply chain security","LiteLLM compromise 2026","pin image digest","pip require hashes","safetensors","SBOM","AI gateway security","software supply chain","LLMOps"]}
build(KEY, notes, "Packages, images, models and the keys they sit next to", lines, scenes, yt, "llmops-supply-chain")
