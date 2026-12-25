# Lab: Audit the helpdesk's AI supply chain: vulnerable packages, hash-locked installs and pinned models

**Goal:** treat everything the helpdesk runs but didn't write as supply chain, and pin and check each part. You scan the Python dependencies for known vulnerabilities and find one that came in indirectly. You lock every package to a hash and watch pip refuse a tampered one. You record the exact Ollama image and model digests and write a check that fails when a model changes under the same name. Last, you let Dependabot watch it all.

**Where and cost:** your `llmops-lab` GitHub Codespace, with Ollama running in it. About 25 minutes. Free within your Codespaces allowance.

**Before you start:** continue in your `llmops-lab` Codespace from the guardrails lab. Start Ollama if it's stopped (`docker start ollama`). The app doesn't need to run.

## 1. Scan the dependencies

1. Install the two tools this lab uses. They're for your terminal only, so they don't go in `requirements.txt`:

   ```bash
   pip install pip-audit pip-tools
   ```

2. Scan the requirements against PyPI's vulnerability data (the Python Packaging Advisory Database; `-s osv` queries OSV instead):

   ```bash
   pip-audit -r requirements.txt
   ```

   It resolves every package the file pulls in, not just the ones you listed. When we wrote this lab it printed `Found 16 known vulnerabilities in 2 packages` and a table with the columns `Name`, `Version`, `ID` and `Fix Versions`, with `starlette` at the top. Your numbers and packages will differ, because advisories are published every week.

3. Neither package is in your `requirements.txt`. Ask who needs `starlette`:

   ```bash
   pip show starlette | grep -i required-by
   ```

   `starlette` comes from `fastapi`. (`pip show` reads the whole Codespace environment, including the tools you just installed, so for deeper chains the lock file in step 5 is the clearer map.) Most of an application's dependencies are transitive like this, so a scan that reads only your own list misses most of the risk. The fix is usually to upgrade the direct dependency (here `fastapi`) to a version that requires a fixed `starlette`, then run the tests and the evals.

4. Don't upgrade in this lab: later labs in this course use the versions as they are. In a real service you'd triage each finding: is the vulnerable code reachable, is there a fixed version, and when do you ship it? Record what you found:

   ```bash
   mkdir -p docs
   pip-audit -r requirements.txt -f markdown > docs/pip-audit.md || true
   head -5 docs/pip-audit.md
   ```

   `pip-audit` exits with status 1 when it finds anything, which is what you want in CI. `|| true` only keeps this one command from stopping your terminal script.

## 2. Lock every package to a hash

A pinned version such as `fastapi==0.115.6` stops a surprise upgrade, but not a swapped file: if the package index served different bytes under the same version, pip would install them. A hash pins the exact file.

5. Generate a lock file with every package, direct and indirect, and the SHA-256 hashes of its files:

   ```bash
   pip-compile --generate-hashes --strip-extras -o requirements.lock requirements.txt
   grep -c 'sha256' requirements.lock
   grep -A3 '^starlette' requirements.lock
   ```

   The count is in the hundreds (a package has one hash for each file it publishes). The `starlette` entry lists its hashes and the comment `# via fastapi`.

   The `# via` comments show where every indirect package comes from. For example:

   ```bash
   grep -A6 -E '^(urllib3|requests)==' requirements.lock | grep -E '==|via|^ +#'
   ```

   `urllib3` is `# via requests`, and `requests` is via the OpenTelemetry exporters you added in the tracing lab. Now audit exactly what the lock installs:

   ```bash
   pip-audit -r requirements.lock
   ```

   The list can differ from step 2, because `pip-audit -r requirements.txt` resolves its own set of indirect versions and the lock pinned the newest ones that fit. That's one more reason to scan the lock you actually install. `starlette` is still there: `fastapi==0.115.6` doesn't allow a fixed version.

6. Install from the lock file into a throwaway virtual environment. `--require-hashes` makes pip refuse anything without a matching hash:

   ```bash
   python -m venv /tmp/locktest
   /tmp/locktest/bin/pip install -q --require-hashes -r requirements.lock && echo "lock install OK"
   ```

   It prints `lock install OK`.

7. Now play the attacker: replace every hash of `starlette` with zeros, as if the file on the index had been swapped, and install again without the cache:

   ```bash
   cp requirements.lock /tmp/requirements.lock.good
   python - <<'EOF'
   import re
   s = open("requirements.lock").read()
   i = s.index("starlette=="); j = s.index("# via", i)
   s = s[:i] + re.sub(r"sha256:[0-9a-f]{64}", "sha256:" + "0" * 64, s[i:j]) + s[j:]
   open("requirements.lock", "w").write(s)
   EOF
   rm -rf /tmp/locktest && python -m venv /tmp/locktest
   /tmp/locktest/bin/pip install -q --require-hashes --no-cache-dir -r requirements.lock
   ```

   pip stops with `ERROR: THESE PACKAGES DO NOT MATCH THE HASHES FROM THE REQUIREMENTS FILE`. It then shows the `Expected sha256` zeros and the hash it `Got` for the real `starlette` file. Nothing is installed. Changing only one of a package's hashes isn't enough, because pip accepts a file that matches any of them.

8. Put the good lock file back and remove the test environment:

   ```bash
   cp /tmp/requirements.lock.good requirements.lock
   rm -rf /tmp/locktest /tmp/requirements.lock.good
   ```

   From now on, `requirements.txt` says what you want and `requirements.lock` says exactly what you get. A production build would run `pip install --require-hashes -r requirements.lock`. This course's later labs keep using `requirements.txt`, so the lab environment stays the same.

## 3. Pin the model and the image

A model name such as `qwen2.5:1.5b` is a tag, just like a container tag: the registry can point it at new weights tomorrow, and your answers, evals and costs would change without a code change.

9. Read the digests Ollama has for your two models:

   ```bash
   curl -s localhost:11434/api/tags | jq '.models[] | {name, digest}'
   docker exec ollama ollama list
   ```

   The API shows each model's full digest. The `ID` column of `ollama list` is the first 12 characters of the same digest.

10. Save them as a lock file, together with the digest of the Ollama image you're running:

    ```bash
    curl -s localhost:11434/api/tags | jq '[.models[] | {name, digest}] | sort_by(.name)' > models.lock.json
    docker inspect --format '{{index .RepoDigests 0}}' ollama/ollama:0.40.25 | tee ollama-image.lock
    cat models.lock.json
    ```

    The image line reads `ollama/ollama@sha256:...`. A deployment that uses that string instead of the tag always gets the same image.

11. Write a check that fails when a model no longer matches the lock:

    ```bash
    cat > scripts/check_models.sh <<'EOF'
    #!/usr/bin/env bash
    # Fails if the models Ollama serves differ from models.lock.json.
    set -euo pipefail
    live=$(curl -s "${OLLAMA_URL:-http://localhost:11434}/api/tags" | jq '[.models[] | {name, digest}] | sort_by(.name)')
    if diff <(jq -S . models.lock.json) <(echo "$live" | jq -S .); then
      echo "models match the lock"
    else
      echo "MODEL DRIFT: the models differ from models.lock.json" >&2
      exit 1
    fi
    EOF
    chmod +x scripts/check_models.sh
    scripts/check_models.sh
    ```

    It prints `models match the lock`.

12. Simulate drift. Copy a model to a new name, so Ollama serves a model the lock doesn't know, then remove it again:

    ```bash
    docker exec ollama ollama cp qwen2.5:0.5b helpdesk-test:latest
    scripts/check_models.sh; echo "exit=$?"
    docker exec ollama ollama rm helpdesk-test:latest
    scripts/check_models.sh
    ```

    The first run prints a `diff` with the extra model, `MODEL DRIFT: ...` and `exit=1`. After the `rm`, it prints `models match the lock` again. A changed digest under the same name shows up the same way.

## 4. Let Dependabot watch it

13. Ask Dependabot to open pull requests for Python packages and GitHub Actions:

    ```bash
    mkdir -p .github
    cat > .github/dependabot.yml <<'EOF'
    version: 2
    updates:
      - package-ecosystem: "pip"
        directory: "/"
        schedule:
          interval: "weekly"
      - package-ecosystem: "github-actions"
        directory: "/"
        schedule:
          interval: "weekly"
    EOF
    ```

14. Commit and push:

    ```bash
    git add docs/pip-audit.md requirements.lock models.lock.json ollama-image.lock scripts/check_models.sh .github/dependabot.yml
    git commit -m "Supply chain: audit report, hash lock, model and image digests, Dependabot"
    git push
    ```

15. On github.com, open your repository's **Settings > Advanced Security** (or **Settings > Code security**) and turn on **Dependency graph** and **Dependabot alerts**. They're off by default on a private repository. Then open **Insights > Dependency graph > Dependabot**: both ecosystems appear within a few minutes. Alerts and update pull requests are free for public and private repositories. Your first Dependabot pull requests may arrive within a day. Review them like any other change: tests and evals first. Dependabot updates `requirements.txt` but not `requirements.lock`, so after you merge one, run the step 5 `pip-compile` command again and commit the new lock.

## Check your work

- `docs/pip-audit.md` lists the vulnerable packages, and you can say which direct dependency brought in `starlette`, and how to find the chain for any package with the lock's `# via` comments.
- The install from the tampered lock file failed with `THESE PACKAGES DO NOT MATCH THE HASHES`, and the restored lock installed cleanly.
- `scripts/check_models.sh` passes, and it failed with `MODEL DRIFT` while the extra model existed.
- `.github/dependabot.yml` is pushed and, with the dependency graph on, the Dependabot tab shows `pip` and `github-actions`.

## Clean up

Nothing to clean up: `helpdesk-test` was removed in step 12, and the throwaway environment in step 8. Keep the lock files for the next labs. Stop the Codespace when you take a break.

## Troubleshooting

- **`pip-audit` prints `No known vulnerabilities found`.** The advisories may have changed, or the packages may have been updated. The lab still works: carry on with step 5.
- **`pip-compile` fails with a resolution error.** Make sure you're in the repository root and `requirements.txt` is the one from the earlier labs. `pip-compile` uses your Codespace's Python version to choose packages.
- **`curl ... /api/tags` returns nothing.** Ollama isn't running: `docker start ollama`, wait a few seconds, then retry.
- **`docker inspect` prints `No such object` or `index out of range`.** You started Ollama with a different tag. Use the image name shown by `docker ps --filter name=ollama`.
