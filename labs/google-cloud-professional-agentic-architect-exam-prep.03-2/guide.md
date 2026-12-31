# Lab: Add a rule, a skill and a hook, then patch a vulnerable dependency

**Goal:** You will customise a coding agent for a small team project. You will add a rules file with two team conventions, a skill that runs the tests, and a hook that runs the formatter after every edit. Then you will ask the agent to find and upgrade a vulnerable dependency, and you will review its diff.

## Where and cost

- **Where:** Cloud Shell in your lab project, using Gemini CLI. If you used Antigravity on your computer in the previous lab, you can use it here too. Put the same rule, skill and hook in the locations its current documentation gives.
- **Time:** about 15 minutes.
- **Cost:** nothing is created in your project.
  - Gemini CLI uses Gemini on Agent Platform (Vertex AI) in your project, as in the previous lab, so the few model calls are billed. Check the current pricing page.
  - The free sign-in with a personal Google account ended on 18 June 2026. A Gemini Code Assist Standard or Enterprise licence still works.

## Before you start

- Continue in Cloud Shell with the coding agent you set up in the lab on connecting a coding agent to a Google Cloud MCP server.
- Rules, skills and hooks are newer features in coding agents, and file names or settings can change between versions. If something below is not recognised, check the current Gemini CLI documentation for "context files", "skills" and "hooks".

## Create the sample app

1. Open the console, select your lab project, and click **Activate Cloud Shell** in the top bar.
2. Paste this script. It creates a small Python app as a local Git repository, which is what you would get by cloning it. It pins an old `requests` version on purpose, and `app.py` is badly formatted on purpose.

```bash
mkdir -p ~/support-app/tests && cd ~/support-app
cat > app.py <<'EOF'
import requests
def build_search_url(base_url: str, query: str) -> str:
    """Return the full search URL for a query."""
    req = requests.Request("GET", base_url, params={"q":query})
    return req.prepare().url
EOF
cat > tests/test_app.py <<'EOF'
from app import build_search_url


def test_build_search_url():
    url = build_search_url("https://example.com/search", "agents")
    assert url == "https://example.com/search?q=agents"
EOF
printf 'requests==2.25.1\n' > requirements.txt
printf 'pytest\nblack\npip-audit\n' > requirements-dev.txt
printf '.venv/\n__pycache__/\n' > .gitignore
python3 -m venv .venv && source .venv/bin/activate
pip install -q -r requirements.txt -r requirements-dev.txt
python -m pytest -q
git init -q && git add . && git -c user.name=lab -c user.email=lab@example.com commit -qm "Sample app"
```

3. Expect pip to install quietly, then pytest to report `1 passed`.

## Add a rule and a skill

4. Create the project rules file. Gemini CLI loads `GEMINI.md` from the project root into every session.

```bash
cat > GEMINI.md <<'EOF'
# Team rules
- Pin every runtime dependency in requirements.txt to an exact version with `==`.
- Never edit files in `tests/` to make a failing test pass. Fix the code instead.
EOF
```

5. Create a skill. A skill is a folder with a `SKILL.md` file. Its description tells the agent when to load it.

```bash
mkdir -p .gemini/skills/run-tests
cat > .gemini/skills/run-tests/SKILL.md <<'EOF'
---
name: run-tests
description: Run the unit tests and the dependency audit. Use after changing code or dependencies.
---
# Run tests
1. From the project root, run `python -m pytest -q`.
2. Run `pip-audit -r requirements.txt`.
3. Report both results. If anything fails, show the error and stop.
EOF
```

## Add a formatter hook

6. Create the project settings file with an after-tool hook. The hook runs `black` after the agent writes or replaces a file.

```bash
cat > .gemini/settings.json <<'EOF'
{
  "hooks": {
    "AfterTool": [
      {
        "matcher": "write_file|replace",
        "hooks": [
          { "name": "format-python", "type": "command", "command": "black --quiet . || true" }
        ]
      }
    ]
  }
}
EOF
git add . && git -c user.name=lab -c user.email=lab@example.com commit -qm "Agent rules, skill and hook"
```

If your Gemini CLI version names the hook events, the tool names or the setting that turns hooks on differently, keep the same command and follow the hooks page of the current documentation.

## Patch the vulnerable dependency

7. Start the agent from the project folder, with the virtual environment active so that `black` and `pip-audit` are on the path:

```bash
export GOOGLE_GENAI_USE_VERTEXAI=true
export GOOGLE_CLOUD_PROJECT=$(gcloud config get-value project)
export GOOGLE_CLOUD_LOCATION=global
cd ~/support-app && source .venv/bin/activate && gemini -m gemini-3.8-flash
```

If it asks how to sign in, choose **Vertex AI**.

8. If the agent asks whether to trust this folder, choose to trust it. Project settings and hooks may be ignored in untrusted folders.
9. Type `/skills list` and check that `run-tests` appears. If the command is not recognised, check the current docs for how to turn on skills in your version.
10. Send this prompt:

    > Use the run-tests skill to find vulnerable dependencies. Upgrade the vulnerable one to a fixed version, reinstall with pip, run the run-tests skill again, then show me `git diff`.

11. Read each tool call before you approve it. Expect these steps:
    - `pip-audit` reports known vulnerabilities in `requests`.
    - The agent edits `requirements.txt`, and the hook runs.
    - The agent reinstalls with pip and runs the skill again.
    - The second audit reports no known vulnerabilities, and the tests report `1 passed`.
12. Type `/quit` to leave the agent.

## Check your work

Run these commands in `~/support-app`:

```bash
git diff
black --check .
python -m pytest -q
pip-audit -r requirements.txt
```

You are done when all of these are true:

- **The dependency is upgraded.** `git diff` shows `requirements.txt` with `requests` pinned to a newer exact version using `==`.
- **The formatter ran automatically.** `git diff` also shows `app.py` reformatted: two blank lines after the import, and `{"q": query}` with a space. You never ran `black` yourself, so the hook did this.
- **The diff follows your rules.** Nothing under `tests/` changed.
- **The checks pass.** `black --check` reports that the files would be left unchanged, pytest reports `1 passed`, and `pip-audit` reports no known vulnerabilities.

If `app.py` is not reformatted, the hook did not run. Check the hook settings against the current docs, then ask the agent to make a small edit to `app.py` and look again.

## Clean up

Nothing was created in your Google Cloud project. Delete the folder when you are done:

```bash
deactivate 2>/dev/null; rm -rf ~/support-app
```

Keep your lab project and its budget alert. The next sections use them.
