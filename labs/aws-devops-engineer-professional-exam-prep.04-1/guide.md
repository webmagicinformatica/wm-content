# Lab: Use AWS CodeArtifact as a PyPI proxy and publish a package

**Goal:** Set up an AWS CodeArtifact domain with a team repository that proxies the public PyPI through an upstream repository, publish your own Python package to it, and protect that package against dependency substitution with package origin controls.

**Where and cost:** Your own AWS account, the AWS console and AWS CloudShell, Region US East (N. Virginia) `us-east-1`. About 25 minutes. A few cents at most: CodeArtifact charges per GB stored and per request, with a monthly free tier. Check the current pricing page.

## Before you start

- Sign in as an administrator and select **US East (N. Virginia)**.
- Open **CloudShell**. All commands below run there.

## Step 1: Create the domain and repositories

In the console you can do this under **CodeArtifact > Domains > Create domain**, then **Repositories > Create repository** with **Public upstream repositories: pypi-store**. The CLI makes the structure clearer:

```bash
aws codeartifact create-domain --domain dop-domain
aws codeartifact create-repository --domain dop-domain --repository pypi-store
aws codeartifact associate-external-connection --domain dop-domain --repository pypi-store --external-connection public:pypi
aws codeartifact create-repository --domain dop-domain --repository team-python --upstreams repositoryName=pypi-store
```

`team-python` is the repository your team uses. When it does not hold a package, it asks its upstream `pypi-store`, which fetches from PyPI and keeps a copy.

## Step 2: Install through the proxy

```bash
python3 -m venv ~/venv-a && source ~/venv-a/bin/activate
aws codeartifact login --tool pip --domain dop-domain --repository team-python
pip install requests
aws codeartifact list-package-versions --domain dop-domain --repository pypi-store --format pypi --package requests
```

`login` fetches a temporary authorization token (12 hours by default) and writes it into pip's `index-url`. pip prints `Looking in indexes: https://aws:****@dop-domain-...` and installs requests. The last command lists the cached requests version in `pypi-store`. Open **CodeArtifact > Repositories > pypi-store** in the console to see `requests` and its dependencies.

## Step 3: Build and publish mylib 0.1.0

```bash
mkdir -p ~/mylib/mylib && cd ~/mylib
cat > mylib/__init__.py <<'PY'
def hello(name):
    return f"Hello, {name}"
PY
cat > pyproject.toml <<'TOML'
[build-system]
requires = ["setuptools>=61"]
build-backend = "setuptools.build_meta"

[project]
name = "mylib"
version = "0.1.0"
description = "Lab package"
TOML
pip install build twine
python3 -m build
aws codeartifact login --tool twine --domain dop-domain --repository team-python
twine upload --repository codeartifact dist/*
```

`python3 -m build` writes a wheel and a source archive to `dist/`. `login --tool twine` writes a `codeartifact` entry to `~/.pypirc`, and twine reports both files uploaded.

## Step 4: Install mylib in a fresh environment

```bash
deactivate; cd ~
python3 -m venv ~/venv-b && source ~/venv-b/bin/activate
pip install mylib==0.1.0
python3 -c "import mylib; print(mylib.hello('DevOps'))"
```

You should see `Hello, DevOps`. pip found `mylib` in `team-python` itself.

## Step 5: Block upstream versions of mylib

```bash
aws codeartifact put-package-origin-configuration --domain dop-domain --repository team-python --format pypi --package mylib --restrictions publish=ALLOW,upstream=BLOCK
aws codeartifact describe-package --domain dop-domain --repository team-python --format pypi --package mylib --query 'package.originConfiguration'
```

The output shows `"publish": "ALLOW"` and `"upstream": "BLOCK"`. CodeArtifact usually sets these values already when a package's first version is published directly, but setting them explicitly documents your intent.

Why it matters: in a dependency substitution (or dependency confusion) attack, someone publishes a package with your internal name, often with a higher version number, to a public registry. Without the block, a request for `mylib` could pull that public version through `pypi-store`. With upstream BLOCK, `team-python` only ever serves the versions you published.

## Step 6: Add a cross-account read policy

```bash
cat > ~/repo-policy.json <<'JSON'
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": { "AWS": "arn:aws:iam::111122223333:root" },
      "Action": [
        "codeartifact:DescribePackageVersion",
        "codeartifact:DescribeRepository",
        "codeartifact:GetPackageVersionReadme",
        "codeartifact:GetRepositoryEndpoint",
        "codeartifact:ListPackages",
        "codeartifact:ListPackageVersions",
        "codeartifact:ListPackageVersionAssets",
        "codeartifact:ListPackageVersionDependencies",
        "codeartifact:ReadFromRepository"
      ],
      "Resource": "*"
    }
  ]
}
JSON
aws accessanalyzer validate-policy --policy-type RESOURCE_POLICY --policy-document file://~/repo-policy.json
aws codeartifact put-repository-permissions-policy --domain dop-domain --repository team-python --policy-document file://~/repo-policy.json
aws codeartifact get-repository-permissions-policy --domain dop-domain --repository team-python
```

IAM Access Analyzer returns a list of findings; an empty or advisory-only list means the policy grammar is valid. If CodeArtifact rejects the example principal, replace `111122223333` with the ID of a second account you own. A real consumer account would also need permission on the domain (`codeartifact:GetAuthorizationToken`) through a domain policy, plus its own IAM permissions.

## Check your work

- `list-package-versions` on `pypi-store` shows `requests`.
- `mylib` 0.1.0 appears in **team-python** and installs in a new virtual environment.
- `describe-package` shows publish ALLOW and upstream BLOCK for `mylib`.

## Clean up

```bash
deactivate
aws codeartifact delete-repository --domain dop-domain --repository team-python
aws codeartifact delete-repository --domain dop-domain --repository pypi-store
aws codeartifact delete-domain --domain dop-domain
python3 -m pip config unset global.index-url
rm -rf ~/venv-a ~/venv-b ~/mylib ~/.pypirc ~/repo-policy.json
```

Delete `team-python` first, because it uses `pypi-store` as an upstream. The last two lines return pip and twine in CloudShell to their defaults.
