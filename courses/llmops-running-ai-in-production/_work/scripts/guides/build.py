"""Expand {{FILE rev:path}} (git show) and {{DISK path}} placeholders into the guides; check and optionally save."""
import re, subprocess, sys, pathlib
REPO = "/tmp/claude-0/s/322869351738/scratchpad/llmops-lab"
G = pathlib.Path("/tmp/claude-0/s/322869351738/scratchpad/guides")
OUT = pathlib.Path("/home/user/wm-content/courses/llmops-running-ai-in-production/_answers")
def sub(m):
    kind, arg = m.group(1), m.group(2)
    if kind == "FILE":
        t = subprocess.run(["git", "-C", REPO, "show", arg], capture_output=True, text=True, check=True).stdout
    elif kind == "SETUP":
        t = open("/home/user/wm-content/courses/llmops-running-ai-in-production/_work/setup.sh").read()
    else:
        t = open(arg if arg.startswith("/") else f"{REPO}/{arg}").read()
    return t.rstrip("\n")
for name in sys.argv[1:]:
    src = (G / f"lab_{name}.md").read_text()
    out = re.sub(r"\{\{(FILE|DISK|SETUP) ?([^}]*)\}\}", sub, src)
    (OUT / f"lab_{name}.md").write_text(out)
    print("built", name, len(out.split()), "words")
